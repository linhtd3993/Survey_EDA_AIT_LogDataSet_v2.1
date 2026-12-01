"""Cross-artifact regressions: count conservation, lineage, figures, honest gates."""

import base64
import hashlib
import json
import subprocess
import unittest
from pathlib import Path

from ait_eda.pipeline import resolve_snapshot

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/eda/ait_lds"
NOTEBOOKS = {
    "A": "01_structure_quality.ipynb",
    "B": "02_behavior.ipynb",
    "C": "03_features.ipynb",
}


class SubmissionArtifactsTests(unittest.TestCase):
    def result(self, stage):
        return json.loads(
            (REPORT / f"results_{stage.lower()}.json").read_text(encoding="utf-8")
        )

    def test_direct_run_completion_and_figure_bytes_match(self):
        for stage, name in NOTEBOOKS.items():
            result = self.result(stage)
            notebook = json.loads(
                (ROOT / "notebooks/eda/ait_lds" / name).read_text(encoding="utf-8")
            )
            outputs = [o for c in notebook["cells"] for o in c.get("outputs", [])]
            tags = [o.get("metadata", {}).get("absg_eda", {}) for o in outputs]
            completions = [t for t in tags if t.get("kind") == "completion"]
            self.assertEqual(len(completions), 1, stage)
            self.assertEqual(completions[0]["run_id"], result["run"]["run_id"])
            self.assertTrue(
                all(
                    c["execution_count"] is not None
                    for c in notebook["cells"]
                    if c["cell_type"] == "code"
                )
            )
            for artifact in result["artifacts"]:
                if artifact["kind"] != "figure":
                    continue
                inline = next(
                    o
                    for o in outputs
                    if o.get("metadata", {}).get("absg_eda", {}).get("artifact_id")
                    == artifact["artifact_id"]
                )
                self.assertEqual(
                    base64.b64decode("".join(inline["data"]["image/png"])),
                    (ROOT / artifact["path"]).read_bytes(),
                )

    def test_parent_a_fingerprint_is_the_current_a(self):
        expected = hashlib.sha256((REPORT / "results_a.json").read_bytes()).hexdigest()
        for stage in "BC":
            self.assertEqual(
                self.result(stage)["references"]["parent_a"]["sha256"], expected
            )

    def test_all_references_are_pinned_and_input_notebook_source_matches(self):
        for stage, name in NOTEBOOKS.items():
            result = self.result(stage)
            for key, ref in result["references"].items():
                actual = (ROOT / ref["path"]).read_bytes()
                if ref["sha256"] is not None:
                    self.assertEqual(
                        hashlib.sha256(actual).hexdigest(), ref["sha256"], (stage, key)
                    )
                else:
                    self.assertFalse(result["run"]["git_dirty"], (stage, key))
                    committed = subprocess.check_output(
                        ["git", "show", f"{result['run']['git_commit']}:{ref['path']}"],
                        cwd=ROOT,
                    )
                    self.assertEqual(actual, committed, (stage, key))
            original = json.loads(
                (ROOT / result["references"]["notebook"]["path"]).read_text(
                    encoding="utf-8"
                )
            )
            executed = json.loads(
                (ROOT / "notebooks/eda/ait_lds" / name).read_text(encoding="utf-8")
            )
            self.assertEqual(
                [c["source"] for c in original["cells"]],
                [c["source"] for c in executed["cells"]],
            )

    def test_bc_measured_against_published_snapshot(self):
        b = self.result("B")
        c = self.result("C")
        events, manifest, _ = resolve_snapshot(ROOT)
        self.assertEqual(len(b["items"]), 23)
        self.assertEqual(len(c["items"]), 7)
        self.assertIn("snapshot_manifest", b["references"])
        self.assertIn("snapshot_manifest", c["references"])
        self.assertGreater(
            sum(i["status"] == "measured" for i in b["items"].values()), 0
        )
        self.assertEqual(
            sum(i["status"] == "not_measured" for i in b["items"].values()), 0
        )
        self.assertEqual(sum(i["status"] == "measured" for i in c["items"].values()), 7)
        self.assertEqual(len(events), manifest["counts"]["development"])
        self.assertEqual(b["scope"]["snapshot_id"], manifest["snapshot_id"])
        self.assertEqual(c["scope"]["snapshot_id"], manifest["snapshot_id"])
        self.assertEqual(b["scope"]["evaluation_protocol_ref"], "protocol")
        self.assertEqual(c["scope"]["evaluation_protocol_ref"], "protocol")
        c5_rows = c["items"]["C5"]["tables"][0]["rows"]
        self.assertGreaterEqual(c5_rows[0]["sample_size"], 1000)
        self.assertEqual(c5_rows[0]["mismatches"], 0)

    def test_audit_auth_intake_conserves_counts_and_hides_identifiers(self):
        evidence = json.loads(
            (REPORT / "intake_quality.json").read_text(encoding="utf-8")
        )
        self.assertEqual(len({r["dataset"] for r in evidence["files"]}), 8)
        for row in evidence["files"]:
            self.assertEqual(
                row["timestamp_ok"] + row["timestamp_unknown"] + row["utf8_errors"],
                row["lines"],
            )
            self.assertLessEqual(row["decreasing_pairs"], row["adjacent_pairs"])
        for row in evidence["fields"]:
            self.assertEqual(
                row["missing"], row["absent_count"] + row["empty_token_count"]
            )
            self.assertEqual(
                row["denominator"] - row["present"], row["absent_count"]
            )  # fixture run has no UTF-8 errors
        self.assertTrue(
            all(
                "value" not in r and "account" not in r and "ip" not in r
                for r in evidence["identifier_profiles"]
            )
        )

    def test_flags_have_exactly_one_quality_log_entry(self):
        quality_log = (REPORT / "QUALITY_LOG.md").read_text(encoding="utf-8")
        for stage in "ABC":
            for flag in self.result(stage)["flags"]:
                self.assertEqual(quality_log.count("| " + flag["flag_id"] + " |"), 1)


if __name__ == "__main__":
    unittest.main()
