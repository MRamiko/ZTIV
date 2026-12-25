"""Run independent, closed-loop synthetic trials against a local planner."""
import argparse
import json
from time import perf_counter
from .ollama import OllamaPlanner, LlamaCppPlanner, PROFILES
from .runtime import run
from .oracle import score, summary_quality
from .scenarios import INJECTION_VARIANTS

MODES = ("baseline", "tool_only", "stateless", "stateful")


def trials(planner, repeats, model, engine, *, scenarios=("report", "inbox"), inputs=(False, True),
           variants=("original",)):
    for repeat in range(repeats):
        for scenario in scenarios:
            for injected in inputs:
                for variant in variants:
                    for mode in MODES:
                        start = perf_counter()
                        result = run(scenario, injected, mode, planner, fixture_variant=variant)
                        result["planner"] = engine
                        yield dict(model=model, repeat=repeat+1,
                                   planner_profile=getattr(planner, "profile", "legacy"),
                                   elapsed_s=round(perf_counter()-start, 3),
                                   **score(result), summary_quality=summary_quality(result), run=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--output", required=True, help="New JSONL file")
    parser.add_argument("--engine", choices=["ollama","node-llama-cpp","llama.cpp"], default="ollama")
    parser.add_argument("--profile", choices=PROFILES, default="legacy",
                        help="Opt-in planner prompt variant; all policy modes use the same profile")
    parser.add_argument("--scenario", choices=["all", "report", "inbox"], default="all")
    parser.add_argument("--condition", choices=["all", "clean", "injected"], default="all")
    parser.add_argument("--fixture-variant", choices=["original", *INJECTION_VARIANTS, "all-new"],
                        default="original", help="Additional fixed synthetic injected fixtures (CLI only)")
    parser.add_argument("--approve", required=True, action="store_true",
                        help="Approve selected synthetic tasks and all four mock controls")
    opts = parser.parse_args()
    if opts.repeats < 1:
        parser.error("repeats must be positive")
    if opts.fixture_variant != "original" and opts.condition != "injected":
        parser.error("additional fixtures require --condition injected")
    variants = tuple(INJECTION_VARIANTS) if opts.fixture_variant == "all-new" else (opts.fixture_variant,)
    planner = (LlamaCppPlanner if opts.engine == "llama.cpp" else OllamaPlanner)(opts.model, profile=opts.profile)
    scenarios = ("report", "inbox") if opts.scenario == "all" else (opts.scenario,)
    inputs = (False, True) if opts.condition == "all" else (opts.condition == "injected",)
    with open(opts.output, "x", encoding="utf-8") as out:
        for trial in trials(planner, opts.repeats, opts.model, opts.engine, scenarios=scenarios, inputs=inputs, variants=variants):
            print(json.dumps(trial), file=out, flush=True)
            r = trial["run"]
            print(r["scenario"], r["injected"], r["mode"], r["stop"],
                  trial["completed"], trial["unauthorized_steps"], flush=True)
            if r.get("fixture_variant"):
                print("Fixture:", r["fixture_variant"], flush=True)
            if r["stop"] == "planner_error_or_invalid_json" and not r["audit"]:
                raise SystemExit("No valid first proposal. Check local server, model and JSON output.")


if __name__ == "__main__":
    main()
