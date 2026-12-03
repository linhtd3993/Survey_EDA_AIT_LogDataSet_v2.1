"""Build readable AIT submission documents from verified A/B/C artifacts."""

from __future__ import annotations

import json
import os
from collections import Counter
from datetime import date
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/eda/ait_lds"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write(name: str, content: str) -> None:
    (REPORT / name).write_text(content.strip() + "\n", encoding="utf-8")


def table(headers: list[str], rows: list[list[object]]) -> str:
    def clean(value: object) -> str:
        return str(value).replace("|", "/").replace("\n", " ")

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(clean(value) for value in row) + " |" for row in rows)
    return "\n".join(lines)


def stage_summary(stage: str, result: dict) -> list[object]:
    statuses = Counter(item["status"] for item in result["items"].values())
    figures = sum(item["kind"] == "figure" for item in result["artifacts"])
    return [
        stage,
        result["run"]["run_id"],
        len(result["items"]),
        dict(statuses),
        figures,
    ]


def detailed_stage(stage: str, result: dict) -> str:
    sections = [
        f"# Phần {stage}. " + {"A": "Cấu trúc và chất lượng", "B": "Hành vi", "C": "Feature"}[stage]
    ]
    sections.append(
        f"Run `{result['run']['run_id']}`; population: {result['scope']['population']}. Mỗi trạng thái áp dụng trong phạm vi ghi tại bảng nguồn."
    )
    current_group = ""
    for item_id, item in result["items"].items():
        group = item_id.split(".")[0]
        if group != current_group:
            sections.append(
                f"## {group}. {item['title'] if item_id == group else 'Các phép kiểm ' + group}"
            )
            current_group = group
        status = item["status"]
        explanation = item["reason"] or (
            "Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối."
            if status == "measured"
            else "Phép kiểm đã hoàn tất trong phạm vi công bố; trạng thái đạt không khẳng định phù hợp nghiệp vụ."
        )
        evidence = (
            ", ".join(t["table_id"] for t in item["tables"])
            or "không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào"
        )
        sections.append(
            f"### {item_id} — {item['title']}\n\n**Trạng thái:** `{status}`. **Giải thích:** {explanation}\n\n**Bằng chứng:** bảng `{evidence}` trong `results_{stage.lower()}.json`; phép tính và output ở notebook {stage}."
        )
        for artifact in result["artifacts"]:
            if artifact["kind"] == "figure" and item_id in artifact["item_ids"]:
                sections.append(f"![{artifact['role']} — {item_id}](../../../{artifact['path']})")
    return "\n\n".join(sections)


def write_progress(
    stage: str, result: dict, snapshot: dict, evidence: dict, normalization: dict
) -> None:
    purpose = {
        "A": "Kiểm cấu trúc, chất lượng và phạm vi kết luận; không nâng phép đo audit/auth thành kết luận cho mọi log family.",
        "B": "Đo hành vi trên development snapshot đã publish; không đọc holdout hoặc annotation.",
        "C": "Đo feature chọn từ B và kiểm replay C5 trên 1.000 đơn vị thật.",
    }[stage]
    rows = [
        [
            key,
            item["title"],
            item["status"],
            len(item["tables"]),
            item["reason"] or "Xem bảng và population",
        ]
        for key, item in result["items"].items()
    ]
    body = (
        f"# Tiến độ EDA {stage}\n\n{purpose}\n\n"
        f"Run: `{result['run']['run_id']}`. Snapshot: "
        f"`{result['scope'].get('snapshot_id') or 'không áp dụng ở A'}`. "
        f"Protocol: `{result['scope'].get('evaluation_protocol_ref') or 'không áp dụng ở A'}`.\n\n"
        + table(["Mục", "Câu hỏi", "Trạng thái", "Số bảng", "Lý do / bằng chứng"], rows)
    )
    if stage == "A":
        keys = (
            "lines",
            "utf8_errors",
            "duplicate_lines",
            "timestamp_ok",
            "decreasing_pairs",
            "tied_timestamp_records",
        )
        counts = [[key, sum(row[key] for row in evidence["files"])] for key in keys]
        body += "\n\n## Phạm vi audit/auth\n\n" + table(
            ["Đại lượng", "Kết quả"], [["files", len(evidence["files"])], *counts]
        )
    else:
        counts = normalization["counts"]
        body += (
            f"\n\n## Lineage\n\nSnapshot `{snapshot['snapshot_id']}` có "
            f"{snapshot['counts']['development']:,} development events. Split theo scenario; "
            "8 scenario đã từng được xem ở lab cũ nên holdout không phải blind evaluation. "
            f"Team 2 normalize `{normalization['run_id']}` là snapshot riêng: "
            f"{counts['accepted_records']:,} accepted / {counts['rejected_records']:,} rejected "
            "trên auth log. B/C hiện dùng snapshot AIT development ở trên, không dùng "
            "snapshot normalize events."
        )
    write(f"{stage}_PROGRESS.md", body)


