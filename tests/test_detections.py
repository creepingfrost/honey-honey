import unittest

import detections


class DetectionTests(unittest.TestCase):
    def test_failed_logins_are_mapped_to_brute_force(self):
        result = detections.analyze_events([
            {"eventid": "cowrie.login.failed", "src_ip": "192.0.2.10", "session": "s1"}
        ])
        self.assertEqual(result["signals"][0]["technique_id"], "T1110")
        self.assertEqual(result["severity_counts"]["medium"], 1)

    def test_successful_honeypot_login_is_not_claimed_as_host_compromise(self):
        result = detections.analyze_events([{"eventid": "cowrie.login.success"}])
        self.assertIn("emulované", result["signals"][0]["evidence"])
        self.assertIn("nikoli důkaz kompromitace", result["signals"][0]["evidence"])

    def test_command_detection_is_bounded_and_maps_discovery(self):
        result = detections.analyze_events([
            {"eventid": "cowrie.command.input", "input": "uname -a"}
        ])
        self.assertEqual(result["signals"][0]["technique_id"], "T1082")

    def test_event_limit_is_enforced(self):
        events = [{"eventid": "cowrie.login.failed"} for _ in range(5100)]
        result = detections.analyze_events(events)
        self.assertEqual(result["events_analyzed"], 5000)

    def test_unknown_events_do_not_create_signals(self):
        result = detections.analyze_events([{"eventid": "cowrie.unknown"}])
        self.assertEqual(result["signal_count"], 0)


if __name__ == "__main__":
    unittest.main()
