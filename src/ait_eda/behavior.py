"""Reusable, label-free behavior measurements for the AIT development snapshot."""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from itertools import combinations, pairwise

import numpy as np
import pandas as pd


def quantiles(values) -> dict:
    s = pd.Series(values).dropna()
    if s.empty:
        return {"n": 0, "p50": None, "p90": None, "p99": None, "max": None}
    return {
        "n": len(s),
        "p50": float(s.quantile(0.5)),
        "p90": float(s.quantile(0.9)),
        "p99": float(s.quantile(0.99)),
        "max": float(s.max()),
    }


def gini(values) -> float:
    x = np.sort(np.asarray(values, dtype=float))
    if not len(x) or x.sum() == 0:
        return 0.0
    return float(
        (2 * np.arange(1, len(x) + 1) - len(x) - 1).dot(x) / (len(x) * x.sum())
    )


def _bins(reference: pd.Series, bins: int = 10):
    values = reference.dropna().astype(float)
    if values.nunique() < 2:
        return np.array([-np.inf, np.inf])
    edges = np.unique(values.quantile(np.linspace(0, 1, bins + 1)).to_numpy())
    edges[0], edges[-1] = -np.inf, np.inf
    return edges


def psi(reference, comparison) -> float | None:
    a, b = pd.Series(reference).dropna(), pd.Series(comparison).dropna()
    if a.empty or b.empty:
        return None
    edges = _bins(a)
    ac = pd.cut(a, edges).value_counts(sort=False).to_numpy(dtype=float) + 0.5
    bc = pd.cut(b, edges).value_counts(sort=False).to_numpy(dtype=float) + 0.5
    ap, bp = ac / ac.sum(), bc / bc.sum()
    return float(np.sum((bp - ap) * np.log(bp / ap)))


def cramers_v(a, b) -> float | None:
    table = pd.crosstab(a, b)
    n = int(table.to_numpy().sum())
    if n == 0 or min(table.shape) < 2:
        return None
    observed = table.to_numpy(dtype=float)
    expected = observed.sum(1)[:, None] * observed.sum(0)[None, :] / n
    chi = np.divide(
        (observed - expected) ** 2,
        expected,
        out=np.zeros_like(expected),
        where=expected > 0,
    ).sum()
    return float(np.sqrt((chi / n) / min(table.shape[0] - 1, table.shape[1] - 1)))


def _account_metrics(events: pd.DataFrame) -> pd.DataFrame:
    if events.empty:
        return pd.DataFrame(
            columns=[
                "account_key",
                "events",
                "failures",
                "failure_rate",
                "networks",
                "devices",
                "span_days",
                "active_days",
            ]
        )
    data = events.copy()
    data["day"] = data.source_event_time.dt.floor("D")
    account = (
        data.groupby("account_key")
        .agg(
            events=("event_id", "size"),
            failures=("outcome", lambda x: int((x == "failure").sum())),
            networks=("network_key", "nunique"),
            devices=("target_device_key", "nunique"),
            first=("source_event_time", "min"),
            last=("source_event_time", "max"),
            active_days=("day", "nunique"),
        )
        .reset_index()
    )
    account["failure_rate"] = account.failures / account.events
    account["span_days"] = (
        account["last"] - account["first"]
    ).dt.total_seconds() / 86400
    return account


def _entity_window_rows(events: pd.DataFrame) -> list[dict]:
    """Measure strict-prior entity history; equal timestamps do not see one another."""
    rows: list[dict] = []
    attributes = ("network_key", "target_device_key")
    windows = (("1d", pd.Timedelta(days=1)), ("7d", pd.Timedelta(days=7)))
    for attribute in attributes:
        distinct: dict[str, list[int]] = {name: [] for name, _ in windows}
        history_available: dict[str, int] = defaultdict(int)
        evaluated: Counter = Counter()
        new_values: Counter = Counter()
        for _, group in events.groupby("account_key", sort=False):
            group = group.sort_values(["source_event_time", "raw_ref"])
            queues = {name: deque() for name, _ in windows}
            counts = {name: Counter() for name, _ in windows}
            for timestamp, batch in group.groupby("source_event_time", sort=False):
                for name, duration in windows:
                    queue = queues[name]
                    counter = counts[name]
                    cutoff = timestamp - duration
                    while queue and queue[0][0] < cutoff:
                        _, old = queue.popleft()
                        counter[old] -= 1
                        if counter[old] == 0:
                            del counter[old]
                observed = [value for value in batch[attribute] if pd.notna(value)]
                for value in observed:
                    for name, _ in windows:
                        evaluated[name] += 1
                        new_values[name] += int(value not in counts[name])
                        distinct[name].append(len(counts[name]))
                        history_available[name] += int(bool(counts[name]))
                for value in observed:
                    for name, _ in windows:
                        queues[name].append((timestamp, value))
                        counts[name][value] += 1
        for name, _ in windows:
            summary = quantiles(distinct[name])
            rows.append(
                {
                    "attribute": attribute,
                    "window": name,
                    "evaluated": evaluated[name],
                    "history_available": history_available[name],
                    "distinct_p50": summary["p50"],
                    "distinct_p90": summary["p90"],
                    "distinct_p99": summary["p99"],
                    "new_values": new_values[name],
                    "new_rate": (
                        new_values[name] / evaluated[name] if evaluated[name] else None
                    ),
                }
            )
    return rows


