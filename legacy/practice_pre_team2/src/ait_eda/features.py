"""Point-in-time feature code shared by EDA and later scoring."""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter, deque
from math import isfinite

import pandas as pd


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
        return {
            "status": "missing_input",
            "prior_event_count_1h": None,
            "action_unseen_before": None,
        }
    cutoff = current["event_time"]
    namespace = ("scenario_key", "host_key", "account_key")
    prior = [
        r
        for r in history
        if _valid(r)
        and all(r[k] == current[k] for k in namespace)
        and r["event_time"] < cutoff
        and r["available_at"] < cutoff
    ]
    in_window = [r for r in prior if r["event_time"] >= cutoff - window_seconds]
    if not prior:
        return {
            "status": "insufficient_history",
            "prior_event_count_1h": None,
            "action_unseen_before": None,
        }
    return {
        "status": "computable" if in_window else "insufficient_window_history",
        "prior_event_count_1h": len(in_window) if in_window else None,
        "action_unseen_before": int(
            current["action_type"] not in {r.get("action_type") for r in prior}
        ),
    }


FEATURES = (
    "prior_event_count_1h",
    "action_unseen_before",
    "failed_login_count_1h",
    "distinct_network_count_24h",
)


def compute_snapshot(events: pd.DataFrame) -> pd.DataFrame:
    """Compute source-time replay features; equal-timestamp events never see each other."""
    ordered = events.sort_values(["account_key", "source_event_time", "raw_ref"]).copy()
    result = pd.DataFrame(index=ordered.index, columns=[*FEATURES, "feature_status"])
    for _, group in ordered.groupby("account_key", sort=False):
        times = [x.to_pydatetime() for x in group.source_event_time]
        actions = group.action_type.tolist()
        outcomes = group.outcome.tolist()
        networks = group.network_key.tolist()
        failed_prefix = [0]
        for action, outcome in zip(actions, outcomes):
            failed_prefix.append(
                failed_prefix[-1] + int(action == "login" and outcome == "failure")
            )
        seen_actions: set[str] = set()
        queue: deque[tuple] = deque()
        network_counts: Counter = Counter()
        i = 0
        while i < len(group):
            j = i + 1
            while j < len(group) and times[j] == times[i]:
                j += 1
            one_hour = times[i] - pd.Timedelta(hours=1)
            day = times[i] - pd.Timedelta(hours=24)
            left1 = bisect_left(times, one_hour, 0, i)
            right = i
            while queue and queue[0][0] < day:
                _, old = queue.popleft()
                network_counts[old] -= 1
                if network_counts[old] == 0:
                    del network_counts[old]
            for pos in range(i, j):
                idx = group.index[pos]
                result.at[idx, "feature_status"] = (
                    "computable" if i else "insufficient_history"
                )
                if i:
                    result.at[idx, "prior_event_count_1h"] = right - left1
                    result.at[idx, "failed_login_count_1h"] = (
                        failed_prefix[right] - failed_prefix[left1]
                    )
                    result.at[idx, "action_unseen_before"] = int(
                        actions[pos] not in seen_actions
                    )
                    result.at[idx, "distinct_network_count_24h"] = len(network_counts)
            seen_actions.update(actions[i:j])
            for pos in range(i, j):
                if pd.notna(networks[pos]):
                    queue.append((times[pos], networks[pos]))
                    network_counts[networks[pos]] += 1
            i = j
    return ordered.join(result)


def verify_replay(
    events: pd.DataFrame,
    computed: pd.DataFrame,
    sample_size: int = 1000,
    seed: int = 271828,
) -> dict:
    if len(computed) < sample_size:
        raise ValueError("C5 requires at least 1,000 real scoring units")
    sample = computed.sample(sample_size, random_state=seed)
    mismatches = 0
    for row in sample.itertuples():
        history = events[
            (events.account_key == row.account_key)
            & (events.source_event_time < row.source_event_time)
        ]
        h1 = history[
            history.source_event_time >= row.source_event_time - pd.Timedelta(hours=1)
        ]
        h24 = history[
            history.source_event_time >= row.source_event_time - pd.Timedelta(hours=24)
        ]
        if history.empty:
            expected = [None, None, None, None]
        else:
            expected = [
                len(h1),
                int(row.action_type not in set(history.action_type)),
                int(((h1.action_type == "login") & (h1.outcome == "failure")).sum()),
                int(h24.network_key.nunique()),
            ]
        actual = [
            row.prior_event_count_1h,
            row.action_unseen_before,
            row.failed_login_count_1h,
            row.distinct_network_count_24h,
        ]
        for a, b in zip(actual, expected):
            if (pd.isna(a) and b is None) or a == b:
                continue
            mismatches += 1
    return {
        "sample_size": sample_size,
        "seed": seed,
        "comparisons": sample_size * len(FEATURES),
        "mismatches": mismatches,
        "match_rate": 1 - mismatches / (sample_size * len(FEATURES)),
    }
