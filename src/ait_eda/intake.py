"""Streaming AIT audit/auth inspection. Only safe aggregates leave this module.

This is intake quality analysis, not behavior profiling of an unpublished snapshot.
No annotation, attack schedule, context.yml or account value is exported.
"""

from __future__ import annotations

import hashlib
import io
import ipaddress
import json
import re
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZipFile

AUDIT_PATH = re.compile(r"gather/[^/]+/logs/audit/audit\.log(?:\.\d+)?$")
AUTH_PATH = re.compile(r"gather/[^/]+/logs/auth\.log(?:\.\d+)?$")
KV = re.compile(r'\b([a-zA-Z_]+)=(?:"([^"]*)"|([^\s\'\"]+))')
EPOCH = re.compile(r"audit\((\d+(?:\.\d+)?):(\d+)\)")
SYS = re.compile(r"^(\w{3})\s+(\d{1,2}) (\d\d:\d\d:\d\d)")
MONTHS = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]
MISSING = {"", "?", "-", "NA", "N/A", "NaN", "nan", "null", "NULL", "None", "(unknown)"}
FIELDS = ("acct", "auid", "uid", "ses", "addr", "res")
IDENTIFIERS = {"acct", "auid", "uid", "ses", "addr"}


def audit_fields(text):
    """Parse audit key/value payload; duplicated keys are reported, never silently renamed."""
    values = {}
    key_counts = Counter(re.findall(r"\b([a-zA-Z_]+)=", text))
    repeated = sum(n - 1 for n in key_counts.values())
    for match in KV.finditer(text):
        key, quoted, bare = match.groups()
        values[key] = quoted if quoted is not None else bare
    return values, repeated


def timestamp(text, family, year, utc):
    if family == "audit":
        match = EPOCH.search(text)
        return float(match[1]) if match else None
    match = SYS.match(text)
    if not match or not utc:
        return None
    month, day, clock = match.groups()
    return datetime.fromisoformat(
        f"{year}-{MONTHS.index(month) + 1:02}-{int(day):02}T{clock}+00:00"
    ).timestamp()


def auth_class(text):
    # These are lexical line classes, not inferred login outcomes or sessions.
    if "Accepted " in text:
        return "accepted_token"
    if "Failed password" in text or "authentication failure" in text:
        return "failure_token"
    if "session opened" in text:
        return "session_open_token"
    if "session closed" in text:
        return "session_close_token"
    if "sudo:" in text:
        return "sudo_token"
    return "other"