def _cold_start_rows(events: pd.DataFrame) -> list[dict]:
    """Network novelty at exact counts of strict-prior network observations."""
    thresholds = (1, 2, 5, 10, 20, 50, 100)
    totals = Counter()
    novel = Counter()
    for _, group in events.groupby("account_key", sort=False):
        group = group.sort_values(["source_event_time", "raw_ref"])
        seen: set[str] = set()
        observed_count = 0
        for _, batch in group.groupby("source_event_time", sort=False):
            observed = [value for value in batch.network_key if pd.notna(value)]
            if observed_count in thresholds:
                for value in observed:
                    totals[observed_count] += 1
                    novel[observed_count] += int(value not in seen)
            seen.update(observed)
            observed_count += len(observed)
    return [
        {
            "history_events": threshold,
            "evaluated": totals[threshold],
            "new_values": novel[threshold],
            "new_rate": (
                novel[threshold] / totals[threshold] if totals[threshold] else None
            ),
        }
        for threshold in thresholds
    ]


def measure(events: pd.DataFrame) -> dict[str, list[dict]]:
    e = events.sort_values(["account_key", "source_event_time", "raw_ref"]).copy()
    e["day"] = e.source_event_time.dt.floor("D")
    account = _account_metrics(e)
    volumes = account.events.sort_values(ascending=False)
    cumulative = volumes.cumsum() / volumes.sum()
    n80 = int((cumulative < 0.8).sum() + 1)
    top1 = max(1, int(np.ceil(len(volumes) * 0.01)))
    tables: dict[str, list[dict]] = {}
    tables["B1.1"] = [
        {
            **quantiles(account.events),
            "accounts": len(account),
            "events": len(e),
            "success": int((e.outcome == "success").sum()),
            "failure": int((e.outcome == "failure").sum()),
            "unknown": int((e.outcome == "unknown").sum()),
        }
    ]
    tables["B1.2"] = [
        {
            "gini": gini(account.events),
            "account_fraction_for_80pct": n80 / len(account),
            "top_1pct_event_fraction": float(volumes.iloc[:top1].sum() / volumes.sum()),
            "accounts_over_1pct": int((account.events > len(e) * 0.01).sum()),
            "accounts": len(account),
        }
    ]
    tables["B1.3"] = [
        {
            **quantiles(account.span_days),
            "accounts": len(account),
            "active_days_p50": float(account.active_days.quantile(0.5)),
            "active_days_p90": float(account.active_days.quantile(0.9)),
        }
    ]
    q1, q3 = account.events.quantile([0.25, 0.75])
    threshold = float(q3 + 3 * (q3 - q1))
    tables["B1.5"] = [
        {
            "metric": "events_per_account",
            "threshold": threshold,
            "outliers": int((account.events > threshold).sum()),
            "accounts": len(account),
            "classification": "valid_but_rare_in_synthetic_testbed",
        }
    ]

    tables["B2"] = _entity_window_rows(e)

    session_rows = []
    for minutes in (15, 30, 60):
        sizes, durations = [], []
        for _, g in e.groupby("account_key", sort=False):
            times = g.source_event_time.tolist()
            start = 0
            for i in range(1, len(times) + 1):
                if (
                    i == len(times)
                    or (times[i] - times[i - 1]).total_seconds() > minutes * 60
                ):
                    sizes.append(i - start)
                    durations.append((times[i - 1] - times[start]).total_seconds())
                    start = i
        session_rows.append(
            {
                "method": f"inactivity_{minutes}m",
                "sessions": len(sizes),
                "events_covered": len(e),
                **{f"events_{k}": v for k, v in quantiles(sizes).items() if k != "n"},
                **{
                    f"seconds_{k}": v
                    for k, v in quantiles(durations).items()
                    if k != "n"
                },
            }
        )
    tables["B3.1"] = session_rows
    transition = Counter()
    for _, g in e.groupby("account_key", sort=False):
        actions = g.action_type.tolist()
        transition.update(pairwise(actions))
    total_pairs = sum(transition.values())
    tables["B3.2"] = [
        {"from_action": a, "to_action": b, "pairs": n, "pair_rate": n / total_pairs}
        for (a, b), n in transition.most_common()
    ]
    rare = [(a, b, n) for (a, b), n in transition.items() if n / total_pairs < 0.0001]
    tables["B3.3"] = [
        {"from_action": a, "to_action": b, "pairs": n, "pair_rate": n / total_pairs}
        for a, b, n in sorted(rare)
    ] or [{"from_action": "none", "to_action": "none", "pairs": 0, "pair_rate": 0.0}]

    midpoint = e.source_event_time.median()
    halves = []
    for label, subset in (
        ("early", e[e.source_event_time < midpoint]),
        ("late", e[e.source_event_time >= midpoint]),
    ):
        x = subset.groupby("account_key").size()
        halves.append((label, x))
    joined = pd.concat(
        [halves[0][1].rename("early"), halves[1][1].rename("late")], axis=1
    ).fillna(0)
    tables["B5.1"] = [
        {
            "metric": "events_per_account",
            "psi": psi(joined.early, joined.late),
            "early_events": int((e.source_event_time < midpoint).sum()),
            "late_events": int((e.source_event_time >= midpoint).sum()),
        }
    ]
    tables["B5.2"] = _cold_start_rows(e)

    numeric = account[
        [
            "events",
            "failures",
            "failure_rate",
            "networks",
            "devices",
            "span_days",
            "active_days",
        ]
    ]
    corr = numeric.corr(method="spearman")
    tables["B6.1"] = [
        {
            "left": a,
            "right": b,
            "spearman": float(corr.loc[a, b]),
            "accounts": len(account),
        }
        for a, b in combinations(numeric.columns, 2)
        if pd.notna(corr.loc[a, b])
    ]
    cats = ["event_class", "action_type", "stage", "outcome", "auth_method"]
    tables["B6.2"] = [
        {
            "left": a,
            "right": b,
            "cramers_v": cramers_v(e[a].fillna("<missing>"), e[b].fillna("<missing>")),
            "events": len(e),
        }
        for a, b in combinations(cats, 2)
        if e[a].nunique(dropna=False) > 1 and e[b].nunique(dropna=False) > 1
    ]
    edges = e[["account_key", "target_device_key"]].dropna().drop_duplicates()
    degree_a = edges.groupby("account_key").size()
    degree_d = edges.groupby("target_device_key").size()
    tables["B6.3"] = [
        {
            "account_nodes": int(edges.account_key.nunique()),
            "device_nodes": int(edges.target_device_key.nunique()),
            "edges": len(edges),
            "account_degree_p99": float(degree_a.quantile(0.99)),
            "device_degree_p99": float(degree_d.quantile(0.99)),
        }
    ]
    early_account = _account_metrics(e[e.source_event_time < midpoint])
    late_account = _account_metrics(e[e.source_event_time >= midpoint])
    robust = []
    for row in tables["B6.1"]:
        vals = []
        for subset in (early_account, late_account):
            value = (
                subset[[row["left"], row["right"]]].corr(method="spearman").iloc[0, 1]
                if len(subset) > 2
                else None
            )
            vals.append(float(value) if pd.notna(value) else None)
        robust.append(
            {
                "left": row["left"],
                "right": row["right"],
                "whole": row["spearman"],
                "early": vals[0],
                "late": vals[1],
                "sign_reversal": bool(
                    vals[0] is not None
                    and vals[1] is not None
                    and vals[0] * vals[1] < 0
                ),
            }
        )
    tables["B6.5"] = robust
    missing = []
    for field in ("network_key", "target_account_key", "auth_method"):
        for action, g in e.groupby("action_type"):
            missing.append(
                {
                    "field": field,
                    "action_type": action,
                    "missing": int(g[field].isna().sum()),
                    "events": len(g),
                    "missing_rate": float(g[field].isna().mean()),
                }
            )
    tables["B7"] = missing
    tables["B8"] = [
        {
            "candidate": "prior_event_count_1h",
            "basis": "B1.1/B5.1",
            "definition": "strict prior source-time events in 1h",
            "benign": "scheduled/system activity",
        },
        {
            "candidate": "action_unseen_before",
            "basis": "B3.2/B5.2",
            "definition": "action absent from strict prior account history",
            "benign": "new legitimate workflow",
        },
        {
            "candidate": "failed_login_count_1h",
            "basis": "B1.1",
            "definition": "strict prior failed login attempts in 1h",
            "benign": "typing/configuration errors",
        },
        {
            "candidate": "distinct_network_count_24h",
            "basis": "B2/B5.2",
            "definition": "distinct strict prior network keys in 24h",
            "benign": "legitimate remote access",
        },
    ]
    tables["B9"] = [
        {
            "output": "feature_candidates",
            "count": len(tables["B8"]),
            "decision": "conditional_go_source_time_replay",
        }
    ]
    return tables
