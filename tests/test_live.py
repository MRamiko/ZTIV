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
