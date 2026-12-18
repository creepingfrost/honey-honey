import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import server


class LocalServerDataTests(unittest.TestCase):
    def test_missing_data_returns_empty_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(server, "INTEL_FILE", Path(tmp) / "missing.json"):
                self.assertEqual(server.read_json(server.INTEL_FILE, {"records": []}), {"records": []})

    def test_oversized_data_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "large.json"
            path.write_text("{}", encoding="utf-8")
            with patch.object(server, "MAX_JSON_BYTES", 1):
                with self.assertRaises(ValueError):
                    server.read_json(path, {})

    def test_non_object_data_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "array.json"
            path.write_text(json.dumps([]), encoding="utf-8")
            with self.assertRaises(ValueError):
                server.read_json(path, {})


if __name__ == "__main__":
    unittest.main()
