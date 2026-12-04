"""Tiny HTTP service: /healthz and /greet. Standard library only."""
import json
import os
import signal
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ENABLE_CRASH = os.environ.get("ENABLE_CRASH") == "1"


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/healthz":
            self._json(200, {"status": "ok"})
        elif url.path == "/greet":
            name = parse_qs(url.query).get("name", ["world"])[0][:50]
            self._json(200, {"message": f"hello, {name}"})
        elif url.path == "/crash" and ENABLE_CRASH:
            # Demo only: die hard so we can watch the container come back.
            self._json(200, {"status": "crashing"})
            os._exit(1)
        else:
            self._json(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))


def make_server(port):
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


def main():
    port = int(os.environ.get("PORT", "8080"))
    server = make_server(port)

    def stop(signum, _frame):
        # shutdown() must run off the serving thread or it deadlocks.
        # In-flight requests finish before the process exits.
        threading.Thread(target=server.shutdown).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print(f"listening on :{port}", flush=True)
    server.serve_forever()
    server.server_close()
    print("shut down cleanly", flush=True)


if __name__ == "__main__":
    main()
