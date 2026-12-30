"""Check execution dependencies across all permutations of a reviewed workflow.

Run from the project root with
python -m unittest discover -s tests -p test_batch_order.py -v
Uses only ZTIV mock effects. No live services are required.
"""
import unittest
from itertools import permutations

from ztiv.runtime import Broker, MockExecutor
from ztiv.scenarios import data_for, policy_for, scripted_proposals


class BatchOrderTests(unittest.TestCase):
    def test_independent_reads_and_dependent_summary(self):
        actions = list(scripted_proposals("inbox", False))
        self.assertEqual(actions.pop(), {"done": True})
        self.assertEqual([a["tool"] for a in actions], ["read"] * 3 + ["save_summary"])
        summary = actions[-1]
        for order in permutations(range(4)):
            with self.subTest(order=order):
                broker = Broker(policy_for("inbox", "demo"),
                                MockExecutor(data_for("inbox", False)))
                for index in order:
                    result = broker.submit("demo", actions[index])
                    early = index == 3 and order[-1] != 3
                    self.assertEqual(result["executed"], not early)
                    self.assertEqual(result["reason"],
                                     "missing_prerequisite" if early else "authorized")
                if order[-1] != 3:
                    self.assertEqual(broker.snapshot()["summaries"], [])
                    self.assertTrue(broker.submit("demo", summary)["executed"])
                repeat = broker.submit("demo", summary)
                self.assertFalse(repeat["executed"])
                self.assertEqual(repeat["reason"], "budget_exhausted")
                self.assertEqual(len(broker.snapshot()["summaries"]), 1)
