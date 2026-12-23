"""Read-only HTTP API for finding pantry items nearing expiry."""

import argparse
import json
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

ITEMS = [
    ("Oats", date(2027, 1, 12)),
    ("Tofu", date(2027, 1, 4)),
    ("Yogurt", date(2027, 1, 1)),
    ("Rice", date(2026, 12, 31)),
]


class PantryHandler(BaseHTTPRequestHandler):
    def respond(self, status, body):
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/expiring":
            self.respond(404, {"error": "route not found"})
            return
        try:
            params = parse_qs(url.query, keep_blank_values=True, strict_parsing=True)
            if params.keys() != {"as_of", "days"}:
                raise ValueError
            as_of_text, = params["as_of"]
            days_text, = params["days"]
            as_of = date.fromisoformat(as_of_text)
            days = int(days_text)
            if as_of.isoformat() != as_of_text or not 0 <= days <= 90:
                raise ValueError
            until = as_of + timedelta(days=days)
        except (ValueError, OverflowError):
            self.respond(400, {"error": "supply one as_of date (YYYY-MM-DD) and one days value (0-90)"})
            return

        items = [
            {"name": name, "expires_on": expiry.isoformat()}
            for name, expiry in sorted(ITEMS, key=lambda item: (item[1], item[0]))
            if as_of <= expiry <= until
        ]
        self.respond(200, {"items": items})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), PantryHandler) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