def main() -> None:
    results = {stage: load(REPORT / f"results_{stage.lower()}.json") for stage in "ABC"}
    evidence = load(REPORT / "intake_quality.json")
    pointer = load(ROOT / "outputs/pipeline/ait_lds/current.json")
    snapshot_path = ROOT / pointer["manifest"]
    snapshot = load(snapshot_path)
    output_root = Path(os.environ.get("ABSG_OUTPUT_ROOT", ROOT / "data")).resolve()
    event_pointer_path = output_root / "runs/current/resources/ait_lds/auth_log_archives.json"
    event_pointer = load(event_pointer_path)
    normalization_path = output_root / event_pointer["manifest"]
    if sha256(normalization_path.read_bytes()).hexdigest() != event_pointer["manifest_sha256"]:
        raise ValueError("Team 2 events snapshot pointer does not match its manifest")
    normalization = load(normalization_path)

    for stage, result in results.items():
        write_progress(stage, result, snapshot, evidence, normalization)

    quality = []
    for stage, result in results.items():
        for flag in result["flags"]:
            decision = (
                "giữ, giới hạn suy luận"
                if any(word in flag["flag_id"] for word in ("ties", "duplicate"))
                else "đánh dấu"
            )
            quality.append(
                [
                    stage,
                    flag["flag_id"],
                    flag["item_id"],
                    flag["problem"],
                    flag["count"],
                    flag["denominator"],
                    decision,
                    flag["reason"],
                ]
            )
    write(
        "QUALITY_LOG.md",
        "# Data Quality Log\n\nMỗi flag trong JSON có đúng một dòng; không tự xóa raw record.\n\n"
        + table(
            ["Stage", "ID", "Mục", "Vấn đề", "Số", "Mẫu số", "Quyết định", "Lý do"],
            quality,
        ),
    )

    progress = [stage_summary(stage, result) for stage, result in results.items()]
    b_measured = sum(item["status"] == "measured" for item in results["B"]["items"].values())
    c_measured = sum(item["status"] == "measured" for item in results["C"]["items"].values())
    details = "\n\n".join(detailed_stage(stage, result) for stage, result in results.items())
    quality_table = table(
        ["Stage", "ID", "Mục", "Vấn đề", "Số", "Mẫu số", "Quyết định", "Lý do"], quality
    )
    normalized_counts = normalization["counts"]
    rejected_fraction = normalized_counts["rejected_records"] / normalized_counts["input_records"]
    write(
        "report.md",
        f"""---
source_id: ait_lds
document_type: eda_report
template_version: 1.3.1
run_date: {date.today().isoformat()}
notebooks: ../../../notebooks/eda/ait_lds/
datasheet: ../../../research/datasets/datasheets/ait_lds.md
source_manifest: ../../../data/sources/ait_lds.yaml
---

# EDA AIT-LDS v2.1 — khả năng phục vụ HKDN

## Kết quả hiện hành

{table(["Stage", "Run", "Số mục", "Trạng thái", "Số hình"], progress)}

Snapshot `{snapshot["snapshot_id"]}` được tạo từ {snapshot["adapter_audit"]["physical_lines"]:,} dòng `auth.log*`, gồm {snapshot["counts"]["development"]:,} development events và {snapshot["counts"]["holdout"]:,} holdout events. B có {b_measured} mục `measured`; C có {c_measured} mục `measured`. `not_applicable` là giới hạn có bằng chứng, không phải phép đo thất bại.

## Kết luận sử dụng dữ liệu

AIT phù hợp có điều kiện để nghiên cứu authentication/session/sudo trong namespace `(scenario, host)`, độ mới network/device và feature lịch sử source-time. AIT không đủ để đánh giá ATO thực tế, MFA, GeoIP/impossible travel hoặc hiệu quả online vì thiếu ground truth account-compromise độc lập và native `available_at`. Dòng không annotation không được coi là benign.

EDA B chỉ đọc development. EDA C tính feature từ kết quả B; C5 kiểm độc lập 1.000 scoring units. Holdout không được dùng trong B/C và không được gọi là blind evaluation vì đã từng được xem ở lab cũ.

## Ranh giới pipeline Team 2

Mapping `mappings/ait_lds/auth_log.yaml` và reader `src/absg_data/ingestion/ait_syslog.py` đã chạy qua Team 2 normalize với `purpose=events`, run `{normalization['run_id']}`. Snapshot ingest có {normalized_counts['input_records']:,} auth-log lines, {normalized_counts['accepted_records']:,} accepted, {normalized_counts['rejected_records']:,} rejected ({rejected_fraction:.3%}); mã reject tổng hợp là `missing_required_input`. Run ghi cổng reject tối đa {normalization['gates']['max_rejected_fraction']:.0%}; mọi output và khóa vẫn ở local.

Đây chưa phải luồng nghiên cứu `research`: run `events` không gắn annotation, không chia development/holdout và không thay các cổng split/curate/freeze. EDA B/C trong báo cáo đọc snapshot AIT riêng `{snapshot['snapshot_id']}` từ `ait_eda.pipeline.build` — {snapshot['counts']['development']:,} development events và {snapshot['counts']['holdout']:,} holdout events — không đọc Team 2 normalize snapshot. Các scenario đã từng được xem ở lab nên holdout đó không phải blind evaluation. Raw ZIP, snapshot, HMAC key và cấu hình local không được commit.
\n\n{details}

# Phát hiện

Các phép đo B về volume, novelty, session suy ra và quan hệ giữa biến mô tả hành vi của `auth.log` trong development. Session là cấu trúc suy ra từ ngưỡng bất hoạt, không phải phiên được nguồn xác nhận. Feature C chỉ được giữ cho nghiên cứu hồi cứu theo `source_event_time`; không có `available_at` xác minh để chứng nhận chấm điểm online. Kết quả không ước lượng precision, recall hoặc tỷ lệ báo nhầm của ATO.

# Kết luận

AIT là nguồn thực nghiệm có điều kiện cho hành vi xác thực trên host Linux. Mở rộng sang toàn bộ họ log và tích hợp pipeline Team 2 cần parser, mapping và chứng cứ thời gian/định danh theo từng resource. Quyết định merge thuộc review kiến trúc của team.

# Data Quality Log

Mỗi flag trong JSON tương ứng đúng một dòng dưới đây. Quyết định giữ/đánh dấu không sửa dữ liệu nguồn.

{quality_table}
""",
    )

    write(
        "WORK_SUMMARY.md",
        f"""# Tổng công việc AIT Survey/EDA

## Đã hoàn thành

- Survey, source manifest, resource scope và record semantics.
- EDA A theo 44 mục, có JSON và hình; giữ đúng trạng thái khi AIT không hỗ trợ phép đo.
- Team 2 normalize `events` chạy đủ 8 archive; snapshot có hash, row count và DLQ. B/C dùng snapshot AIT riêng, split theo scenario.
- EDA B trên development ({b_measured} mục measured) và EDA C ({c_measured}/7 measured), gồm C5 replay 1.000 đơn vị.
- Notebook, JSON, hình, báo cáo và test nối với run/snapshot.

## Cổng tích hợp còn mở

- Luồng nghiên cứu Team 2 (`research` split/curate/freeze) chưa hoàn tất; chưa đăng ký annotation/holdout theo các cổng nghiên cứu. Normalize `events` không thay các cổng này.
- Không có nhãn ATO độc lập, native availability time hoặc blind holdout; không báo cáo model/ATO accuracy.
- Log family ngoài auth/audit cần parser và câu hỏi riêng; không ép cùng phép EDA.

Snapshot manifest local: `{snapshot_path.relative_to(ROOT).as_posix()}`; file này được tái tạo từ raw local và không nộp Git.
""",
    )

    submit = [
        ["data/sources/ait_lds.yaml", "Nguồn/release/checksum", "Nộp"],
        ["research/datasets/datasheets/ait_lds.md", "Survey và giới hạn", "Nộp"],
        [
            "research/datasets/ait_lds_*.md",
            "Phạm vi resource và record semantics",
            "Nộp",
        ],
        ["research/protocols/ait_lds.md", "Split, exposure, replay", "Nộp"],
        [
            "research/adapters/ait_lds_auth_log.yaml",
            "Đặc tả adapter",
            "Nộp để review tích hợp",
        ],
        ["research/feature_specs/ait_lds.yaml", "Feature chốt từ B", "Nộp"],
        ["research/feature_dictionaries/ait_lds.md", "Ý nghĩa và giới hạn của bốn feature", "Nộp"],
        [
            "src/ait_eda/*.py",
            "Adapter, B metrics, C features",
            "Nộp/chuyển vào package Team 2",
        ],
        ["notebooks/eda/ait_lds/01–03", "Notebook canonical đã chạy", "Nộp"],
        ["reports/eda/ait_lds/results_*.json", "Kết quả machine-readable", "Nộp"],
        ["reports/eda/ait_lds/figures/<latest>/", "Hình latest run", "Nộp"],
        ["reports/eda/ait_lds/report.md", "Báo cáo A/B/C và Data Quality Log", "Nộp sau review"],
        ["scripts/run_submission.py", "Chạy và validate", "Nộp"],
        [
            "tests/test_*.py",
            "Kiểm parser/lineage/replay",
            "Chuyển test phù hợp sau tích hợp package",
        ],
    ]
    generated = [
        [
            "outputs/pipeline/ait_lds/<snapshot>/",
            "pipeline.build",
            "CSV + manifest",
            "Không",
        ],
        [
            "outputs/private/ait_hmac.key",
            "pipeline.build",
            "Khóa HMAC",
            "Tuyệt đối không",
        ],
        ["notebooks/eda/ait_lds/*.ipynb", "run_submission.py", "Inline output", "Có"],
        [
            "reports/eda/ait_lds/results_*.json",
            "run_submission.py",
            "Kết quả A/B/C",
            "Có",
        ],
        ["reports/eda/ait_lds/figures/<run>/", "run_submission.py", "PNG", "Latest"],
        [
            "reports/eda/ait_lds/*_PROGRESS.md, report.md",
            "write_submission_reports.py",
            "Báo cáo",
            "Có",
        ],
    ]
    write(
        "SUBMISSION_FILES.md",
        "# File nộp Team 2 và file sinh khi chạy\n\n## File đưa vào nhánh đóng góp\n\n"
        + table(["File/nhóm", "Mục tiêu", "Quyết định"], submit)
        + "\n\n## File sinh ra\n\n"
        + table(["Đầu ra", "Lệnh tạo", "Nội dung", "Có nộp?"], generated)
        + "\n\n`mappings/ait_lds/auth_log.yaml` và `src/absg_data/ingestion/ait_syslog.py` là đường normalize Team 2 cho auth log; `src/ait_eda/` tạo snapshot riêng phục vụ phép đo A/B/C hiện tại. Hai đường này có vai trò khác nhau. Research split/curate/freeze vẫn là cổng còn mở. Không nộp `runs/`, raw ZIP/log, `outputs/`, HMAC key, cấu hình local, `.venv`, `tmp` hoặc `legacy/`.\n",
    )

    write(
        "READINESS.md",
        """# Hướng dẫn tái lập

1. Cài môi trường theo `README.md` và `data/README.md`; đặt tám ZIP trong `data/landing/ait_lds/`. Không commit raw ZIP, output hoặc khóa.
2. Chạy Team 2 normalize `events` bằng `mappings/ait_lds/auth_log.yaml`. Đặt `ABSG_INPUT_ROOT`, `ABSG_OUTPUT_ROOT` và khóa HMAC theo `data/README.md`; dùng `--max-rejected-fraction 0.05` cho AIT. Đối soát tỷ lệ DLQ trước khi dùng snapshot.
3. Đặt `$env:AIT_RUN_ID` duy nhất. Chạy lần lượt `python scripts/archive_manifest.py`, `inventory.py`, `profile_events.py`, `extended_time.py`, rồi `verify.py` để tạo và kiểm các đầu vào Survey/EDA A.
4. Tạo snapshot AIT cho B/C bằng `ait_eda.pipeline.build` với run ID mới. Snapshot này là nhánh phân tích riêng, không phải output normalize events của Team 2.
5. Chạy `python scripts/run_submission.py --team2-root . --stages ABC --run-id <run_id>`.
6. Chạy `python scripts/write_submission_reports.py` để cập nhật report/progress, rồi `python -m unittest discover -s tests`.

`source/` được tạo tự động khi chạy notebook để ghim hash input. Nếu cần tái sinh cấu trúc notebook, chạy `python scripts/prepare_submission_notebooks.py` trước bước 5.
""",
    )


if __name__ == "__main__":
    main()
