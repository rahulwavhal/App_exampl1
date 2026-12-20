"""Independent checks against a running loopback service."""
import http.client
import json
from pathlib import Path
import sys
import time
import unittest


def request(path="/balance", body=None):
    conn = http.client.HTTPConnection("127.0.0.1", 8765, timeout=3)
    try:
        conn.request("GET" if body is None else "POST", path,
                     None if body is None else json.dumps(body))
        response = conn.getresponse()
        return response.status, json.loads(response.read())["balance"]
    finally:
        conn.close()


class Checks(unittest.TestCase):
    def test_unit(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from app import valid
        for value in (-1, True, False, 1.25, None, "1"):
            self.assertFalse(valid(value))
        self.assertTrue(valid(0))
        self.assertTrue(valid(7))

    def test_health(self):
        for i in range(30):
            try:
                self.assertEqual(request("/health")[0], 200)
                return
            except ConnectionRefusedError:
                time.sleep(0.1)
        self.fail("Service unavailable")

    def test_smoke(self):
        self.assertEqual(request()[0], 200)

    def test_integration(self):
        before = request()[1]
        self.assertEqual(request("/entries", {"amount": 7}), (201, before + 7))
        self.assertEqual(request(), (200, before + 7))

    def test_functional(self):
        before = request()[1]
        invalid = ({"amount": -1}, {}, {"amount": False}, {"amount": True},
                   {"amount": 0.5}, {"amount": None}, {"amount": "7"})
        for body in invalid:
            with self.subTest(body=body):
                self.assertEqual(request("/entries", body), (422, before))
                self.assertEqual(request(), (200, before))

    def test_regression(self):
        # Exercise the whole sequence even when this test runs alone in Test.
        initial = request()[1]
        for amount, status, delta in ((7, 201, 7), (-1, 422, 7),
                                      (0, 201, 7), (5, 201, 12)):
            with self.subTest(amount=amount):
                expected = initial + delta
                self.assertEqual(request("/entries", {"amount": amount}), (status, expected))
                self.assertEqual(request(), (200, expected))


if __name__ == "__main__":
    unittest.main()
