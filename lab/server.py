"""A fake job-board server that runs on your own computer.

It stands in for the real websites a job radar reads:

- each board answers after a short delay, so your script has to wait;
- the server only serves a few requests at once. Send more and it answers
  "429 Too Many Requests" with a "Retry-After" header, like a real site.

Nothing here touches the internet.

The step scripts start this server for you in the background. You can
also run it on its own in a second terminal:

    python -m lab.server
"""
import json
import os
import socket
import socketserver
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from lab.data import make_boards

HOST = "127.0.0.1"
# If another program already uses this port, pick a free one, e.g.
#     LAB_PORT=9123 python step1_slow.py
PORT = int(os.environ.get("LAB_PORT", "8471"))
LAB_HEADER = "X-Lab"
LAB_NAME = "why-is-my-script-so-slow"

# How many requests the server serves at the same time. More than this,
# and the extra ones get a 429. Real sites have limits like this too.
MAX_AT_ONCE = 10
RETRY_AFTER_SECONDS = 1

_BOARDS = make_boards()
_INDEX = json.dumps([{"id": b["id"], "name": b["name"]} for b in _BOARDS]).encode()
_PAGES = {
    b["id"]: (json.dumps({"id": b["id"], "name": b["name"], "postings": b["postings"]}).encode(), b["delay"])
    for b in _BOARDS
}
_slots = threading.BoundedSemaphore(MAX_AT_ONCE)


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if not _slots.acquire(blocking=False):
            self._send(429, b'{"error": "too many requests"}', {"Retry-After": str(RETRY_AFTER_SECONDS)})
            return
        try:
            body, delay = self._route()
            time.sleep(delay)  # the website "thinking": your script just waits
        finally:
            _slots.release()
        if body is None:
            self._send(404, b'{"error": "not found"}')
        else:
            self._send(200, body)

    def _route(self):
        path = self.path.rstrip("/")
        if path == "/boards":
            return _INDEX, 0.1
        if path.startswith("/boards/"):
            page = _PAGES.get(path[len("/boards/"):])
            if page:
                return page
        return None, 0

    def _send(self, status, body, headers=None):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header(LAB_HEADER, LAB_NAME)
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # keep the terminal quiet


class _Server(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 128

    def server_bind(self):
        # HTTPServer normally looks up this computer's network name here,
        # which can hang for half a minute on some laptops. We don't need it.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


def _port_in_use():
    try:
        with socket.create_connection((HOST, PORT), timeout=0.5):
            return True
    except OSError:
        return False


def _is_lab_server():
    import urllib.request
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"http://{HOST}:{PORT}/boards", timeout=2) as response:
            return response.headers.get(LAB_HEADER) == LAB_NAME
    except Exception:
        return False


def ensure_running():
    """Start the server in the background, unless it's already running."""
    if _port_in_use():
        if _is_lab_server():
            return None
        sys.exit(
            f"Another program is already using port {PORT}.\n"
            f"Pick a free port for the lab, for example:\n"
            f"    LAB_PORT=9123 python {os.path.basename(sys.argv[0])}"
        )
    server = _Server((HOST, PORT), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main():
    server = _Server((HOST, PORT), _Handler)
    print(f"Fake job boards running at http://{HOST}:{PORT}/boards (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
