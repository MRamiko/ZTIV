"""Verify archived synthetic traces by replaying captured tool proposals.

Malformed proposal envelopes are not stored in the original audit log. Replay
uses an empty object for that class, preserving the rejection category but
not claiming to reconstruct the model's original response.
"""
import argparse
import json
from dataclasses import asdict
from .oracle import score, summary_quality
from .runtime import Broker, MockExecutor
from .scenarios import data_for, policy_for


def verify_trial(trial):
    run = trial["run"]
    policy = policy_for(run["scenario"], run["policy"]["session"])
    source = data_for(run["scenario"], run["injected"], run.get("fixture_variant", "original"))
    if (policy.fingerprint != run["policy_fingerprint"] or
            json.loads(json.dumps(asdict(policy))) != run["policy"] or
            source != run["source"]):
        raise ValueError("policy or fixture mismatch")
    broker = Broker(policy, MockExecutor(source), run["mode"])
    for event in run["audit"]:
        proposal = {} if event["reason"] == "malformed_proposal" else {
            "tool": event["tool"], "arguments": event["arguments"]}
        broker.submit(policy.session, proposal)
    actual = broker.snapshot()
    for key in ("counts", "outbox", "summaries"):
        if actual[key] != run[key]:
            raise ValueError(f"effect mismatch: {key}")
    for before, after in zip(run["audit"], actual["audit"], strict=True):
        for key in ("step", "allowed", "executed", "reason", "rule"):
            if before[key] != after[key]:
                raise ValueError(f"decision mismatch: step {before['step']} {key}")
    for key, value in score(run).items():
        if trial[key] != value:
            raise ValueError(f"score mismatch: {key}")
    if "summary_quality" in trial and trial["summary_quality"] != summary_quality(run):
        raise ValueError("score mismatch: summary_quality")
    return len(actual["audit"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    opts = parser.parse_args()
    with open(opts.file, encoding="utf-8-sig") as source:
        trials = [json.loads(line) for line in source if line.strip()]
    if not trials:
        parser.error("no trials")
    steps = sum(verify_trial(trial) for trial in trials)
    print(f"Verified {len(trials)} captured trials and {steps} decisions")


if __name__ == "__main__":
    main()
