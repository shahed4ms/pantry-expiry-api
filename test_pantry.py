import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from pantry import PantryHandler


class PantryTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), PantryHandler)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def test_inclusive_window_sorted_by_expiry(self):
        with urlopen(self.base + "/expiring?as_of=2027-01-01&days=3", timeout=3) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response), {"items": [
                {"name": "Yogurt", "expires_on": "2027-01-01"},
                {"name": "Tofu", "expires_on": "2027-01-04"},
            ]})

    def test_duplicate_days_parameter_is_rejected(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/expiring?as_of=2027-01-01&days=3&days=7", timeout=3)
        with caught.exception as response:
            self.assertEqual(response.code, 400)
            self.assertIn("error", json.load(response))
