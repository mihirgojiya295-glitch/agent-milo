"""Stdlib HTTP API: GET /health, GET /tools, POST /chat {"message": "..."}"""
from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from .agent import Milo

TOOLS = ["calculator", "unit_convert", "kb_search", "code_write", "code_explain",
         "file_read", "image_create", "video_create", "memory", "datetime", "llm (optional)"]

def serve(host="127.0.0.1", port=8765, milo=None):
    milo = milo or Milo(memory_path="milo-memory.json")
    class Handler(BaseHTTPRequestHandler):
        def _send(self, obj, status=200):
            body = json.dumps(obj).encode()
            self.send_response(status); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            if self.path == "/health": self._send({"status": "ok", "agent": "milo"})
            elif self.path == "/tools": self._send({"tools": TOOLS})
            else: self._send({"error": "not found"}, 404)
        def do_POST(self):
            if self.path != "/chat": return self._send({"error": "not found"}, 404)
            try:
                data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                self._send(milo.chat(str(data["message"])))
            except (ValueError, KeyError) as e:
                self._send({"error": f"send JSON like {{\"message\": \"hi\"}} ({e})"}, 400)
        def log_message(self, *a): pass
    print(f"Agent Milo API on http://{host}:{port}  (POST /chat)")
    HTTPServer((host, port), Handler).serve_forever()
