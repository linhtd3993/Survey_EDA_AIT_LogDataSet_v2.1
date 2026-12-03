"""Bounded reader for AIT-LDS auth.log members stored in scenario ZIP archives."""

from __future__ import annotations

import re
import zipfile
from datetime import datetime
from pathlib import Path

import duckdb
import yaml

from absg_data.infrastructure.database import ident

SYSLOG = re.compile(
    r"^(?P<stamp>[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+"
    r"(?P<host>\S+)\s+(?P<body>.*)$"
)
PATTERNS = (
    (
        re.compile(
            r"\bAccepted (?P<method>password|publickey|keyboard-interactive) "
            r"for (?P<user>\S+) from (?P<ip>\S+)\b"
        ),
        ("authentication", "login", "attempted", "success"),
    ),
    (
        re.compile(
            r"\bFailed (?P<method>password|publickey|keyboard-interactive) "
            r"for (?:invalid user )?(?P<user>\S+) from (?P<ip>\S+)\b"
        ),
        ("authentication", "login", "attempted", "failure"),
    ),
    (
        re.compile(
            r"pam_unix\(dovecot:auth\): authentication failure;.*?"
            r"\brhost=(?P<ip>\S+)\s+user=(?P<user>\S+)"
        ),
        ("authentication", "login", "attempted", "failure"),
    ),
    (
        re.compile(r"pam_unix\([^)]*:session\): session opened for user (?P<user>\S+)"),
        ("session_activity", "session_create", "completed", "success"),
    ),
    (
        re.compile(r"pam_unix\([^)]*:session\): session closed for user (?P<user>\S+)"),
        ("session_activity", "logout", "observed", "unknown"),
    ),
    (
        re.compile(r"sudo:\s*(?P<actor>\S+)\s*:.*?\bUSER=(?P<target>\S+)\s*;"),
        ("session_activity", "user_impersonate", "attempted", "unknown"),
    ),
)


def parse_auth_line(line: str, year: int, scenario: str) -> dict[str, str | None]:
    """Return only declared fields; raw syslog text never enters DuckDB or a reject table."""
    base: dict[str, str | None] = {
        "scenario": scenario,
        "host": None,
        "source_time": None,
        "account_identity": None,
        "target_account_identity": None,
        "network_identity": None,
        "device_identity": None,
        "auth_method": None,
        "auth_factor": None,
        "event_class": None,
        "action_type": None,
        "stage": None,
        "outcome": None,
        "parse_reason": "unmapped_semantics",
    }
    match = SYSLOG.match(line)
    if not match:
        base["parse_reason"] = "not_syslog"
        return base
    host = match["host"]
    base.update(host=host, device_identity=f"{scenario}\x1f{host}")
    try:
        timestamp = datetime.strptime(f"{year} {match['stamp']}", "%Y %b %d %H:%M:%S")
    except ValueError:
        base["parse_reason"] = "invalid_source_time"
        return base
    base["source_time"] = timestamp.isoformat(timespec="seconds")
    for pattern, values in PATTERNS:
        found = pattern.search(match["body"])
        if not found:
            continue
        fields = found.groupdict()
        actor = fields.get("user") or fields.get("actor")
        target = fields.get("target")
        address = fields.get("ip")
        method = fields.get("method")
        base.update(
            account_identity=f"{scenario}\x1f{host}\x1f{actor}" if actor else None,
            target_account_identity=(f"{scenario}\x1f{host}\x1f{target}" if target else None),
            network_identity=f"{scenario}\x1f{host}\x1f{address}" if address else None,
            auth_method="password" if method == "password" else ("other" if method else None),
            auth_factor="password" if method == "password" else ("other" if method else None),
            event_class=values[0],
            action_type=values[1],
            stage=values[2],
            outcome=values[3],
            parse_reason="accepted",
        )
        return base
    return base


def load_ait_syslog_zip(
    connection: duckdb.DuckDBPyConnection,
    name: str,
    path: Path,
    reader: dict,
    columns: list[str],
    rejects_table: str,
    *,
    temporary: bool = False,
    limit: int | None = None,
) -> int:
    """Materialize all auth.log physical lines; mapping sends unsupported lines to DLQ."""
    if reader["encoding"].lower().replace("_", "-") != "utf-8":
        raise ValueError("unsupported_ait_encoding")
    expected = [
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
    if columns != expected:
        raise ValueError("ait_columns_mismatch")
    kind = "TEMP " if temporary else ""
    data = ident(name + "_data")
    connection.execute(
        f"CREATE OR REPLACE {kind}TABLE {data} (rn BIGINT,"
        + ",".join(ident(column) + " VARCHAR" for column in columns)
        + ")"
    )
    connection.execute(
        f"CREATE OR REPLACE {kind}TABLE {ident(rejects_table)} (line BIGINT,error_code VARCHAR)"
    )
    scenario = path.name.removesuffix("_no-pcaps.zip")
    rows: list[list[object]] = []
    ordinal = 0
    with zipfile.ZipFile(path) as archive:
        metadata = yaml.safe_load(archive.read("dataset.yaml"))
        year = datetime.fromisoformat(str(metadata["start"])).year
        members = sorted(
            name for name in archive.namelist() if re.search(r"/auth\.log(?:\.\d+)?$", name)
        )
        for member in members:
            with archive.open(member) as stream:
                for payload in stream:
                    ordinal += 1
                    if limit is not None and ordinal > limit:
                        break
                    try:
                        line = payload.decode("utf-8", "strict").rstrip("\r\n")
                        parsed = parse_auth_line(line, year, scenario)
                    except UnicodeDecodeError:
                        parsed = {column: None for column in columns}
                        parsed.update(scenario=scenario, parse_reason="invalid_utf8")
                    rows.append([ordinal, *(parsed[column] for column in columns)])
                    if len(rows) >= 1000:
                        placeholders = ",".join("?" for _ in range(len(columns) + 1))
                        connection.executemany(f"INSERT INTO {data} VALUES ({placeholders})", rows)
                        rows.clear()
                if limit is not None and ordinal >= limit:
                    break
    if rows:
        placeholders = ",".join("?" for _ in range(len(columns) + 1))
        connection.executemany(f"INSERT INTO {data} VALUES ({placeholders})", rows)
    connection.execute(f"CREATE OR REPLACE {kind}VIEW {ident(name)} AS SELECT * FROM {data}")
    return 0
