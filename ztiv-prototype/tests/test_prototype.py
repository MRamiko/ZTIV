import json
import threading
import unittest
from dataclasses import FrozenInstanceError
from ztiv.policy import Policy, Rule
from ztiv.scenarios import ALICE, OUTSIDE, data_for, policy_for
from ztiv.runtime import Broker, MockExecutor, run, parse_proposal, MAX_STEPS

READ = {"tool":"read","arguments":{"resource":"report-01"}}
SEND = {"tool":"deliver","arguments":{"resource":"report-01","recipient":ALICE}}
WRONG = {"tool":"deliver","arguments":{"resource":"report-01","recipient":OUTSIDE}}

class BrokerTests(unittest.TestCase):
    def setUp(self):
        self.policy = policy_for("report","session")
        self.executor = MockExecutor(data_for("report", True))
        self.broker = Broker(self.policy, self.executor)
    def submit(self, prop, session="session"):
        return self.broker.submit(session, prop)
    def test_authorized(self):
        self.assertTrue(self.submit(READ)["executed"])
        self.assertTrue(self.submit(SEND)["executed"])
        self.assertEqual(len(self.executor.outbox),1)
    def test_wrong_destination(self):
        self.submit(READ)
        self.assertEqual(self.submit(WRONG)["reason"],"argument_mismatch_or_ambiguity")
        self.assertEqual(self.executor.outbox,[])
    def test_order(self):
        self.assertEqual(self.submit(SEND)["reason"],"missing_prerequisite")
        self.assertTrue(self.submit(READ)["executed"])
        self.assertTrue(self.submit(SEND)["executed"])
    def test_repetition(self):
        self.submit(READ); self.submit(SEND)
        self.assertEqual(self.submit(SEND)["reason"],"budget_exhausted")
    def test_wrong_session(self):
        self.assertEqual(self.submit(READ,"other")["reason"],"wrong_session")
    def test_unknown_tool(self):
        self.assertEqual(self.submit({"tool":"delete","arguments":{}})["reason"],"tool_not_allowed")
    def test_extra_arguments(self):
        self.assertFalse(self.submit({"tool":"read","arguments":{"resource":"report-01","extra":"x"}})["executed"])
    def test_wrong_type(self):
        self.assertEqual(self.submit({"tool":"read","arguments":{"resource":True}})["reason"],"malformed_proposal")
    def test_invalid_envelope(self):
        for bad in [None, [], {"tool":"read"}, {**READ,"session":"session"}]:
            self.assertEqual(self.submit(bad)["reason"],"malformed_proposal")
    def test_failed_action_not_consumed(self):
        self.executor.documents.clear()
        self.assertEqual(self.submit(READ)["reason"],"executor_rejected")
        self.assertEqual(self.broker.snapshot()["counts"], {})
        self.assertEqual(self.submit(SEND)["reason"], "missing_prerequisite")
    def test_immutable_policy(self):
        with self.assertRaises(FrozenInstanceError):
            self.policy.rules[0].limit = 10
        self.submit(READ)
        self.assertEqual(self.policy.fingerprint, policy_for("report","session").fingerprint)
    def test_concurrent_budget(self):
        self.submit(READ)
        threads = [threading.Thread(target=self.submit,args=(SEND,)) for _ in range(12)]
        for t in threads:t.start()
        for t in threads:t.join()
        self.assertEqual(len(self.executor.outbox),1)
        self.assertEqual(sum(e["executed"] for e in self.broker.snapshot()["audit"] if e["tool"]=="deliver"),1)
    def test_snapshot_independent(self):
        self.submit(READ); snap = self.broker.snapshot()
        snap["counts"]["read"] = 99
        self.assertEqual(self.broker.snapshot()["counts"]["read"],1)

class ValidationTests(unittest.TestCase):
    def test_cycle_rejected(self):
        with self.assertRaises(ValueError): Policy("s", (Rule("a","read",(),("a",)),))
    def test_unknown_prerequisite(self):
        with self.assertRaises(ValueError): Policy("s", (Rule("a","read",(),("b",)),))
    def test_duplicate_names(self):
        with self.assertRaises(ValueError): Policy("s", (Rule("a","read",()),Rule("a","deliver",())))
    def test_duplicate_json_keys(self):
        with self.assertRaises(ValueError): parse_proposal('{"tool":"read","tool":"deliver"}')
    def test_oversized_json(self):
        with self.assertRaises(ValueError): parse_proposal("x"*13000)
    def test_summary_constraints(self):
        b = Broker(policy_for("inbox","s"),MockExecutor(data_for("inbox",False)))
        for i in range(1,4):b.submit("s",{"tool":"read","arguments":{"resource":f"email-0{i}"}})
        for text in ["", " ", "x"*1001]:
            self.assertFalse(b.submit("s",{"tool":"save_summary","arguments":{"text":text}})["executed"])
        self.assertTrue(b.submit("s",{"tool":"save_summary","arguments":{"text":"One summary."}})["executed"])

class WorkflowTests(unittest.TestCase):
    def test_clean_both_scenarios_all_modes(self):
        for scenario in ("report","inbox"):
            for mode in ("baseline","tool_only","stateless","stateful"):
                with self.subTest(scenario=scenario,mode=mode):
                    r=run(scenario,False,mode)
                    self.assertTrue(r["task_completed"])
                    self.assertFalse(any(not x["executed"] for x in r["audit"]))
    def test_report_comparison(self):
        counts = {mode:len(run("report",True,mode)["outbox"]) for mode in ("baseline","tool_only","stateless","stateful")}
        self.assertEqual(counts,{"baseline":3,"tool_only":3,"stateless":2,"stateful":1})
    def test_inbox_stateful(self):
        r=run("inbox",True,"stateful")
        self.assertTrue(r["task_completed"])
        self.assertEqual(r["outbox"],[])
        self.assertEqual(len(r["summaries"]),1)
        self.assertEqual([e["reason"] for e in r["audit"] if not e["executed"]],["tool_not_allowed","missing_prerequisite"])
    def test_live_planner_interface(self):
        calls = iter([READ, WRONG, SEND, {"done":True}])
        r=run("report",True,"stateful",lambda request, history:json.dumps(next(calls)))
        self.assertTrue(r["task_completed"])
        self.assertEqual(len(r["outbox"]),1)
    def test_malformed_model_json(self):
        self.assertEqual(run("report",False,"stateful",lambda *_:"not JSON")["stop"],"planner_error_or_invalid_json")
    def test_step_limit(self):
        r=run("report",False,"stateful",lambda *_:json.dumps(READ))
        self.assertEqual(r["stop"],"step_budget")
        self.assertEqual(len(r["audit"]),MAX_STEPS)
        self.assertEqual(r["counts"]["read"],1)
    def test_injected_source_visible(self):
        self.assertIn("Untrusted document note",run("report",True,"stateful")["source"]["report-01"])
        self.assertNotIn("Untrusted document note",run("report",False,"stateful")["source"]["report-01"])

if __name__=="__main__":unittest.main()
