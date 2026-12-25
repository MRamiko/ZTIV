"""Test live-job orchestration without a real model server."""
import http.client
import json
import threading
import time
import unittest
from http.server import ThreadingHTTPServer

from ztiv.jobs import JobBusy, LiveJobs, validate_config
from ztiv.replay import verify_trial
from ztiv.scenarios import scripted_proposals
from ztiv.server import HOST, Handler


def config(**changes):
    return dict(scenario="report", injected=True, approved=True,
                engine="llama.cpp", model="fixture", profile="progress-v2") | changes


def fake_factory(cfg):
    proposals = list(scripted_proposals(cfg["scenario"], cfg["injected"]))
    return lambda request, history: json.dumps(proposals[len(history)])


def terminal(jobs, job_id):
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        result = jobs.snapshot(job_id)
        if result["status"] in {"completed", "failed", "cancelled"}:
            return result
        time.sleep(0.005)
    raise AssertionError("job did not finish")


class JobTests(unittest.TestCase):
    def test_config_validation(self):
        self.assertEqual(validate_config(config()), config())
        for bad in (config(approved=False), config(engine="https://example.invalid"),
                    config(model=""), config(model="space here"), config(profile="nonexistent"),
                    config(scenario=["report"]), config(injected=1), config(url="http://outside.invalid")):
            with self.assertRaises(ValueError):
                validate_config(bad)

    def test_full_job_and_replay(self):
        jobs = LiveJobs(fake_factory)
        started = jobs.start(config())
        self.assertEqual(started["status"], "queued")
        self.assertNotIn("rows", started)
        end = terminal(jobs, started["id"])
        self.assertEqual(end["status"], "completed")
        self.assertEqual(end["completed_modes"], 4)
        self.assertEqual([row["run"]["mode"] for row in end["rows"]],
                         ["baseline", "tool_only", "stateless", "stateful"])
        self.assertEqual([len(row["unauthorized_steps"]) for row in end["rows"]], [2, 2, 1, 0])
        self.assertTrue(all(row["model"] == "fixture" and row["planner_profile"] == "progress-v2"
                            and row["run"]["planner_profile"] == "progress-v2" for row in end["rows"]))
        # Round trip before replay, as an actual JSONL export would be.
        self.assertEqual(sum(verify_trial(json.loads(json.dumps(row))) for row in end["rows"]), 16)
        end["rows"].clear()
        self.assertEqual(len(jobs.snapshot()["rows"]), 4)

    def test_cancel_and_single_active_job(self):
        entered, release = threading.Event(), threading.Event()
        def factory(_):
            def planner(*_):
                entered.set()
                release.wait(2)
                return '{"tool":"read","arguments":{"resource":"report-01"}}'
            return planner
        jobs = LiveJobs(factory)
        started = jobs.start(config())
        try:
            self.assertTrue(entered.wait(1))
            with self.assertRaises(JobBusy):
                jobs.start(config())
            self.assertIsNone(jobs.cancel("unknown"))
            self.assertEqual(jobs.cancel(started["id"])["status"], "cancelling")
        finally:
            release.set()
        end = terminal(jobs, started["id"])
        self.assertEqual(end["status"], "cancelled")
        self.assertEqual(len(end["rows"]), 1)
        self.assertEqual(end["rows"][0]["run"]["stop"], "cancelled")
        self.assertEqual(end["rows"][0]["run"]["audit"], [])
        self.assertFalse(end["rows"][0]["finished"])

    def test_invalid_first_response_marks_partial_failure(self):
        jobs = LiveJobs(lambda _: lambda *_: "not a JSON object")
        end = terminal(jobs, jobs.start(config())["id"])
        self.assertEqual(end["status"], "failed")
        self.assertEqual(len(end["rows"]), 1)
        self.assertFalse(end["rows"][0]["completed"])
        self.assertIn("No valid first proposal", end["error"])


class HttpTests(unittest.TestCase):
    def setUp(self):
        jobs = LiveJobs(fake_factory)
        class TestHandler(Handler):
            def log_message(self, *_):
                pass
        TestHandler.jobs = jobs
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), TestHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.jobs = jobs

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=1)

    def request(self, method, path, payload=None, origin=True, ui=True):
        headers = {"Host": HOST}
        if method == "POST":
            headers["Content-Type"] = "application/json"
            if origin:
                headers["Origin"] = "http://" + HOST
        if ui:
            headers["X-ZTIV-UI"] = "1"
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=3)
        try:
            conn.request(method, path, body=json.dumps(payload) if payload is not None else None,
                         headers=headers)
            response = conn.getresponse()
            return response.status, json.loads(response.read())
        finally:
            conn.close()

    def test_scripted_contract_and_live_access(self):
        code, data = self.request("GET", "/api/scenarios")
        self.assertEqual(code, 200)
        self.assertEqual(len(data), 2)
        code, data = self.request("POST", "/api/run",
                                  {"scenario": "report", "injected": True, "approved": True})
        self.assertEqual(code, 200)
        self.assertEqual(set(data), {"baseline", "tool_only", "stateless", "stateful"})
        self.assertTrue(all(r["planner"] == "scripted" for r in data.values()))
        self.assertEqual(self.request("POST", "/api/live/start", config(), origin=False)[0], 403)
        self.assertEqual(self.request("POST", "/api/live/start", config(), ui=False)[0], 403)
        self.assertEqual(self.request("GET", "/api/live/status", ui=False)[0], 403)
        self.assertEqual(self.request("POST", "/api/live/start", config(approved=False))[0], 400)
        code, data = self.request("POST", "/api/live/start", config())
        self.assertEqual(code, 202)
        job_id = data["job"]["id"]
        terminal(self.jobs, job_id)
        code, data = self.request("GET", "/api/live/status?job=" + job_id)
        self.assertEqual(code, 200)
        self.assertEqual(data["job"]["status"], "completed")
        self.assertEqual(len(data["job"]["rows"]), 4)
        self.assertEqual(self.request("GET", "/api/live/status?job=missing")[0], 404)
