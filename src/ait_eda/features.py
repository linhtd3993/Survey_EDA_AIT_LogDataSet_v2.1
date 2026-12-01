"""Prototype feature contract. Requires mapped identity and verified availability.

Not wired to Team 2 scoring; fixture validation is not a C5 snapshot measurement.
"""
from __future__ import annotations

from math import isfinite


def _valid(row):
    identifiers = ("account_key", "host_key", "scenario_key")
    return all(isinstance(row.get(k), str) and row[k] for k in identifiers) and all(
        type(row.get(k)) in (int, float) and isfinite(row[k])
        for k in ("event_time", "available_at")
    )


def compute(history, current, window_seconds=3600):
    """Exclude current, future, unavailable and equal-timestamp records, including ties."""
    if window_seconds <= 0:
        raise ValueError("window_seconds must be positive")
    if not _valid(current) or not current.get("action_type"):
        return {"status": "missing_input", "prior_event_count_1h": None, "action_unseen_before": None}
    cutoff = current["event_time"]
    namespace = ("scenario_key", "host_key", "account_key")
    prior = [r for r in history if _valid(r)
             and all(r[k] == current[k] for k in namespace)
             and r["event_time"] < cutoff and r["available_at"] < cutoff]
    in_window = [r for r in prior if r["event_time"] >= cutoff - window_seconds]
    if not prior:
        return {"status": "insufficient_history", "prior_event_count_1h": None, "action_unseen_before": None}
    return {"status": "computable" if in_window else "insufficient_window_history",
            "prior_event_count_1h": len(in_window) if in_window else None,
            "action_unseen_before": int(current["action_type"] not in {r.get("action_type") for r in prior})}
