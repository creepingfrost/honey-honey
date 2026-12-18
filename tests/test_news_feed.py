import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import news_feed


class NewsFeedTests(unittest.TestCase):
    def test_only_allowlisted_https_source_links_are_accepted(self):
        self.assertEqual(news_feed.safe_source_link("https://www.cisa.gov/advisories/test"), "https://www.cisa.gov/advisories/test")
        self.assertIsNone(news_feed.safe_source_link("http://www.cisa.gov/test"))
        self.assertIsNone(news_feed.safe_source_link("https://evil.example/test"))
        self.assertIsNone(news_feed.safe_source_link("https://www.cisa.gov.evil.example/test"))

    def test_html_is_converted_to_plain_text(self):
        self.assertEqual(news_feed.plain_text("<p>Zero-day <b>advisory</b></p>"), "Zero-day advisory")

    def test_cve_ids_are_extracted(self):
        feed = b"""<?xml version="1.0"?><rss><channel><item>
        <title>Advisory CVE-2026-12345</title>
        <link>https://www.cisa.gov/advisories/example</link>
        <description>Details CVE-2026-12345</description>
        <pubDate>Fri, 18 Dec 2026 10:00:00 GMT</pubDate>
        </item></channel></rss>"""
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, size): return feed
        with patch.object(news_feed.urllib.request, "urlopen", return_value=Response()):
            items = news_feed.fetch_feed("CISA Advisories", news_feed.SOURCES["CISA Advisories"])
        self.assertEqual(items[0]["cves"], ["CVE-2026-12345"])
        self.assertIsNone(items[0]["coordinates"])
        self.assertEqual(items[0]["verification"], "source_published")

    def test_invalid_store_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "news.json"
            store.write_text("{bad", encoding="utf-8")
            with patch.object(news_feed, "STORE", store):
                with self.assertRaises(news_feed.NewsError):
                    news_feed.load_existing()
            self.assertEqual(store.read_text(encoding="utf-8"), "{bad")


if __name__ == "__main__":
    unittest.main()
