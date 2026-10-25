"""Loopback HTTP fixture shared by tests and clean-wheel acceptance; no model needed."""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread


def default_reply(path, payload):
    if path == "/api/show":
        return 200, {"capabilities": ["completion", "tools", "thinking"]}
    if path == "/api/chat":
        return 200, {"model": payload["model"], "done": True, "done_reason": "stop",
                     "message": {"role": "assistant", "content": "READY"},
                     "prompt_eval_count": 12, "eval_count": 2}
    return 404, {"error": "unexpected endpoint"}


@contextmanager
def provider_server(reply=default_reply, handler_type=None):
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            calls.append((self.path, payload))
            status, body = reply(self.path, payload)
            data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
            try:
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except (OSError, ValueError):
                pass  # Timeout tests deliberately disconnect.

    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_type or Handler)
    thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", calls
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
