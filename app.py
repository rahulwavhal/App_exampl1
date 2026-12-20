"""Synthetic in-memory ledger. Loopback only, one process, integer amounts."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json


def valid(amount):
    return type(amount) is int and amount >= 0


class Ledger(BaseHTTPRequestHandler):
    def respond(self, status):
        data = json.dumps({"balance": self.server.balance}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.respond(200 if self.path in ("/health", "/balance") else 404)

    def do_POST(self):
        if self.path != "/entries":
            return self.respond(404)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1024:
                return self.respond(422)
            body = json.loads(self.rfile.read(size))
        except (ValueError, RecursionError):
            return self.respond(422)
        if not isinstance(body, dict) or not valid(body.get("amount")):
            return self.respond(422)
        self.server.balance += body["amount"]
        self.respond(201)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8765), Ledger)
    server.balance = 0
    server.serve_forever()
