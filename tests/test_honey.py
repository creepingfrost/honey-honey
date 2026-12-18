import json
import unittest
from unittest.mock import patch

import honey


class HoneyTests(unittest.TestCase):
    def test_parse_json_lines_ignores_invalid_lines(self):
        raw = '{"eventid":"cowrie.login.failed"}\nnot-json\n{"eventid":"cowrie.login.success"}\n'
        result = honey.parse_json_lines(raw)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["eventid"], "cowrie.login.failed")

    def test_parse_json_lines_rejects_non_objects(self):
        self.assertEqual(honey.parse_json_lines('[1,2,3]\n"str"\n'), [])

    def test_loopback_allowlist_excludes_public_bind(self):
        self.assertEqual(honey.LOOPBACK_BINDS, {"127.0.0.1", "::1", "localhost"})
        self.assertNotIn("0.0.0.0", honey.LOOPBACK_BINDS)

    def test_safe_bind_rejects_public_interface(self):
        with patch.object(honey, "load_env", return_value={"HONEYPOT_BIND": "0.0.0.0"}):
            with self.assertRaises(RuntimeError):
                honey.require_loopback()

    def test_safe_bind_accepts_localhost(self):
        with patch.dict("os.environ", {"HONEYPOT_BIND": "127.0.0.1"}):
            with patch.object(honey, "load_env", return_value={}):
                honey.require_loopback()

    def test_environment_override_cannot_bypass_loopback_guard(self):
        with patch.dict("os.environ", {"HONEYPOT_BIND": "0.0.0.0"}):
            with patch.object(honey, "load_env", return_value={"HONEYPOT_BIND": "127.0.0.1"}):
                with self.assertRaises(RuntimeError):
                    honey.require_loopback()

    def test_audit_record_is_json_serializable(self):
        sample = {"timestamp": "2026-01-01T00:00:00+00:00", "action": "test", "details": {}}
        self.assertIsInstance(json.dumps(sample), str)

    def test_cli_parser_exposes_expected_commands(self):
        parser = honey.build_parser()
        args = parser.parse_args(["analyze", "--ollama"])
        self.assertTrue(args.ollama)
        self.assertEqual(args.command, "analyze")


if __name__ == "__main__":
    unittest.main()
