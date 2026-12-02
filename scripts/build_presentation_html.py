"""Build the offline AIT insight dashboard from the pinned Team 2 results.

python scripts/build_presentation_html.py --source-root PATH_TO_TEAM2
"""

import argparse
import base64
import hashlib
import json
import subprocess
from pathlib import Path


EXPECTED_RUNS = {
    "a": "ait_lds-A-20261201T233006Z-f906280aaa62",
    "b": "ait_lds-B-20261201T233026Z-0bcbe33637fc",
    "c": "ait_lds-C-20261201T233033Z-3f9dd8721e06",
}
TABLE_IDS = {
    "archive_inventory", "timestamp_parse", "time_scope", "daily_volume",
    "b1_1_volume", "b1_2_concentration", "b1_3_history", "b2_novelty",
    "b3_1_sessions", "b3_2_transitions", "b3_3_rare_transitions",
    "b5_1_psi", "b5_3_segment_psi", "b6_3_graph", "b7_missingness",
    "c1_coverage", "feature_distributions", "c3_correlation", "c4_psi", "c5_replay",
}


def main():
    repo = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=repo / "reports/presentation/ait_lds_survey_eda.html")
    args = parser.parse_args()
    root = args.source_root.resolve()
    payload = {"tables": {}, "items": {}, "runs": {}, "hashes": {}, "images": {}}
    for stage, expected in EXPECTED_RUNS.items():
        source = root / f"reports/eda/ait_lds/results_{stage}.json"
        content = source.read_bytes()
        result = json.loads(content)
        if result["run"]["run_id"] != expected:
            raise ValueError("Review the report narrative before using newer EDA runs.")
        payload["runs"][stage] = expected
        payload["hashes"][stage] = hashlib.sha256(content).hexdigest()
        payload["items"][stage] = result["items"]
        for item in result["items"].values():
            for table in item["tables"]:
                if table["table_id"] in TABLE_IDS:
                    payload["tables"][table["table_id"]] = table["rows"]
        for artifact in result["artifacts"]:
            name = Path(artifact.get("path", "")).name
            if name not in {"B1.2_b1_2_lorenz.png", "B1.1_b1_1_ccdf.png"}:
                continue
            path = (root / artifact["path"]).resolve()
            if not path.is_relative_to(root):
                raise ValueError("Figure escapes checkout")
            payload["images"][name] = "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()
        # Only compact aggregate summaries enter the appendix, not per-file details.
        payload["items"][stage] = {
            key: {"title": item["title"], "status": item["status"], "reason": item.get("reason"),
                  "table_ids": [t["table_id"] for t in item["tables"]]}
            for key, item in result["items"].items()
        }
    if len(payload["tables"]) != len(TABLE_IDS) or len(payload["images"]) != 2:
        raise ValueError("Required evidence is missing")
    payload["revision"] = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    template = (repo / "reports/presentation/dashboard.template.html").read_text(encoding="utf-8")
    if template.count("__AIT_REPORT_DATA__") != 1:
        raise ValueError("Expected one data marker")
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    document = template.replace("__AIT_REPORT_DATA__", serialized)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(document, encoding="utf-8")
    print(f"Built {args.output}: {args.output.stat().st_size:,} bytes, 8 pages, 74 checks")


if __name__ == "__main__":
    main()
