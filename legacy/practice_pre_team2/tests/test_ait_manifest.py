"""Cross-check the HKDN source declaration against the accepted lab inventory."""

import csv
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


class AitManifestTests(unittest.TestCase):
    def test_eight_no_pcaps_archives_match_lab_fingerprints(self):
        source = yaml.safe_load(
            (ROOT / "data/sources/ait_lds.yaml").read_text(encoding="utf-8")
        )
        with (ROOT / "configs/archives.csv").open(
            encoding="utf-8-sig", newline=""
        ) as stream:
            lab = {row["key"]: row for row in csv.DictReader(stream)}

        self.assertEqual(source["source_id"], "ait_lds")
        upstream = {row["filename"]: row for row in source["upstream_archives"]}
        self.assertEqual(len(upstream), 8)
        self.assertEqual(set(upstream), set(lab))
        resources = {row["path"].split("/")[-1]: row for row in source["resources"]}
        self.assertEqual(set(resources), set(lab))

        for name, row in lab.items():
            with self.subTest(archive=name):
                self.assertTrue(name.endswith("_no-pcaps.zip"))
                self.assertEqual(upstream[name]["size_bytes"], int(row["size"]))
                self.assertEqual(
                    upstream[name]["md5"], row["checksum"].removeprefix("md5:")
                )
                self.assertEqual(resources[name]["size_bytes"], int(row["size"]))
                self.assertEqual(resources[name]["role"], "source_log")

        self.assertEqual(
            source["assessment"], "research/datasets/datasheets/ait_lds.md"
        )


if __name__ == "__main__":
    unittest.main()
