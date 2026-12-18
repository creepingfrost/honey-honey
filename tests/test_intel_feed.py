import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import intel_feed


class IntelFeedTests(unittest.TestCase):
    def test_feed_rejects_non_cve_identifiers(self):
        self.assertIsNone(intel_feed.CVE_RE.fullmatch("CVE-2024-1234;rm"))
        self.assertIsNotNone(intel_feed.CVE_RE.fullmatch("CVE-2024-1234"))

    def test_epss_batches_and_validates_scores(self):
        responses = [
            {"data": [
                {"cve": "CVE-2024-1234", "epss": "0.12", "percentile": "0.8", "date": "2026-12-18"},
                {"cve": "CVE-2024-9999", "epss": "9", "percentile": "0.2"},
                {"cve": "CVE-2024-1234;evil", "epss": "0.1", "percentile": "0.1"},
            ]}
        ]
        with patch.object(intel_feed, "fetch_json", side_effect=responses):
            result = intel_feed.fetch_epss(["CVE-2024-1234"])
        self.assertEqual(result["CVE-2024-1234"]["score"], 0.12)
        self.assertEqual(len(result), 1)

    def test_atomic_write_and_load_existing(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "nested" / "intel.json"
            with patch.object(intel_feed, "STORE", store):
                intel_feed.atomic_write({"schema_version": 1, "records": [{"id": "CVE-2024-1234"}]})
                loaded = intel_feed.load_existing()
            self.assertEqual(loaded["records"][0]["id"], "CVE-2024-1234")
            self.assertFalse(any(p.suffix == ".tmp" for p in store.parent.iterdir()))

    def test_search_is_case_insensitive_and_all_terms_must_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "intel.json"
            store.write_text(json.dumps({"records": [
                {"id": "CVE-2024-1234", "title": "Remote Code Execution", "vendor": "Example"}
            ]}), encoding="utf-8")
            with patch.object(intel_feed, "STORE", store):
                self.assertEqual(len(intel_feed.search("remote example")), 1)
                self.assertEqual(intel_feed.search("remote missing"), [])

    def test_invalid_store_is_not_silently_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "intel.json"
            store.write_text("{broken", encoding="utf-8")
            with patch.object(intel_feed, "STORE", store):
                with self.assertRaises(intel_feed.FeedError):
                    intel_feed.load_existing()
            self.assertEqual(store.read_text(encoding="utf-8"), "{broken")


if __name__ == "__main__":
    unittest.main()
