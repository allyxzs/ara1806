"""Local HTTP server: 127.0.0.1 only, standard library only."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import DEMO_INPUT, plan_route
from .web import PAGE_HTML

PORT = 18060


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the terminal quiet
        pass

    def _json(self, status, value):
        body = json.dumps(value).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            body = PAGE_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara1806", "porta": PORT})
        elif self.path == "/api/demo":
            self._json(200, plan_route(DEMO_INPUT))
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/plan":
            self._json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(length) or b"{}")
            # The page sends only the pace; fall back to the demo segments.
            if "segments" not in data:
                data = {"pace_kmh": data.get("pace_kmh", 4.8),
                         "segments": DEMO_INPUT["segments"]}
            self._json(200, plan_route(data))
        except (ValueError, TypeError, json.JSONDecodeError) as err:
            self._json(400, {"error": str(err)})


def serve():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"ara1806 Walking Route Planner at http://127.0.0.1:{PORT}")
    server.serve_forever()
