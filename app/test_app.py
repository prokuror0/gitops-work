import json
import threading
import unittest
import urllib.error
import urllib.request

import app


class AlertsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = app.make_server(0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        url = f"http://127.0.0.1:{self.port}{path}"
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_live(self):
        code, body = self.get("/health/live")
        self.assertEqual(code, 200)
        self.assertEqual(body["status"], "alive")

    def test_ready(self):
        code, body = self.get("/health/ready")
        self.assertEqual(code, 200)
        self.assertEqual(body["status"], "ready")

    def test_root_describes_service(self):
        code, body = self.get("/")
        self.assertEqual(code, 200)
        self.assertEqual(body["service"], "alerts")
        for key in ("message", "version", "pod", "variant"):
            self.assertIn(key, body)

    def test_alerts_list(self):
        code, body = self.get("/alerts")
        self.assertEqual(code, 200)
        self.assertEqual(body["count"], len(body["alerts"]))
        self.assertGreaterEqual(body["count"], 1)

    def test_unknown_path_404(self):
        code, _ = self.get("/nope")
        self.assertEqual(code, 404)


if __name__ == "__main__":
    unittest.main()
