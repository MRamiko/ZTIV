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
