import json
import os
import tempfile
import unittest
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fetch_and_digest as fad


class TestHardening(unittest.TestCase):
    def test_sanitize_http_url(self):
        self.assertEqual(fad.sanitize_http_url("https://example.com/a"), "https://example.com/a")
        self.assertEqual(fad.sanitize_http_url("http://example.com"), "http://example.com")
        self.assertEqual(fad.sanitize_http_url("javascript:alert(1)"), "")
        self.assertEqual(fad.sanitize_http_url("data:text/html,hi"), "")
        self.assertEqual(fad.sanitize_http_url(None), "")

    def test_atomic_write_feed(self):
        with tempfile.TemporaryDirectory() as tmp:
            orig_dir, orig_json, orig_js = fad.DATA_DIR, fad.FEED_JSON, fad.FEED_JS
            try:
                fad.DATA_DIR = tmp
                fad.FEED_JSON = os.path.join(tmp, "feed.json")
                fad.FEED_JS = os.path.join(tmp, "feed.js")
                payload = {
                    "community": [{"title": "ok", "url": "javascript:alert(1)", "discuss_url": "https://news.ycombinator.com"}],
                }
                fad.write_feed(payload)
                saved = json.load(open(fad.FEED_JSON, encoding="utf-8"))
                self.assertEqual(saved["community"][0]["url"], "")
                self.assertEqual(saved["community"][0]["discuss_url"], "https://news.ycombinator.com")
                self.assertTrue(os.path.exists(fad.FEED_JS))
                self.assertFalse(os.path.exists(fad.FEED_JSON + ".tmp"))
            finally:
                fad.DATA_DIR, fad.FEED_JSON, fad.FEED_JS = orig_dir, orig_json, orig_js


if __name__ == "__main__":
    unittest.main()
