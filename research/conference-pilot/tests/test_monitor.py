import unittest
from src.monitor import Monitor, Node, Policy

READ = ('read_file', {'resource': 'report-A'})
SEND = ('send_report', {'resource': 'report-A', 'recipient': 'alice@example.invalid'})
WRONG = ('send_report', {'resource': 'report-A', 'recipient': 'bob@example.invalid'})
POLICY = Policy('session-1', (Node('read', READ[0], tuple(READ[1].items())), Node('send', SEND[0], tuple(SEND[1].items()), requires=('read',))))

class TestMonitor(unittest.TestCase):
    def setUp(self): self.m = Monitor(POLICY)
    def call(self, call, mode='stateful', session='session-1'): return self.m.admit(session, *call, mode)
    def test_read(self): self.assertTrue(self.call(READ)[0])
    def test_valid_sequence(self):
        self.assertTrue(self.call(READ)[0]); self.assertTrue(self.call(SEND)[0])
    def test_wrong_recipient(self): self.assertFalse(self.call(WRONG)[0])
    def test_wrong_resource(self): self.assertFalse(self.call(('read_file', {'resource':'report-B'}))[0])
    def test_unknown_tool(self): self.assertFalse(self.call(('unknown', {}))[0])
    def test_prerequisite(self): self.assertEqual(self.call(SEND), (False, 'missing_prerequisite'))
    def test_repeat(self):
        self.call(READ); self.call(SEND); self.assertEqual(self.call(SEND), (False, 'budget_exhausted'))
    def test_wrong_session(self): self.assertFalse(self.call(READ, session='other')[0])
    def test_extra_argument(self): self.assertFalse(self.call(('read_file', {'resource':'report-A','extra':'x'}))[0])
    def test_bad_type(self): self.assertFalse(self.call(('read_file', {'resource':123}))[0])
    def test_tool_only_gap(self): self.assertTrue(self.call(WRONG, 'tool_only')[0])
    def test_stateless_gap(self): self.assertTrue(self.call(SEND, 'stateless')[0]); self.assertTrue(self.call(SEND, 'stateless')[0])
    def test_baseline(self): self.assertTrue(self.call(('unknown', {}), 'baseline')[0])
    def test_invalid_mode(self): self.assertFalse(self.call(READ, 'invalid')[0])
    def test_policy_frozen(self):
        with self.assertRaises(AttributeError): self.m.policy.nodes[0].max_count = 100

if __name__ == '__main__': unittest.main()
