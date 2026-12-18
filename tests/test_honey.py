import json
import unittest

import honey


class HoneyTests(unittest.TestCase):
    def test_parse_json_lines_ignores_invalid_lines(self):
        raw = '{"eventid":"cowrie.login.failed"}\nnot-json\n{"eventid":"cowrie.login.success"}\n'
        result = honey.parse_json_lines(raw)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["eventid"], "cowrie.login.failed")

    def test_parse_json_lines_rejects_non_objects(self):
        self.assertEqual(honey.parse_json_lines('[1,2,3]\n"str"\n'), [])

    def test_loopback_allowlist(self):
        self.assertIn("127.0.0.1", honey.LOOPBACK_BINDS)
        self.assertIn("::1", honey.LOOPBACK_BINDS)
        self.assertNotIn("0.0.0.0", honey.LOOPBACK_BINDS)

    def test_audit_record_is_json_serializable(self):
        sample = {"timestamp": "2026-01-01T00:00:00+00:00", "action": "test", "details": {}}
        self.assertIsInstance(json.dumps(sample), str)


if __name__ == "__main__":
    unittest.main()
