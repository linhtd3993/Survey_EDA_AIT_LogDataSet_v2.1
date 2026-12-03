"""Execute A/B/C from fresh kernels and validate JSON plus actual inline outputs."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--team2-root", type=Path)
    parser.add_argument("--stages", default="ABC")
    parser.add_argument(
        "--run-id",
        default=os.environ.get("AIT_RUN_ID", "ait-v21-hkdn-a-01"),
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "src"))
    from ait_eda.runtime import resolve_team2_root

    if args.team2_root:
        os.environ["ABSG_TEAM2_ROOT"] = str(args.team2_root.resolve())
    try:
        team2 = resolve_team2_root(root)
    except FileNotFoundError as error:
        parser.error(str(error))
    os.environ["ABSG_TEAM2_ROOT"] = str(team2.resolve())
    os.environ["AIT_RUN_ID"] = args.run_id
    sys.path.insert(0, str(team2 / "src"))
    from absg_data.eda import results as eda

    paths = {
        "A": "01_structure_quality.ipynb",
        "B": "02_behavior.ipynb",
        "C": "03_features.ipynb",
    }
    summary = {}
    for stage in args.stages:
        path = root / "notebooks/eda/ait_lds" / paths[stage]
        notebook = nbformat.read(path, as_version=4)
        print("Executing", stage, flush=True)
        with TemporaryDirectory(prefix="ait-eda-input-") as input_dir:
            # Pin source without outputs. Run archives this external reference under its own run_id.
            source_notebook = nbformat.from_dict(notebook)
            for cell in source_notebook.cells:
                if cell.cell_type == "code":
                    cell.outputs = []
                    cell.execution_count = None
                cell.metadata.pop("execution", None)
            input_path = Path(input_dir) / "notebook.ipynb"
            nbformat.write(source_notebook, input_path)
            os.environ["AIT_NOTEBOOK_INPUT"] = str(input_path)
            try:
                NotebookClient(
                    notebook,
                    timeout=300,
                    kernel_name="python3",
                    resources={"metadata": {"path": str(root)}},
                ).execute()
                eda.validate_notebook_outputs(notebook)
            finally:
                nbformat.write(notebook, path)
                os.environ.pop("AIT_NOTEBOOK_INPUT", None)
        result = json.loads(
            (root / f"reports/eda/ait_lds/results_{stage.lower()}.json").read_text(
                encoding="utf-8"
            )
        )
        eda.validate(result, root=root)
        summary[stage] = {
            "run_id": result["run"]["run_id"],
            "items": len(result["items"]),
            "statuses": {
                s: sum(i["status"] == s for i in result["items"].values())
                for s in eda.STAGE_STATUSES[stage]
            },
            "figures": sum(a["kind"] == "figure" for a in result["artifacts"]),
        }
        print(summary[stage], flush=True)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
