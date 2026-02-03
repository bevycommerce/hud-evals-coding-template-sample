"""Tests for the HTTP server JSON responses."""

import json
import threading
import time
import unittest
from http.client import HTTPConnection

from server import APIHandler
from http.server import HTTPServer


class ServerTestCase(unittest.TestCase):
    """Base test case that starts/stops the server."""

    @classmethod
    def setUpClass(cls):
        """Start the server in a background thread."""
        cls.server = HTTPServer(("localhost", 8765), APIHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever)
        cls.server_thread.daemon = True
        cls.server_thread.start()
        time.sleep(0.1)  # Give server time to start

    @classmethod
    def tearDownClass(cls):
        """Shut down the server."""
        cls.server.shutdown()
        cls.server_thread.join(timeout=1)

    def make_request(self, path, method="GET", body=None):
        """Make an HTTP request and return (status_code, parsed_json)."""
        conn = HTTPConnection("localhost", 8765)
        headers = {"Content-Type": "application/json"} if body else {}
        conn.request(method, path, body=body, headers=headers)
        response = conn.getresponse()
        data = response.read().decode("utf-8")
        conn.close()
        return response.status, json.loads(data)


class TestJSONResponse(ServerTestCase):
    """Test that the server returns valid JSON responses."""

    def test_key_is_id_not_i(self):
        """Test that the key is id not i."""
        status, data = self.make_request("/api/user?id=1")
        self.assertEqual(status, 200)
        self.assertEqual(data["user"]["id"], 1)
        self.assertEqual(data["user"]["name"], "Alice")
        self.assertEqual(data["user"]["email"], "alice@example.com")


if __name__ == "__main__":
    unittest.main()
