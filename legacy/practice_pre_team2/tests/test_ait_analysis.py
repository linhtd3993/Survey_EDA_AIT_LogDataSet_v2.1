import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ait_eda.features import compute
from ait_eda.intake import audit_fields, auth_class, timestamp


class AitIntakeTests(unittest.TestCase):
    def test_audit_nested_payload_and_duplicate_key(self):
        fields, duplicates = audit_fields(
            "type=USER_AUTH msg=audit(1.125:7): msg='acct=\"test subject\" res=success'"
        )
        self.assertEqual(fields["acct"], "test subject")
        self.assertEqual(fields["res"], "success")
        self.assertGreater(
            duplicates, 0
        )  # outer/nested msg is a format feature, not lost record

    def test_timestamp_requires_timezone_evidence_for_syslog(self):
        self.assertIsNone(timestamp("Jan 15 01:00:00 synthetic", "auth", 2022, False))
        self.assertEqual(
            timestamp("type=X msg=audit(12.125:3):", "audit", 2022, False), 12.125
        )

    def test_lexical_auth_class_is_not_a_login_count(self):
        self.assertEqual(auth_class("synthetic session opened"), "session_open_token")
        self.assertEqual(auth_class("synthetic daemon message"), "other")


class FeatureContractTests(unittest.TestCase):
    def event(self, time, available=None, **extra):
        return dict(
            scenario_key="fixture",
            host_key="host",
            account_key="subject",
            action_type="auth",
            event_time=time,
            available_at=time if available is None else available,
            **extra,
        )

    def test_future_equal_time_and_late_arrival_are_excluded(self):
        history = [self.event(1), self.event(2, 20), self.event(10), self.event(11)]
        self.assertEqual(compute(history, self.event(10))["prior_event_count_1h"], 1)

    def test_namespace_separation(self):
        other = self.event(1)
        other["host_key"] = "different_host"
        self.assertEqual(
            compute([other], self.event(10))["status"], "insufficient_history"
        )

    def test_no_assumed_available_at(self):
        current = self.event(10)
        del current["available_at"]
        self.assertEqual(compute([self.event(1)], current)["status"], "missing_input")

    def test_independent_fixture_replay(self):
        # Synthetic contract regression, deliberately not called real-data C5.
        history = [self.event(t, t + (3 if t % 5 == 0 else 0)) for t in range(1100)]
        for cutoff in range(1, 1100):
            expected = sum(
                r["event_time"] < cutoff and r["available_at"] < cutoff for r in history
            )
            actual = compute(history, self.event(cutoff))
            if expected:
                self.assertEqual(actual["prior_event_count_1h"], expected)
            else:
                self.assertEqual(actual["status"], "insufficient_history")


if __name__ == "__main__":
    unittest.main()
