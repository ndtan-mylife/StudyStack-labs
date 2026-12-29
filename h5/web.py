"""The app inside Kubernetes. You do not need to change it. v1 needs 3 seconds to warm up; v2 has a bug and never becomes ready."""
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION, START = sys.argv[1], time.time()


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        ready = VERSION == "v1" and time.time() - START > 3
        self.send_response(200 if ready else 503); self.end_headers()
        self.wfile.write(VERSION.encode())

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("", 8000), App).serve_forever()
