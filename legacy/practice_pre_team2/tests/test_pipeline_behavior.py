"""Unit tests for AIT auth.log pipeline parser, behavior metrics, and C5 replay."""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta

import pandas as pd

from ait_eda.behavior import _cold_start_rows, _entity_window_rows, measure
from ait_eda.features import compute_snapshot, verify_replay
from ait_eda.pipeline import _parse


class PipelineParserTests(unittest.TestCase):
    def test_ssh_and_dovecot_pam_failure_patterns(self):
        ok, _ = _parse(
            "Jan 15 10:00:01 mail sshd[101]: Accepted password for alice from 10.0.0.5 port 22 ssh2",
            2022,
        )
        self.assertEqual(
            (ok["action_type"], ok["outcome"], ok["user"], ok["ip"]),
            ("login", "success", "alice", "10.0.0.5"),
        )

        pam, _ = _parse(
            "Jan 15 10:01:02 mail auth: pam_unix(dovecot:auth): authentication failure; logname= uid=0 euid=0 tty=dovecot ruser=bob rhost=10.0.0.9  user=bob",
            2022,
        )
        self.assertEqual(
            (pam["action_type"], pam["outcome"], pam["user"], pam["ip"]),
            ("login", "failure", "bob", "10.0.0.9"),
        )

    def test_service_error_with_failed_word_is_rejected(self):
        parsed, reason = _parse(
            "Jan 15 10:02:00 mail systemd[1]: Failed to start Daily apt download activities.",
            2022,
        )
        self.assertIsNone(parsed)
        self.assertEqual(reason, "unmapped_semantics")

    def test_sudo_impersonation_uses_contract_action_class(self):
        parsed, _ = _parse(
            "Jan 15 10:03:00 host sudo: alice : TTY=pts/0 ; PWD=/tmp ; USER=root ; COMMAND=/bin/id",
            2022,
        )
        self.assertEqual(
            (
                parsed["event_class"],
                parsed["action_type"],
                parsed["actor"],
                parsed["target"],
            ),
            ("session_activity", "user_impersonate", "alice", "root"),
        )


class BehaviorAndReplayTests(unittest.TestCase):
    def test_entity_windows_use_strict_prior_time_and_expire_old_values(self):
        base = datetime(2022, 1, 15)
        frame = pd.DataFrame(
            [
                {
                    "account_key": "acct",
                    "source_event_time": base,
                    "raw_ref": "1",
                    "network_key": "x",
                    "target_device_key": "d",
                },
                {
                    "account_key": "acct",
                    "source_event_time": base,
                    "raw_ref": "2",
                    "network_key": "y",
                    "target_device_key": "d",
                },
                {
                    "account_key": "acct",
                    "source_event_time": base + timedelta(days=2),
                    "raw_ref": "3",
                    "network_key": "x",
                    "target_device_key": "d",
                },
            ]
        )
        rows = {
            (row["attribute"], row["window"]): row for row in _entity_window_rows(frame)
        }
        self.assertEqual(rows[("network_key", "1d")]["new_values"], 3)
        self.assertEqual(rows[("network_key", "7d")]["new_values"], 2)

    def test_cold_start_uses_strict_prior_history_at_each_threshold(self):
        base = datetime(2022, 1, 15)
        frame = pd.DataFrame(
            [
                {
                    "account_key": "acct",
                    "source_event_time": base + timedelta(minutes=i),
                    "raw_ref": f"auth_syslog:{i + 1}",
                    "network_key": network,
                }
                for i, network in enumerate(["x", "y", "x", "y"])
            ]
        )
        rows = {row["history_events"]: row for row in _cold_start_rows(frame)}
        self.assertEqual(rows[1]["evaluated"], 1)
        self.assertEqual(rows[1]["new_rate"], 1.0)
        self.assertEqual(rows[2]["evaluated"], 1)
        self.assertEqual(rows[2]["new_rate"], 0.0)

    def test_measure_and_verify_replay_on_1000_units(self):
        base = datetime(2022, 1, 15, 0, 0, 0)
        rows = []
        for i in range(1050):
            acct = f"acct_{i % 5}"
            rows.append(
                {
                    "event_id": f"e{i:05d}",
                    "raw_ref": f"auth_syslog:{i}",
                    "account_key": acct,
                    "target_account_key": None,
                    "target_device_key": f"dev_{i % 2}",
                    "network_key": f"net_{i % 7}",
                    "event_class": "authentication",
                    "action_type": "login" if i % 3 else "session_create",
                    "stage": "attempted",
                    "outcome": "failure" if i % 10 == 0 else "success",
                    "auth_method": "other",
                    "source_event_time": base + timedelta(minutes=i),
                }
            )
        df = pd.DataFrame(rows)
        tables = measure(df)
        self.assertIn("B1.1", tables)
        self.assertIn("B8", tables)
        computed = compute_snapshot(df)
        replay = verify_replay(df, computed, sample_size=1000, seed=42)
        self.assertEqual(replay["mismatches"], 0)
        self.assertEqual(replay["comparisons"], 4000)


if __name__ == "__main__":
    unittest.main()
