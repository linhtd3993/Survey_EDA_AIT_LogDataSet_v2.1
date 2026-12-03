"""AIT auth.log source adapter and deterministic research snapshot publisher.

Raw identifiers are pseudonymized in memory. Only unambiguous auth/session/sudo
records enter the account-event snapshot; all other lines remain measured rejects.
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd
import yaml

SOURCE = "ait_lds"
RELEASE = "2.1"
MAPPING_VERSION = "0.3.0"
SCHEMA_VERSION = "0.6.1"
SPLIT_SALT = "ait-lds-v2.1-scenario-split-v1"

SYSLOG = re.compile(
    r"^(?P<stamp>[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+(?P<host>\S+)\s+(?P<body>.*)$"
)
ACCEPTED = re.compile(
    r"\bAccepted (?P<method>password|publickey|keyboard-interactive) for (?P<user>\S+) from (?P<ip>\S+)\b"
)
FAILED = re.compile(
    r"\bFailed (?P<method>password|publickey|keyboard-interactive) for (?:invalid user )?(?P<user>\S+) from (?P<ip>\S+)\b"
)
PAM_FAIL = re.compile(
    r"pam_unix\(dovecot:auth\): authentication failure;.*?\brhost=(?P<ip>\S+)\s+user=(?P<user>\S+)"
)
OPENED = re.compile(r"pam_unix\([^)]*:session\): session opened for user (?P<user>\S+)")
CLOSED = re.compile(r"pam_unix\([^)]*:session\): session closed for user (?P<user>\S+)")
SUDO = re.compile(r"sudo:\s*(?P<actor>\S+)\s*:.*?\bUSER=(?P<target>\S+)\s*;")

EVENT_COLUMNS = [
    "source",
    "source_release",
    "event_id",
    "schema_version",
    "raw_ref",
    "mapping_version",
    "data_origin",
    "event_class",
    "action_type",
    "stage",
    "outcome",
    "source_event_time",
    "event_time",
    "event_time_status",
    "observed_at",
    "observed_at_status",
    "available_at",
    "availability_status",
    "account_key",
    "account_key_missing_reason",
    "target_account_key",
    "target_device_key",
    "network_key",
    "auth_method",
    "auth_factor",
]


def _digest(key: bytes, namespace: str, kind: str, token: str) -> str:
    message = json.dumps(
        [namespace, kind, token], ensure_ascii=False, separators=(",", ":")
    )
    return hmac.new(key, message.encode("utf-8"), hashlib.sha256).hexdigest()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _private_key(root: Path) -> bytes:
    path = root / "outputs/private/ait_hmac.key"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(secrets.token_hex(32), encoding="ascii")
    key = bytes.fromhex(path.read_text(encoding="ascii").strip())
    if len(key) < 32:
        raise ValueError("AIT HMAC key must contain at least 32 bytes")
    return key


def _scenario_year(zf: zipfile.ZipFile) -> int:
    meta = yaml.safe_load(zf.read("dataset.yaml"))
    return datetime.fromisoformat(str(meta["start"])).year


def _parse(line: str, year: int) -> tuple[dict | None, str]:
    match = SYSLOG.match(line)
    if not match:
        return None, "not_syslog"
    try:
        analysis_time = datetime.strptime(
            f"{year} {match['stamp']}", "%Y %b %d %H:%M:%S"
        )
    except ValueError:
        return None, "invalid_source_time"
    body = match["body"]
    for pattern, values in (
        (ACCEPTED, ("authentication", "login", "attempted", "success")),
        (FAILED, ("authentication", "login", "attempted", "failure")),
        (PAM_FAIL, ("authentication", "login", "attempted", "failure")),
        (OPENED, ("session_activity", "session_create", "completed", "success")),
        (CLOSED, ("session_activity", "logout", "observed", "unknown")),
        (SUDO, ("session_activity", "user_impersonate", "attempted", "unknown")),
    ):
        found = pattern.search(body)
        if found:
            fields = found.groupdict()
            fields.update(
                zip(("event_class", "action_type", "stage", "outcome"), values)
            )
            fields["host"] = match["host"]
            fields["analysis_time"] = analysis_time.isoformat(timespec="seconds")
            return fields, pattern.pattern.split("\\b")[1][
                :24
            ] if "\\b" in pattern.pattern else values[1]
    return None, "unmapped_semantics"


def _holdout_scenarios(scenarios: list[str]) -> set[str]:
    ranked = sorted(
        scenarios,
        key=lambda s: hashlib.sha256(f"{SPLIT_SALT}:{s}".encode()).hexdigest(),
    )
    return set(ranked[:2])


def _contract_check(rows: list[dict], team2_root: Path) -> dict:
    contract = yaml.safe_load(
        (team2_root / "contracts/account_events.odcs.yaml").read_text(encoding="utf-8")
    )
    props = {p["name"]: p for p in contract["schema"][0]["properties"]}
    required = {name for name, p in props.items() if p.get("required")}
    failures = Counter()
    ids = set()
    action_classes = {
        "login": "authentication",
        "logout": "session_activity",
        "session_create": "session_activity",
        "user_impersonate": "session_activity",
    }
    for row in rows:
        for name in set(row) - set(props):
            failures[f"additional_property.{name}"] += 1
        for name in required:
            if row.get(name) in (None, ""):
                failures[f"required.{name}"] += 1
        for name, prop in props.items():
            value = row.get(name)
            allowed = {x["value"] for x in prop.get("enum", [])}
            if value not in (None, "") and allowed and value not in allowed:
                failures[f"enum.{name}"] += 1
            pattern = prop.get("logicalTypeOptions", {}).get("pattern")
            if (
                value not in (None, "")
                and pattern
                and not re.fullmatch(pattern, str(value))
            ):
                failures[f"pattern.{name}"] += 1
            minimum = prop.get("logicalTypeOptions", {}).get("minimum")
            if value not in (None, "") and minimum is not None and value < minimum:
                failures[f"minimum.{name}"] += 1
        identity = (row["source"], row["event_id"])
        if identity in ids:
            failures["quality.q_unique_source_event"] += 1
        ids.add(identity)
        if bool(row.get("account_key")) == bool(row.get("account_key_missing_reason")):
            failures["quality.q_missing_account_reason"] += 1
        for value_name, status_name, method_name in (
            ("event_time", "event_time_status", "event_time_method"),
            ("observed_at", "observed_at_status", "observed_at_method"),
            ("available_at", "availability_status", "availability_method"),
        ):
            value = row.get(value_name)
            status = row.get(status_name)
            if (value is None) != (status == "unknown"):
                failures[f"quality.q_{status_name}"] += 1
            if status == "reconstructed" and not row.get(method_name):
                failures[f"quality.q_{status_name}"] += 1
        if row["stage"] == "requested" and row["outcome"] not in ("pending", "unknown"):
            failures["quality.q_requested_outcome"] += 1
        expected_class = action_classes.get(row["action_type"])
        if expected_class and row["event_class"] != expected_class:
            failures["quality.q_action_class"] += 1
    if failures:
        raise ValueError(f"contract check failed: {dict(failures)}")
    return {
        "contract": contract["version"],
        "rows_checked": len(rows),
        "checks": [
            "required",
            "enum",
            "pattern",
            "minimum",
            "additional_properties",
            "q_unique_source_event",
            "q_missing_account_reason",
            "q_event_time_status",
            "q_observed_at_status",
            "q_available_at_status",
            "q_requested_outcome",
            "q_action_class",
        ],
        "failures": {},
    }


def _file_reference(path: Path, rows: int, base: Path) -> dict:
    return {
        "path": path.relative_to(base).as_posix(),
        "bytes": path.stat().st_size,
        "rows": rows,
        "sha256": _sha256(path),
    }


def build(root: Path, team2_root: Path, run_id: str = "ait-auth-v3") -> Path:
    archives = sorted((root / "data/archives").glob("*_no-pcaps.zip"))
    if len(archives) != 8:
        raise FileNotFoundError("Expected all eight *_no-pcaps.zip archives")
    scenarios = [p.name.removesuffix("_no-pcaps.zip") for p in archives]
    holdout = _holdout_scenarios(scenarios)
    key = _private_key(root)
    rows: list[dict] = []
    audit = Counter()
    artifacts = []
    source_ordinal = 0
    for archive in archives:
        scenario = archive.name.removesuffix("_no-pcaps.zip")
        archive_sha = _sha256(archive)
        artifacts.append(
            {
                "scenario": scenario,
                "filename": archive.name,
                "sha256": archive_sha,
                "partition": "holdout" if scenario in holdout else "development",
            }
        )
        with zipfile.ZipFile(archive) as zf:
            year = _scenario_year(zf)
            members = sorted(
                n for n in zf.namelist() if re.search(r"/auth\.log(?:\.\d+)?$", n)
            )
            for member in members:
                host_path = (
                    member.split("/")[1] if len(member.split("/")) > 2 else "unknown"
                )
                with zf.open(member) as stream:
                    for line_number, raw in enumerate(stream, 1):
                        source_ordinal += 1
                        audit["physical_lines"] += 1
                        try:
                            line = raw.decode("utf-8", "strict").rstrip("\r\n")
                        except UnicodeDecodeError:
                            audit["utf8_rejects"] += 1
                            continue
                        parsed, reason = _parse(line, year)
                        if parsed is None:
                            audit[f"reject.{reason}"] += 1
                            continue
                        audit[
                            f"accepted.{parsed['action_type']}.{parsed['outcome']}"
                        ] += 1
                        host = parsed.pop("host") or host_path
                        namespace = f"ait_lds.{RELEASE}.{scenario}.{host}"
                        actor = parsed.pop("user", None) or parsed.pop("actor", None)
                        target = parsed.pop("target", None)
                        ip = parsed.pop("ip", None)
                        method = parsed.pop("method", None)
                        identity = f"{archive_sha}:{member}:{line_number}"
                        row = {
                            "source": SOURCE,
                            "source_release": RELEASE,
                            "event_id": hashlib.sha256(identity.encode()).hexdigest()[
                                :32
                            ],
                            "schema_version": SCHEMA_VERSION,
                            "raw_ref": f"auth_syslog:{source_ordinal}",
                            "mapping_version": MAPPING_VERSION,
                            "data_origin": "public_synthetic",
                            "source_event_time": parsed.pop("analysis_time"),
                            "event_time": None,
                            "event_time_status": "unknown",
                            "observed_at": None,
                            "observed_at_status": "unknown",
                            "available_at": None,
                            "availability_status": "unknown",
                            "account_key": _digest(key, namespace, "account", actor),
                            "account_key_missing_reason": None,
                            "target_account_key": _digest(
                                key, namespace, "account", target
                            )
                            if target
                            else None,
                            "target_device_key": _digest(
                                key, f"ait_lds.{RELEASE}.{scenario}", "device", host
                            ),
                            "network_key": _digest(key, namespace, "network", ip)
                            if ip
                            else None,
                            "auth_method": "other" if method else None,
                            "auth_factor": (
                                {
                                    "password": "password",
                                    "publickey": "other",
                                    "keyboard-interactive": "other",
                                }.get(method)
                                if method
                                else None
                            ),
                            **parsed,
                        }
                        row["_scenario"] = scenario
                        rows.append(row)
    check = _contract_check(
        [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows],
        team2_root,
    )
    output_root = root / "outputs/pipeline/ait_lds"
    out = output_root / run_id
    if out.exists():
        raise FileExistsError(f"Snapshot run already exists: {run_id}")
    staging = output_root / f".{run_id}.staging-{uuid4().hex}"
    staging.mkdir(parents=True, exist_ok=False)
    try:
        counts = {}
        output_artifacts = {}
        for partition in ("development", "holdout"):
            target = staging / partition / "events.csv"
            target.parent.mkdir(parents=True, exist_ok=True)
            selected = [
                {key: row.get(key) for key in EVENT_COLUMNS}
                for row in rows
                if (row["_scenario"] in holdout) == (partition == "holdout")
            ]
            pd.DataFrame(selected, columns=EVENT_COLUMNS).to_csv(
                target, index=False, quoting=csv.QUOTE_MINIMAL
            )
            counts[partition] = len(selected)
            output_artifacts[partition] = _file_reference(
                target, len(selected), staging
            )
        manifest = {
            "snapshot_id": run_id,
            "run_id": run_id,
            "source": SOURCE,
            "release": RELEASE,
            "mapping_version": MAPPING_VERSION,
            "contract_version": SCHEMA_VERSION,
            "split_rule": SPLIT_SALT,
            "split_unit": "scenario",
            "holdout_scenarios": sorted(holdout),
            "development_scenarios": sorted(set(scenarios) - holdout),
            "counts": counts,
            "source_time": "year from dataset.yaml + syslog local clock; no timezone/UTC claim",
            "availability": "unknown; B/C use documented source-time replay only",
            "exposure": "All scenarios were inspected in the earlier lab; holdout is deterministic lineage, not untouched evaluation.",
            "input_artifacts": artifacts,
            "output_artifacts": output_artifacts,
            "contract_check": check,
            "adapter_audit": dict(sorted(audit.items())),
        }
        manifest_path = staging / "manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        os.replace(staging, out)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise

    pointer = output_root / "current.json"
    pointer.parent.mkdir(parents=True, exist_ok=True)
    pointer_tmp = output_root / f".current-{uuid4().hex}.json"
    pointer_tmp.write_text(
        json.dumps(
            {
                "snapshot_id": run_id,
                "manifest": (out / "manifest.json").relative_to(root).as_posix(),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    os.replace(pointer_tmp, pointer)
    return out / "manifest.json"


def resolve_snapshot(root: Path) -> tuple[pd.DataFrame, dict, Path]:
    pointer = json.loads(
        (root / "outputs/pipeline/ait_lds/current.json").read_text(encoding="utf-8")
    )
    output_root = (root / "outputs/pipeline/ait_lds").resolve()
    manifest_path = (root / pointer["manifest"]).resolve()
    if not manifest_path.is_relative_to(output_root):
        raise ValueError("Snapshot manifest is outside the AIT output root")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if pointer.get("snapshot_id") != manifest.get("snapshot_id"):
        raise ValueError("Snapshot pointer and manifest IDs differ")
    reference = manifest["output_artifacts"]["development"]
    events_path = manifest_path.parent / reference["path"]
    if (
        events_path.stat().st_size != reference["bytes"]
        or _sha256(events_path) != reference["sha256"]
    ):
        raise ValueError("Development snapshot fingerprint mismatch")
    events = pd.read_csv(events_path, keep_default_na=True)
    if (
        len(events) != reference["rows"]
        or len(events) != manifest["counts"]["development"]
    ):
        raise ValueError("Development snapshot row count mismatch")
    events["source_event_time"] = pd.to_datetime(
        events["source_event_time"], errors="raise"
    )
    return events, manifest, manifest_path
