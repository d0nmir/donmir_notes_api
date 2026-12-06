import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

GREETING = os.environ.get("GREETING", "Hello!")

# Blank 1: how many requests were served -> Counter (only goes up)
REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests served.",
    ["method", "route", "code"],
)

# Blank 2: how long requests took, in buckets -> Histogram
DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds.",
    ["method", "route"],
)

# Blank 3: label by ROUTE, not by URL. Anything not listed is "unmatched",
# so random paths cannot create new time series.
KNOWN_ROUTES = {"/", "/healthz", "/notes", "/metrics"}


class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def _send(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        return status

    def do_GET(self):
        start = time.perf_counter()
        path = self.path.split("?", 1)[0]
        route = path if path in KNOWN_ROUTES else "unmatched"

        if route == "/":
            status = self._send(
                200,
                "text/plain; charset=utf-8",
                f"{GREETING} Welcome to Notes API.".encode("utf-8"),
            )
        elif route == "/healthz":
            status = self._send(200, "text/plain; charset=utf-8", b"OK")
        elif route == "/notes":
            notes = [
                {"id": 1, "title": "First note"},
                {"id": 2, "title": "Second note"},
            ]
            status = self._send(
                200, "application/json", json.dumps(notes).encode("utf-8")
            )
        elif route == "/metrics":
            status = self._send(200, CONTENT_TYPE_LATEST, generate_latest())
        else:
            status = self._send(404, "text/plain; charset=utf-8", b"Not Found")

        elapsed = time.perf_counter() - start
        REQUESTS.labels(method="GET", route=route, code=str(status)).inc()
        DURATION.labels(method="GET", route=route).observe(elapsed)

        # one JSON object per request on stdout (for kubectl logs | jq, Loki)
        print(
            json.dumps(
                {
                    "method": "GET",
                    "route": route,
                    "code": status,
                    "duration_seconds": round(elapsed, 6),
                }
            ),
            flush=True,
        )

    def log_message(self, format, *args):
        # silence the default access log; we print our own JSON line above
        pass


def run():
    port = int(os.environ.get("PORT", 8080))
    server_address = ("", port)
    httpd = ThreadingHTTPServer(server_address, SimpleHTTPRequestHandler)
    print(f"Server running on port {port}...", flush=True)
    httpd.serve_forever()


if __name__ == "__main__":
    run()
