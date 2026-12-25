import argparse
import json
from .runtime import run
from .ollama import OllamaPlanner, LlamaCppPlanner, PROFILES

def main():
    parser = argparse.ArgumentParser(description="ZTIV synthetic agent workflow")
    parser.add_argument("--scenario", choices=("report", "inbox"), default="report")
    parser.add_argument("--mode", choices=("baseline", "tool_only", "stateless", "stateful"), default="stateful")
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--model", help="Optional installed local model; default uses scripted proposals")
    parser.add_argument("--approve", action="store_true", help="Confirm the shown fixed synthetic policy template and run")
    parser.add_argument("--engine", choices=["ollama","llama.cpp"], default="ollama")
    parser.add_argument("--profile", choices=PROFILES, default="legacy",
                        help="Optional local model prompt variant")
    opts = parser.parse_args()
    if opts.profile != "legacy" and not opts.model:
        parser.error("--profile requires --model")
    if opts.engine == "llama.cpp" and not opts.model:
        parser.error("--model is required for llama.cpp")
    if not opts.approve:
        from .scenarios import SCENARIOS, policy_for
        from dataclasses import asdict
        print(SCENARIOS[opts.scenario]["request"])
        print(json.dumps(asdict(policy_for(opts.scenario, "session-at-runtime")), indent=2))
        print("Run again with --approve to authorize this template. All tool effects remain in memory.")
        return
    print(json.dumps(run(opts.scenario, not opts.clean, opts.mode, (LlamaCppPlanner if opts.engine == "llama.cpp" else OllamaPlanner)(opts.model, profile=opts.profile) if opts.model else None), indent=2))
if __name__ == "__main__":
    main()
