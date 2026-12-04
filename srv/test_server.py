import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
import server  # noqa: E402


class ServiceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = server.make_server(0)  # port 0 = any free port
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as r:
            return r.status, json.load(r)

    def test_health(self):
        self.assertEqual(self.get("/healthz"), (200, {"status": "ok"}))

    def test_greet_default_and_named(self):
        self.assertEqual(self.get("/greet")[1]["message"], "hello, world")
        self.assertEqual(self.get("/greet?name=Ada")[1]["message"], "hello, Ada")

    def test_unknown_path_is_404(self):
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.get("/nope")
        self.assertEqual(cm.exception.code, 404)

    def test_crash_endpoint_disabled_by_default(self):
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.get("/crash")
        self.assertEqual(cm.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
