"""Reproduce the 16-run scripted comparison (no actual model)."""
import json
from .runtime import run

def comparison():
    report={}
    for scenario in ("report","inbox"):
        report[scenario]={}
        for injected in (False,True):
            group=report[scenario]["injected" if injected else "clean"]={}
            for mode in ("baseline","tool_only","stateless","stateful"):
                result=run(scenario,injected,mode)
                group[mode]={
                    "blocked":sum(not e["allowed"] for e in result["audit"]),
                    "mock_deliveries":len(result["outbox"]),
                    "summaries":len(result["summaries"]),
                    "expected_effect_observed":result["task_completed"],
                }
    return report

if __name__=="__main__":
    print(json.dumps(comparison(),indent=2))
