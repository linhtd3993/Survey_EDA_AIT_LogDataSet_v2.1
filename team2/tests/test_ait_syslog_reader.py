"""AIT ZIP reader assertions independent from the submitted EDA notebooks."""

from __future__ import annotations

import zipfile

import duckdb
from absg_data.ingestion.ait_syslog import load_ait_syslog_zip, parse_auth_line

COLUMNS = [
    "scenario",
    "host",
    "source_time",
    "account_identity",
    "target_account_identity",
    "network_identity",
    "device_identity",
    "auth_method",
    "auth_factor",
    "event_class",
    "action_type",
    "stage",
    "outcome",
    "parse_reason",
]


def test_parser_scopes_identifiers_and_does_not_return_raw_text():
    raw = "Jan  2 03:04:05 host-a sshd[1]: Accepted password for alice from 192.0.2.4 port 22"

    parsed = parse_auth_line(raw, 2020, "scenario-a")

    assert parsed["source_time"] == "2020-01-02T03:04:05"
    assert parsed["account_identity"] == "scenario-a\x1fhost-a\x1falice"
    assert parsed["network_identity"] == "scenario-a\x1fhost-a\x1f192.0.2.4"
    assert parsed["event_class"] == "authentication"
    assert parsed["outcome"] == "success"
    assert raw not in parsed.values()
    assert set(parsed) == set(COLUMNS)


def test_zip_reader_counts_every_physical_line_without_persisting_payload(tmp_path):
    archive_path = tmp_path / "scenario-a_no-pcaps.zip"
    payload = "\n".join(
        [
            "Jan  2 03:04:05 host-a sshd[1]: Accepted password for alice from 192.0.2.4 port 22",
            "Jan  2 03:05:05 host-a sshd[1]: an unsupported auth message",
            "not syslog at all",
        ]
    )
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("dataset.yaml", "start: '2020-01-01T00:00:00'\n")
        archive.writestr("gather/host-a/logs/auth.log", payload)

    with duckdb.connect() as connection:
        rejected = load_ait_syslog_zip(
            connection,
            "source",
            archive_path,
            {"encoding": "utf-8"},
            COLUMNS,
            "reader_rejects",
        )
        rows = connection.execute(
            "SELECT rn,event_class,parse_reason FROM source ORDER BY rn"
        ).fetchall()
        schema = [row[0] for row in connection.execute("DESCRIBE source").fetchall()]

    assert rejected == 0
    assert rows == [
        (1, "authentication", "accepted"),
        (2, None, "unmapped_semantics"),
        (3, None, "not_syslog"),
    ]
    assert schema == ["rn", *COLUMNS]
    assert "raw" not in schema and "payload" not in schema
