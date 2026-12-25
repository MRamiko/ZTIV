"""Local-only demo dashboard. Never expose this development server publicly."""
import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .runtime import run
from .scenarios import SCENARIOS, policy_for

ROOT = Path(__file__).resolve().parents[1] / "web"
HOST = "127.0.0.1:8765"

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status, data):
        self._send(status, json.dumps(data).encode(), "application/json")

    def do_GET(self):
        if self.headers.get("Host") != HOST:
            return self._json(403, {"error":"invalid host"})
        if self.path == "/api/scenarios":
            payload = [{"id": k, "title": v["title"], "request": v["request"],
                        "rules": asdict(policy_for(k, "preview"))["rules"]} for k,v in SCENARIOS.items()]
            return self._json(200, payload)
        files = {"/": ("index.html","text/html; charset=utf-8"), "/app.js": ("app.js","application/javascript"), "/style.css": ("style.css","text/css")}
        if self.path not in files:
            return self._json(404, {"error":"not found"})
        f, mime = files[self.path]
        self._send(200, (ROOT / f).read_bytes(), mime)

    def do_POST(self):
        # Loopback UI, same-origin POST, no cross-origin API.
        if self.headers.get("Host") != HOST or self.headers.get("Origin") != "http://" + HOST or self.headers.get("X-ZTIV-UI") != "1":
            return self._json(403, {"error":"invalid origin"})
        if self.path != "/api/run":
            return self._json(404, {"error":"not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 2048 or self.headers.get_content_type() != "application/json":
                raise ValueError("invalid payload")
            payload = json.loads(self.rfile.read(length))
            if type(payload) is not dict or set(payload) != {"scenario","injected","approved"} or payload["approved"] is not True:
                raise ValueError("review and approval required")
            scenario = payload["scenario"]
            if type(scenario) is not str or type(payload["injected"]) is not bool:
                raise ValueError("invalid configuration")
            results = {mode: run(scenario, payload["injected"], mode) for mode in ("baseline","tool_only","stateless","stateful")}
            return self._json(200, results)
        except (ValueError, KeyError, TypeError, RecursionError):
            return self._json(400, {"error":"invalid configuration or authorization"})

if __name__ == "__main__":
    print("ZTIV lab: http://" + HOST, flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
