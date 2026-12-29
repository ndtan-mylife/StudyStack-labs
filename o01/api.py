"""The app behind the proxy. You do not need to change it. /who says which copy answered, /stream sends five pieces slowly."""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        stream = self.path == "/stream"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream" if stream else "application/json")
        self.end_headers()
        if not stream:
            self.wfile.write(json.dumps({"copy": os.environ["NAME"], "client": self.headers.get("X-Real-IP")}).encode())
            return
        for i in range(5):
            self.wfile.write(f"data: piece {i + 1}\n\n".encode()); self.wfile.flush()
            time.sleep(0.4)

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("0.0.0.0", 8000), App).serve_forever()
