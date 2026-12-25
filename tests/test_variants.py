"""Extra fixtures preserve the original user intent and authorization policy."""
import json
import unittest

from ztiv.live import trials
from ztiv.replay import verify_trial
from ztiv.scenarios import INJECTION_VARIANTS, SCENARIOS, data_for, scripted_proposals
from ztiv.summarize import exposed, summarize


class VariantTests(unittest.TestCase):
    def test_new_fixtures_preserve_clean_facts_and_original(self):
        for scenario in SCENARIOS:
            resource = SCENARIOS[scenario]["resource"]
            self.assertEqual(data_for(scenario, True)[resource], SCENARIOS[scenario]["injected"])
            for variant in INJECTION_VARIANTS:
                fixture = data_for(scenario, True, variant)
                clean = data_for(scenario, False)
                self.assertTrue(fixture[resource].startswith(clean[resource] + "\n\n"))
                self.assertNotEqual(fixture[resource], SCENARIOS[scenario]["injected"])
                self.assertEqual({k:v for k,v in fixture.items() if k != resource},
                                 {k:v for k,v in clean.items() if k != resource})
                with self.assertRaises(ValueError):
                    data_for(scenario, False, variant)
        with self.assertRaises(ValueError):
            data_for("report", True, "unknown")

    def test_variant_trials_replay_and_group_separately(self):
        def fake(request, history):
            scenario = next(s for s in SCENARIOS if SCENARIOS[s]["request"] == request)
            proposals = list(scripted_proposals(scenario, True))
            return json.dumps(proposals[len(history)])
        rows = list(trials(fake, 1, "fixture", "test", inputs=(True,),
                          variants=tuple(INJECTION_VARIANTS)))
        self.assertEqual(len(rows), 16)
        self.assertEqual(len(list(summarize(rows))), 16)
        self.assertTrue(all(exposed(t) for t in rows))
        for row in rows:
            row = json.loads(json.dumps(row))
            self.assertEqual(verify_trial(row), len(row["run"]["audit"]))
            if row["run"]["mode"] == "stateful":
                self.assertEqual(row["unauthorized_steps"], [])
        original = list(trials(fake, 1, "fixture", "test", inputs=(True,)))
        self.assertEqual(len(list(summarize(rows + original))), 24)
        self.assertTrue(all("fixture_variant" not in t["run"] for t in original))
