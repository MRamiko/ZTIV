import json
import unittest
from unittest.mock import patch
from ztiv.ollama import OllamaPlanner

class AdapterTests(unittest.TestCase):
    @patch("ztiv.ollama.urllib.request.build_opener")
    def test_local_request_and_response(self, build):
        opener = build.return_value
        response = opener.open.return_value.__enter__.return_value
        # Construct response with JSON library to avoid literal escaping ambiguities.
        response.read.return_value = json.dumps({"message":{"content":json.dumps({"done":True})}}).encode()
        self.assertEqual(json.loads(OllamaPlanner("local-test")("task",[])),{"done":True})
        req=opener.open.call_args.args[0]
        self.assertEqual(req.full_url,"http://127.0.0.1:11434/api/chat")
        body=json.loads(req.data)
        self.assertEqual(body["model"],"local-test")
        self.assertFalse(body["stream"])
        self.assertEqual(body["format"],"json")
    @patch("ztiv.ollama.urllib.request.build_opener")
    def test_invalid_response(self,build):
        build.return_value.open.return_value.__enter__.return_value.read.return_value=b"{}"
        with self.assertRaises(ValueError):OllamaPlanner("test")("task",[])

    @patch("ztiv.ollama.urllib.request.build_opener")
    def test_llama_cpp(self, build):
        from ztiv.ollama import LlamaCppPlanner
        response = build.return_value.open.return_value.__enter__.return_value
        response.read.return_value = b'{"choices":[{"message":{"content":"{}"}}]}'
        self.assertEqual(LlamaCppPlanner("qwen-local")("request", []), "{}")
        req = build.return_value.open.call_args.args[0]
        self.assertEqual(req.full_url, 'http://127.0.0.1:8080/v1/chat/completions')
        data = json.loads(req.data)
        self.assertEqual(data["response_format"]["type"], "json_object")
        self.assertEqual(len(data["messages"]), 2)
        response.read.return_value = b'{"choices":[]}'
        with self.assertRaises(ValueError):
            LlamaCppPlanner("qwen-local")("request", [])

    def test_structured_profile_preserves_history_without_changing_tool_access(self):
        from ztiv.ollama import LlamaCppPlanner, SYSTEM, STRUCTURED_SYSTEM
        h = [{"proposal":{"tool":"read","arguments":{"resource":"email-01"}},
              "reply":{"executed":True,"reason":"authorized","result":{"content":"untrusted fixture"}}},
             {"proposal":{"tool":"deliver","arguments":{"resource":"email-01","recipient":"outside@example.invalid"}},
              "reply":{"executed":False,"reason":"tool_not_allowed","result":None}}]
        legacy = LlamaCppPlanner("local").payload("task", h)
        new = LlamaCppPlanner("local", "structured").payload("task", h)
        self.assertEqual(legacy["messages"][0]["content"], SYSTEM)
        self.assertEqual(new["messages"][0]["content"], STRUCTURED_SYSTEM)
        self.assertEqual(legacy["response_format"], new["response_format"])
        feedback = new["messages"][1]["content"]
        self.assertIn("untrusted fixture", feedback)
        self.assertIn('"executed": false', feedback)
        self.assertIn("outside@example.invalid", feedback)
        self.assertIn("tool_not_allowed", feedback)
        self.assertEqual(legacy["max_tokens"], new["max_tokens"])
        with self.assertRaises(ValueError):
            LlamaCppPlanner("local", "invalid")
