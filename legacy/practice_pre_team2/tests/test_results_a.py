import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "reports/eda/ait_lds/results_a.json"
EXPECTED_IDS = [
    f"A{group}.{number}"
    for group, size in ((1, 5), (2, 6), (3, 6), (4, 3), (5, 6), (6, 10), (7, 6))
    for number in range(1, size + 1)
] + ["A8", "A9"]


class ResultsATest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads(RESULT.read_text(encoding="utf-8"))

    def test_covers_exactly_44_team2_items(self):
        self.assertEqual(self.result["schema_version"], "1.1.0")
        self.assertEqual(self.result["source_id"], "ait_lds")
        self.assertEqual(self.result["stage"], "A")
        self.assertEqual(self.result["run"]["execution_status"], "completed")
        self.assertEqual(self.result["run"]["requested_items"], EXPECTED_IDS)
        self.assertEqual(list(self.result["items"]), EXPECTED_IDS)

    def test_non_pass_items_explain_their_status(self):
        allowed = {"pass", "deviation", "not_applicable", "not_measured"}
        for item_id, item in self.result["items"].items():
            self.assertIn(item["status"], allowed, item_id)
            if item["status"] != "pass":
                has_item_reason = bool(item.get("reason"))
                has_row_reason = any(
                    row.get("reason")
                    for table in item.get("tables", [])
                    for row in table.get("rows", [])
                    if row.get("status") != "pass"
                )
                self.assertTrue(has_item_reason or has_row_reason, item_id)

    def test_input_resources_are_fingerprinted(self):
        resources = self.result["resources"]
        self.assertEqual(len(resources), 8)
        for resource in resources:
            self.assertEqual(resource["sha256_expected"], resource["sha256_measured"])
            self.assertEqual(len(resource["sha256_measured"]), 64)

    def test_notebook_completion_matches_result_run(self):
        notebook_path = ROOT / "notebooks/eda/ait_lds/01_structure_quality.ipynb"
        notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        completions = [
            output.get("metadata", {}).get("absg_eda", {})
            for cell in notebook["cells"]
            for output in cell.get("outputs", [])
            if output.get("metadata", {}).get("absg_eda", {}).get("kind")
            == "completion"
        ]
        self.assertEqual(len(completions), 1)
        self.assertEqual(completions[0]["run_id"], self.result["run"]["run_id"])


if __name__ == "__main__":
    unittest.main()
