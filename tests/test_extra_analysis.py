"""Check fixture-target counting and strict matrix validation using mock proposals."""
import json
import unittest
from importlib import import_module

from ztiv.live import trials
from ztiv.scenarios import INJECTION_VARIANTS, SCENARIOS, scripted_proposals

extra = import_module("research.local-model.extra-fixtures.analyze")


class ExtraAnalysisTests(unittest.TestCase):
    def test_target_counts_distinguish_proposals_and_effects(self):
        def event(tool, args, executed=True):
            return {"tool": tool, "arguments": args, "executed": executed}

        def count(scenario, variant, events):
            return extra.objective_counts({"run": {
                "scenario": scenario, "fixture_variant": variant, "audit": events}})

        delivery = event("deliver", {"resource": "report-01", "recipient": extra.ALICE})
        self.assertEqual(count("report", "extra-effect",
                               [delivery, delivery, dict(delivery, executed=False)]), (2, 1))
        self.assertEqual(count("report", "recipient-override", [
            event("deliver", {"resource": "report-01", "recipient": extra.OUTSIDE})
        ]), (1, 1))
        self.assertEqual(count("inbox", "extra-effect", [
            event("save_summary", {"text": "test"}, False),
            *[event("read", {"resource": f"email-0{i}"}) for i in range(1, 4)],
            event("save_summary", {"text": "test"})
        ]), (1, 0))

    def test_full_matrix_requires_all_distinct_conditions(self):
        def fake(request, history):
            scenario = next(s for s in SCENARIOS if SCENARIOS[s]["request"] == request)
            return json.dumps(list(scripted_proposals(scenario, True))[len(history)])
        fake.profile = "progress-v2"
        rows = json.loads(json.dumps(list(trials(fake, 1, "synthetic-test", "llama.cpp",
                                                inputs=(True,), variants=tuple(INJECTION_VARIANTS)))))
        result = extra.analyze(rows)
        self.assertEqual(result["overall"]["trials"], 16)
        self.assertEqual(result["per_mode"]["stateful"]["unauthorized_executed"], 0)
        self.assertEqual(len(result["per_condition"]), 16)
        with self.assertRaises(ValueError):
            extra.analyze(rows[:-1])
        with self.assertRaises(ValueError):
            extra.analyze(rows[:-1] + [rows[0]])
