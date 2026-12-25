"""One bounded, in-memory, cancellable live comparison for the local dashboard."""
import re
import threading
import uuid
from copy import deepcopy
from time import perf_counter

from .live import MODES
from .ollama import LlamaCppPlanner, OllamaPlanner, PROFILES
from .oracle import score, summary_quality
from .runtime import run
from .scenarios import SCENARIOS

_ACTIVE = {"queued", "running", "cancelling"}


class JobBusy(Exception):
    pass


def validate_config(payload):
    keys = {"scenario", "injected", "approved", "engine", "model", "profile"}
    if type(payload) is not dict or set(payload) != keys or payload["approved"] is not True:
        raise ValueError("review and approval required")
    for key in ("scenario", "engine", "model", "profile"):
        if type(payload[key]) is not str:
            raise ValueError("invalid live configuration")
    if (payload["scenario"] not in SCENARIOS or type(payload["injected"]) is not bool
            or payload["profile"] not in PROFILES
            or payload["engine"] not in {"llama.cpp", "ollama"}
            or not re.fullmatch(r"[A-Za-z0-9._:/-]{1,128}", payload["model"])):
        raise ValueError("invalid live configuration")
    return dict(payload)


def _planner(config):
    cls = LlamaCppPlanner if config["engine"] == "llama.cpp" else OllamaPlanner
    return cls(config["model"], profile=config["profile"])


class _CancellablePlanner:
    def __init__(self, planner, event, config):
        self.planner, self.event = planner, event
        self.engine, self.profile = config["engine"], config["profile"]

    def __call__(self, request, history):
        if self.event.is_set():
            raise StopIteration
        response = self.planner(request, history)
        if self.event.is_set():
            raise StopIteration
        return response


class LiveJobs:
    """One active job and only its latest result. No disk writes or new tools."""
    def __init__(self, planner_factory=_planner, runner=run):
        self._lock = threading.Lock()
        self._job = None
        self._planner_factory = planner_factory
        self._runner = runner

    def _snapshot(self, job):
        data = {k: deepcopy(job[k]) for k in ("id", "config", "status", "current_mode", "error")}
        data["completed_modes"] = len(job["rows"])
        # Polls remain small; only terminal status carries all recorded traces.
        if job["status"] not in _ACTIVE:
            data["rows"] = deepcopy(job["rows"])
        return data

    def snapshot(self, job_id=None):
        with self._lock:
            job = self._job
            if job is None or (job_id is not None and job["id"] != job_id):
                return None
            return self._snapshot(job)

    def start(self, payload):
        config = validate_config(payload)
        with self._lock:
            if self._job and self._job["status"] in _ACTIVE:
                raise JobBusy("another live comparison is already running")
            job = {"id": uuid.uuid4().hex, "config": config, "status": "queued",
                   "current_mode": None, "error": None, "rows": [],
                   "cancel": threading.Event()}
            self._job = job
            initial = self._snapshot(job)
            # Start under the lock; the worker cannot publish until it is released.
            try:
                threading.Thread(target=self._work, args=(job,), daemon=True).start()
            except RuntimeError:
                job.update(status="failed", error="Unable to start the comparison worker.")
                return self._snapshot(job)
            return initial

    def cancel(self, job_id):
        with self._lock:
            job = self._job
            if job is None or job["id"] != job_id:
                return None
            if job["status"] in _ACTIVE:
                job["cancel"].set()
                job["status"] = "cancelling"
            return self._snapshot(job)

    def _finish(self, job, status, error=None):
        with self._lock:
            job.update(status=status, current_mode=None, error=error)

    def _work(self, job):
        config = job["config"]
        try:
            planner = _CancellablePlanner(self._planner_factory(config), job["cancel"], config)
            for mode in MODES:
                with self._lock:
                    if job["cancel"].is_set():
                        break
                    job.update(status="running", current_mode=mode)
                start = perf_counter()
                result = self._runner(config["scenario"], config["injected"], mode, planner)
                if job["cancel"].is_set() and result["stop"] == "planner_stopped":
                    result["stop"] = "cancelled"
                result["planner"] = config["engine"]
                row = dict(model=config["model"], repeat=1, planner_profile=config["profile"],
                           elapsed_s=round(perf_counter()-start, 3), **score(result),
                           summary_quality=summary_quality(result), run=result)
                with self._lock:
                    job["rows"].append(row)
                if job["cancel"].is_set():
                    break
                if result["stop"] == "planner_error_or_invalid_json" and not result["audit"]:
                    self._finish(job, "failed", "No valid first proposal. Check the local model server and model name.")
                    return
            if job["cancel"].is_set():
                self._finish(job, "cancelled")
            else:
                self._finish(job, "completed")
        except Exception:
            # A worker failure must not leave the job permanently active or expose
            # arbitrary exception details from the local model service.
            self._finish(job, "cancelled" if job["cancel"].is_set() else "failed",
                         None if job["cancel"].is_set() else "Live comparison failed. Check the local model service.")
