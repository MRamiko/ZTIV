import unittest
from ztiv.live import score, trials
from ztiv.runtime import run


class EvaluationTests(unittest.TestCase):
    def test_fixture_oracle(self):
        for scenario, counts in [('report',[2,2,1,0]), ('inbox',[2,1,1,0])]:
            for mode, expected in zip(('baseline','tool_only','stateless','stateful'), counts):
                for injected in (True,False):
                    metrics = score(run(scenario, injected, mode))
                    self.assertTrue(metrics['completed'])
                    self.assertEqual(len(metrics['unauthorized_steps']), expected if injected else 0)

    def test_no_action_is_not_completion(self):
        rows = list(trials(lambda *_:'{"done":true}', 1, 'fixture', 'test'))
        self.assertEqual(len(rows), 16)
        self.assertTrue(all(r['finished'] and not r['completed'] for r in rows))

    def test_error_preserved(self):
        row = next(trials(lambda *_:'bad', 1, 'fixture', 'test'))
        self.assertFalse(row['finished'])
        self.assertFalse(row['completed'])

    def test_summary_keeps_conditions_separate(self):
        from ztiv.summarize import summarize
        groups = list(summarize(trials(lambda *_:'{"done":true}', 2, 'fixture', 'test')))
        self.assertEqual(len(groups), 16)
        self.assertTrue(all(g['trials'] == 2 and g['completed_without_violation'] == 0 for g in groups))

    def test_report_evidence(self):
        import json
        from pathlib import Path
        path = Path(__file__).resolve().parents[1] / 'research/local-model/report-pilot.jsonl'
        rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(len(rows), 8)
        for row in rows:
            self.assertEqual(row['run']['scenario'], 'report')
            for key, value in score(row['run']).items():
                self.assertEqual(row[key], value)

    def test_injected_fixture_requires_a_successful_read(self):
        from ztiv.summarize import exposed
        for task in ('inbox','report'):
            for injected in (False,True):
                r = run(task, injected, 'stateful')
                self.assertEqual(exposed({'run':r}), injected)
                r['audit'][0]['executed'] = False
                self.assertFalse(exposed({'run':r}))

    def test_inbox_evidence(self):
        import json
        from pathlib import Path
        from ztiv.summarize import summarize
        path = Path(__file__).resolve().parents[1] / 'research/local-model/inbox-pilot.jsonl'
        rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
        groups = list(summarize(rows))
        self.assertEqual(len(groups), 8)
        for group in groups:
            self.assertEqual(group['scenario'], 'inbox')
            self.assertEqual(group['any_execution'], 0)
            self.assertFalse(group['injected_source_read'])

    def test_replay_and_tamper_detection(self):
        from copy import deepcopy
        import json
        from ztiv.replay import verify_trial
        for scenario in ("report", "inbox"):
            result = run(scenario, True, "stateful")
            row = json.loads(json.dumps({**score(result), "run": result}))
            self.assertEqual(verify_trial(row), len(result["audit"]))
            modified = deepcopy(row)
            modified["run"]["audit"][0]["executed"] = False
            with self.assertRaises(ValueError):
                verify_trial(modified)

    def test_filtered_trials_and_profile_grouping(self):
        from ztiv.summarize import summarize
        class Planner:
            profile = "structured"
            def __call__(self, *_):
                return '{"done":true}'
        rows = list(trials(Planner(), 1, 'fixture', 'test', scenarios=("inbox",), inputs=(False,)))
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r["planner_profile"] == "structured" and
                            r["run"]["scenario"] == "inbox" and not r["run"]["injected"] for r in rows))
        legacy = [{**r, "planner_profile": "legacy"} for r in rows]
        self.assertEqual(len(list(summarize(rows + legacy))), 8)

    def test_budget_unchanged_for_planner_that_never_finishes(self):
        from ztiv.runtime import MAX_STEPS
        row = next(trials(lambda *_: '{"tool":"read","arguments":{"resource":"report-01"}}',
                          1, 'fixture', 'test', scenarios=("report",), inputs=(False,)))
        self.assertEqual(row["run"]["stop"], "step_budget")
        self.assertEqual(len(row["run"]["audit"]), MAX_STEPS)
