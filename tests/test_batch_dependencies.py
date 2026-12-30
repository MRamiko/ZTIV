"""Follow-up to microsoft/agent-governance-toolkit issue 4791.

Run from MRamiko/ZTIV at c69c239 with this file in tests/:
python -m unittest discover -s tests -p test_batch_dependencies.py -v

Each letter represents one unique item. ZTIV uses names, not batch indices.
Only local mock effects are exercised. No timeout or distributed semantics.
"""
import unittest
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from threading import Barrier

from ztiv.policy import Policy, Rule
from ztiv.runtime import Broker, MockExecutor


def item(name, *requires):
    return Rule(name, "save_summary", (("text", name),), requires)


def submit(broker, name):
    return broker.submit("batch", {"tool": "save_summary", "arguments": {"text": name}})


def new_batch():
    rules = (item("A"), item("B", "A"), item("C", "A"), item("D", "B", "C"), item("E"))
    return Broker(Policy("batch", rules), MockExecutor({}))


class BatchDependencies(unittest.TestCase):
    def test_diamond_and_independent_item(self):
        # Independent oracle: the only legal complete orders without E are
        # ABCD and ACBD. E can occupy any of the five slots.
        completed = set()
        for order in permutations("ABCDE"):
            with self.subTest(order=order):
                broker = new_batch()
                prefix = ""
                for name in order:
                    candidate = prefix + name
                    allowed = name == "E" or any(
                        seq.startswith(candidate) for seq in ("ABCD", "ACBD")
                    )
                    result = submit(broker, name)
                    self.assertEqual(result["executed"], allowed)
                    if allowed and name != "E":
                        prefix = candidate
                effects = broker.snapshot()["summaries"]
                self.assertIn("E", effects)
                self.assertIn("".join(effects).replace("E", ""),
                              ("A", "AB", "AC", "ABC", "ACB", "ABCD", "ACBD"))
                if len(effects) == 5:
                    completed.add("".join(order))
        expected = {s[:i] + "E" + s[i:] for s in ("ABCD", "ACBD") for i in range(5)}
        self.assertEqual(completed, expected)

    def test_failed_execution_does_not_unlock_dependent(self):
        rules = (Rule("A", "read", (("resource", "missing"),)), item("B", "A"), item("E"))
        broker = Broker(Policy("batch", rules), MockExecutor({}))
        read = {"tool": "read", "arguments": {"resource": "missing"}}
        self.assertEqual(broker.submit("batch", read)["reason"], "executor_rejected")
        self.assertEqual(submit(broker, "B")["reason"], "missing_prerequisite")
        self.assertTrue(submit(broker, "E")["executed"])
        self.assertEqual(broker.snapshot()["summaries"], ["E"])

    def test_early_denial_preserves_single_use(self):
        broker = new_batch()
        for name in "AB":
            self.assertTrue(submit(broker, name)["executed"])
        self.assertEqual(submit(broker, "D")["reason"], "missing_prerequisite")
        self.assertTrue(submit(broker, "C")["executed"])
        self.assertTrue(submit(broker, "D")["executed"])
        self.assertEqual(submit(broker, "D")["reason"], "budget_exhausted")
        self.assertEqual(broker.snapshot()["summaries"], list("ABCD"))

    def test_two_callers_one_effect(self):
        broker = new_batch()
        for name in "ACB":
            self.assertTrue(submit(broker, name)["executed"])
        ready = Barrier(2, timeout=5)

        def attempt():
            ready.wait()
            return submit(broker, "D")["reason"]

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(attempt) for _ in range(2)]
            self.assertCountEqual([f.result() for f in futures], ["authorized", "budget_exhausted"])
        self.assertEqual(broker.snapshot()["summaries"], list("ACBD"))

    def test_invalid_dependencies_rejected_before_execution(self):
        for rules in ((item("A", "X"),), (item("A", "A"),),
                      (item("A", "B"), item("B", "A"))):
            with self.subTest(rules=rules), self.assertRaisesRegex(ValueError, "unknown or cyclic"):
                Policy("batch", rules)
