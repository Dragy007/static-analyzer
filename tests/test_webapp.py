"""Flask app smoke tests (STEP 7)."""

import unittest
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


class TestWebApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from webapp import app

        cls.app = app
        cls.app.config["TESTING"] = True

    def test_get_index(self):
        client = self.app.test_client()
        r = client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Source", r.data)

    def test_post_analyze(self):
        client = self.app.test_client()
        r = client.post("/", data={"source": "int x;"})
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Analysis report", r.data)


if __name__ == "__main__":
    unittest.main()