def inspect(root: Path, intake_id: str) -> dict:
    """Read ALL audit/auth files of all manifest archives, not a first-N sample."""
    manifest = json.loads(
        (root / "outputs/archive_manifest.json").read_text(encoding="utf-8")
    )
    file_rows, field_rows, categories, identifiers = (
        [],
        [],
        Counter(),
        defaultdict(Counter),
    )
    missing_patterns, daily, precision, empty_tokens = (
        Counter(),
        Counter(),
        Counter(),
        Counter(),
    )
    by_type = defaultdict(lambda: {"n": 0, "present": Counter()})
    for archive in manifest:
        ds = archive["dataset"]
        year = int(archive["metadata"]["start"][:4])
        with ZipFile(root / "data/archives" / archive["archive"]) as z:
            for entry in z.infolist():
                path = entry.filename
                if not (AUDIT_PATH.fullmatch(path) or AUTH_PATH.fullmatch(path)):
                    continue
                family = "audit" if AUDIT_PATH.fullmatch(path) else "auth"
                host = path.split("/")[1]
                utc = any(
                    archive["host_timezone_files"].get(
                        f"gather/{host}/configs/{prefix}timezone"
                    )
                    in ("UTC", "Etc/UTC")
                    for prefix in ("", "etc/")
                )
                counts, present, nulls, kinds = (
                    Counter(),
                    Counter(),
                    Counter(),
                    Counter(),
                )
                seen, times = set(), Counter()
                previous = low = high = None
                with z.open(entry) as stream:
                    for raw in io.BufferedReader(stream):
                        counts["lines"] += 1
                        try:
                            text = raw.decode("utf-8", errors="strict")
                        except UnicodeDecodeError:
                            counts["utf8_errors"] += 1
                            previous = None
                            continue
                        digest = hashlib.sha256(raw.rstrip(b"\r\n")).digest()
                        counts["duplicate_lines"] += digest in seen
                        seen.add(digest)
                        try:
                            t = timestamp(text, family, year, utc)
                        except (ValueError, OverflowError):
                            t = None
                        if t is not None:
                            counts["timestamp_ok"] += 1
                            if previous is not None:
                                counts["adjacent_pairs"] += 1
                                counts["decreasing_pairs"] += t < previous
                            previous = t
                            times[t] += 1
                            low = t if low is None else min(low, t)
                            high = t if high is None else max(high, t)
                            day = datetime.fromtimestamp(t, UTC).date().isoformat()
                            daily[ds, family, day] += 1
                            precision[
                                family, "fractional" if t != int(t) else "whole_second"
                            ] += 1
                        else:
                            counts["timestamp_unknown"] += 1
                            previous = None
                        if family == "audit":
                            fields, repeats = audit_fields(text)
                            counts["duplicate_key_lines"] += repeats > 0
                            kind = fields.get("type", "unparsed")
                            kinds[kind] += 1
                            type_info = by_type[ds, kind]
                            type_info["n"] += 1
                            absent = []
                            for field in FIELDS:
                                value = fields.get(field)
                                present[field] += value is not None
                                missing = value is None or value.strip() in MISSING
                                nulls[field] += missing
                                if missing:
                                    empty_tokens[
                                        ds,
                                        field,
                                        "(absent_field)"
                                        if value is None
                                        else value.strip(),
                                    ] += 1
                                type_info["present"][field] += not missing
                                if missing:
                                    absent.append(field)
                                elif field in IDENTIFIERS:
                                    # Value sets stay in memory; output contains counts and lengths only.
                                    identifiers[ds, field][value] += 1
                                if field == "addr" and not missing:
                                    counts["ip_evaluated"] += 1
                                    try:
                                        ipaddress.ip_address(value)
                                    except ValueError:
                                        counts["ip_invalid"] += 1
                            missing_patterns[
                                ds, "|".join(absent) or "none", len(absent)
                            ] += 1
                            result = fields.get("res", "absent")
                            categories[
                                ds,
                                "audit",
                                "res",
                                result
                                if result
                                in {"success", "failed", "yes", "no", "absent"}
                                else "other",
                            ] += 1
                        else:
                            kind = auth_class(text)
                            kinds[kind] += 1
                        categories[
                            ds,
                            family,
                            "type" if family == "audit" else "line_class",
                            kind,
                        ] += 1
                row = {
                    "dataset": ds,
                    "family": family,
                    "file_index": len(file_rows) + 1,
                    "timezone_config_utc": utc,
                    "first_epoch": low,
                    "last_epoch": high,
                    **{
                        k: counts[k]
                        for k in (
                            "lines",
                            "utf8_errors",
                            "duplicate_lines",
                            "timestamp_ok",
                            "timestamp_unknown",
                            "adjacent_pairs",
                            "decreasing_pairs",
                            "duplicate_key_lines",
                            "ip_evaluated",
                            "ip_invalid",
                        )
                    },
                    "tied_timestamp_records": sum(n for n in times.values() if n > 1),
                }
                file_rows.append(row)
                if family == "audit":
                    field_rows.extend(
                        {
                            "dataset": ds,
                            "file_index": row["file_index"],
                            "field": f,
                            "present": present[f],
                            "missing": nulls[f],
                            "absent_count": counts["lines"]
                            - present[f]
                            - counts["utf8_errors"],
                            "empty_token_count": nulls[f]
                            - (counts["lines"] - present[f] - counts["utf8_errors"]),
                            "denominator": counts["lines"],
                        }
                        for f in FIELDS
                    )
    return {
        "intake_id": intake_id,
        "scope": "all audit/auth files in all eight no-pcaps ZIPs; no annotation read",
        "files": file_rows,
        "fields": field_rows,
        "categories": [
            {"dataset": d, "family": f, "field": k, "token": v, "count": n}
            for (d, f, k, v), n in sorted(categories.items())
        ],
        "identifier_profiles": [
            {
                "dataset": d,
                "field": f,
                "distinct_values": len(c),
                "min_length": min(map(len, c)),
                "max_length": max(map(len, c)),
                "observed": sum(c.values()),
            }
            for (d, f), c in sorted(identifiers.items())
            if c
        ],
        "missing_patterns": [
            {"dataset": d, "pattern": p, "missing_fields": k, "count": n}
            for (d, p, k), n in sorted(missing_patterns.items())
        ],
        "record_type_fields": [
            {
                "dataset": d,
                "record_type": k,
                "field": f,
                "present": v["present"][f],
                "denominator": v["n"],
            }
            for (d, k), v in sorted(by_type.items())
            for f in FIELDS
        ],
        "empty_tokens": [
            {"dataset": d, "field": f, "token": token, "count": n}
            for (d, f, token), n in sorted(empty_tokens.items())
        ],
        "daily": [
            {"dataset": d, "family": f, "day": day, "count": n}
            for (d, f, day), n in sorted(daily.items())
        ],
        "precision": [
            {"family": f, "representation": k, "count": n}
            for (f, k), n in sorted(precision.items())
        ],
    }
