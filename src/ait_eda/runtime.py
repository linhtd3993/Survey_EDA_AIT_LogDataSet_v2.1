"""Local runtime discovery without hard-coding a contributor's checkout."""

from __future__ import annotations

import json
import os
from pathlib import Path


def resolve_team2_root(project_root: Path) -> Path:
    candidates: list[Path] = []
    if os.environ.get("ABSG_TEAM2_ROOT"):
        candidates.append(Path(os.environ["ABSG_TEAM2_ROOT"]))
    local = project_root / "configs/local_paths.json"
    if local.is_file():
        value = json.loads(local.read_text(encoding="utf-8")).get("team2_root")
        if value:
            candidates.append(Path(value))
    for parent in (project_root, *project_root.parents):
        candidates.extend(
            [
                parent
                / "team2_dev_for_ait/intern2_sgod_uth_2026_account_data_scientists_team2",
                parent / "intern2_sgod_uth_2026_account_data_scientists_team2",
            ]
        )
    for candidate in candidates:
        root = candidate.expanduser().resolve()
        if (root / "src/absg_data/eda/results.py").is_file():
            return root
    raise FileNotFoundError(
        "Không tìm thấy checkout Team 2. Đặt ABSG_TEAM2_ROOT hoặc tạo "
        "configs/local_paths.json theo configs/local_paths.example.json."
    )
