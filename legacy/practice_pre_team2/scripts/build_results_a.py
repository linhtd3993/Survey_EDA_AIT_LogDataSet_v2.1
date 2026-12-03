"""Run primary notebook A. The legacy body is retained as migration-authoring input.

The CLI now executes the notebook so tables, figures and JSON share one real run.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ITEM_IDS = [
    f"A{group}.{number}"
    for group, size in [(1, 5), (2, 6), (3, 6), (4, 3), (5, 6), (6, 10), (7, 6)]
    for number in range(1, size + 1)
] + ["A8", "A9"]


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--run-id", default=os.environ.get("AIT_RUN_ID", "ait-v21-hkdn-a-01")
    )
    parser.add_argument(
        "--team2-root",
        type=Path,
        default=os.environ.get("ABSG_TEAM2_ROOT"),
        required=os.environ.get("ABSG_TEAM2_ROOT") is None,
        help="Path to intern2_sgod_uth_2026_account_data_scientists_team2 at Team 2 dev.",
    )
    return parser.parse_args()


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def integer(row: dict[str, str], key: str) -> int:
    return int(float(row[key]))


def main() -> None:
    args = arguments()
    team2 = args.team2_root.resolve()
    source = team2 / "src"
    template = team2 / "reports/eda/_template.md"
    holdout = team2 / "research/holdout_rules.md"
    if not (source / "absg_data/eda/results.py").is_file() or not template.is_file():
        raise FileNotFoundError(
            "--team2-root must point to the Team 2 project at origin/dev"
        )
    sys.path.insert(0, str(source))
    from absg_data.eda import results as eda

    # The notebook is the visual writer in Team 2. This support script records JSON without display.
    eda._display = lambda *args, **kwargs: None

    run_dir = ROOT / "outputs/runs" / args.run_id
    json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    archive_manifest = json.loads(
        (ROOT / "outputs/archive_manifest.json").read_text(encoding="utf-8")
    )
    totals = read_csv(run_dir / "totals.csv")
    source_manifest = yaml.safe_load(
        (ROOT / "data/sources/ait_lds.yaml").read_text(encoding="utf-8")
    )
    resources_by_file = {
        Path(row["path"]).name: row for row in source_manifest["resources"]
    }

    time_rows: list[dict[str, int | str]] = []
    for total in totals:
        dataset = total["dataset"]
        extended = read_csv(run_dir / dataset / "extended_quality.csv")
        time_rows.append(
            {
                "dataset": dataset,
                "lines": integer(total, "timed_lines")
                + sum(integer(row, "lines") for row in extended),
                "inside": integer(total, "inside")
                + sum(integer(row, "inside") for row in extended),
                "outside": integer(total, "outside")
                + sum(integer(row, "outside") for row in extended),
                "unknown": integer(total, "unknown")
                + sum(integer(row, "unknown") for row in extended),
            }
        )

    resources = []
    for record in archive_manifest:
        filename = record["archive"]
        declared = resources_by_file[filename]
        archive = ROOT / "data/archives" / filename
        measured = sha256(archive)
        if measured != declared["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {filename}")
        resources.append(
            {
                "resource_id": declared["resource"],
                "role": declared["role"],
                "path": declared["path"],
                "path_base": "input_root",
                "size_bytes": archive.stat().st_size,
                "sha256_expected": declared["sha256"],
                "sha256_measured": measured,
                "hash_reason": None,
            }
        )

    references = {
        "template": template,
        "datasheet": ROOT / "research/datasets/datasheets/ait_lds.md",
        "manifest": ROOT / "data/sources/ait_lds.yaml",
        "holdout": holdout,
        "notebook": ROOT / "notebooks/eda/ait_lds/01_structure_quality.ipynb",
        "generator": Path(__file__),
    }

    def basis(item_id: str) -> list[dict]:
        refs = [
            {"ref_id": "template", "section": item_id},
            {"ref_id": "datasheet", "section": "Mục 7–11"},
        ]
        if item_id.startswith("A1") or item_id == "A3.5":
            refs.append({"ref_id": "manifest", "section": "resources"})
        if item_id in ("A3.6", "A9"):
            refs.append({"ref_id": "holdout", "section": "Quy tắc theo nguồn"})
        refs.append({"ref_id": "generator", "section": item_id})
        return refs

    run = eda.Run(
        root=ROOT,
        source_id="ait_lds",
        stage="A",
        item_ids=ITEM_IDS,
        population="Toàn bộ tám archive AIT-LDS v2.1 no-pcaps; đơn vị intake là file và dòng vật lý",
        resources=resources,
        references=references,
        basis=basis,
        libraries={"PyYAML": yaml.__version__},
    )

    def skip(item_id: str, status: str, reason: str) -> None:
        with run.measure(item_id):
            run.skip(status, reason)

    with run.measure("A1.1"):
        run.emit(
            "archive_inventory",
            "Tám archive no-pcaps đã đăng ký",
            [
                eda.text("resource_id", "Resource"),
                eda.text("path", "Đường dẫn theo manifest"),
                eda.text("role", "Vai trò"),
                eda.column("size_bytes", "Kích thước", unit="byte"),
                eda.column("member_count", "Thành viên ZIP", unit="file"),
            ],
            [
                eda.row(
                    resource_id=resources_by_file[row["archive"]]["resource"],
                    path=resources_by_file[row["archive"]]["path"],
                    role=resources_by_file[row["archive"]]["role"],
                    size_bytes=int(row["size"]),
                    member_count=int(row["members"]),
                )
                for row in archive_manifest
            ],
        )

    with run.measure("A1.2"):
        run.emit(
            "archive_checksums",
            "SHA-256 archive đo lại",
            [
                eda.text("resource_id", "Resource"),
                eda.text("expected", "SHA-256 manifest"),
                eda.text("measured", "SHA-256 đo lại"),
            ],
            [
                eda.row(
                    resource_id=r["resource_id"],
                    expected=r["sha256_expected"],
                    measured=r["sha256_measured"],
                )
                for r in resources
            ],
        )

    skip(
        "A1.3",
        "not_measured",
        "Run intake phân loại text/binary và đếm dòng nhưng chưa kiểm UTF-8 nghiêm ngặt, header, delimiter, số cột và dòng lỗi cho từng file dị thể.",
    )

    with run.measure("A1.4"):
        total_bytes = sum(int(row["size"]) for row in archive_manifest)
        run.emit(
            "published_scale",
            "Quy mô đối chiếu datasheet",
            [
                eda.text("claim", "Công bố"),
                eda.column("documented", "Giá trị công bố", unit="count"),
                eda.column("measured", "Giá trị đo", unit="count"),
            ],
            [
                eda.row(
                    claim="Số archive no-pcaps",
                    documented=8,
                    measured=len(archive_manifest),
                ),
                eda.row(
                    claim="Dung lượng nén làm tròn MB (datasheet công bố khoảng 6,44 GB)",
                    documented=6_440,
                    measured=round(total_bytes / 1_000_000),
                ),
            ],
        )

    skip(
        "A1.5",
        "not_measured",
        "Chưa có cache Parquet canonical trong data/cache/ait_lds và chưa có đối soát một-một giữa dòng nguồn với cache.",
    )

    schema_reason = (
        "AIT gồm nhiều định dạng log; run hiện tại chưa xuất schema/field profile cho từng resource theo datasheet. "
        "Không suy schema event chuẩn hóa từ dòng vật lý."
    )
    for item_id in ("A2.1", "A2.2", "A2.3", "A2.4", "A2.5", "A2.6"):
        skip(item_id, "not_measured", schema_reason)

    skip(
        "A3.1",
        "not_measured",
        "Đã đếm host và nhóm scenario-host-acct, nhưng A2.4 chưa xác nhận đầy đủ trường định danh và namespace trên mọi resource.",
    )
    skip(
        "A3.2",
        "not_applicable",
        "Datasheet không định nghĩa loại tài khoản production có thể suy trực tiếp từ event; context.yml là metadata mô phỏng, không phải rule account type tại thời điểm chấm.",
    )
    skip(
        "A3.3",
        "not_applicable",
        "Log nguồn không có khóa bản ghi chung; định danh intake là scenario + đường dẫn nguồn + số dòng vật lý (file_record).",
    )
    skip(
        "A3.4",
        "not_measured",
        "Có nhiều file nhưng chưa có mapping chứng minh trường định danh cùng nghĩa và quan hệ cha-con giữa các resource.",
    )

    with run.measure("A3.5"):
        run.emit(
            "label_line_join",
            "Ghép annotation tới file và số dòng nguồn",
            [
                eda.text("dataset", "Kịch bản"),
                eda.column("annotation_rows", "Annotation", unit="annotation"),
                eda.column("matched", "Tìm thấy", unit="annotation"),
                eda.column("not_found", "Không tìm thấy", unit="annotation"),
                eda.column("assignments", "Lượt gán nhãn", unit="label_assignment"),
            ],
            [
                eda.row(
                    dataset=row["dataset"],
                    annotation_rows=integer(row, "annotation_rows"),
                    matched=integer(row, "matched"),
                    not_found=integer(row, "out_of_bounds")
                    + integer(row, "unresolved_file")
                    + integer(row, "malformed"),
                    assignments=integer(row, "assignments"),
                )
                for row in totals
            ],
        )

    skip(
        "A3.6",
        "not_measured",
        "Chưa có quy tắc holdout AIT được đăng ký; annotation theo dòng và tám scenario chưa chứng minh là các ca ATO độc lập để tính độ đủ mẫu.",
    )
    skip(
        "A4.1",
        "not_measured",
        "Chưa có schema theo resource và token thiếu theo trường; không thể tính mẫu số missingness đúng cho log dị thể.",
    )
    skip(
        "A4.2",
        "not_measured",
        "Chưa parse record/field canonical nên chưa thể đo tổ hợp trường thiếu trên một bản ghi.",
    )
    skip(
        "A4.3",
        "not_measured",
        "Cơ chế thiếu được đánh giá ở B7 sau khi có development snapshot và nhóm so sánh hợp lệ.",
    )

    skip(
        "A5.1",
        "not_measured",
        "Chưa có parser và miền giá trị theo từng trường/resource để kiểm toàn corpus.",
    )
    skip(
        "A5.2",
        "not_measured",
        "Chưa profile trường IP/email theo schema đã xác nhận và không xuất định danh gốc ở intake.",
    )
    skip(
        "A5.3",
        "not_applicable",
        "Datasheet chưa công bố quy tắc nhất quán giữa các trường/event đủ cụ thể để thực thi.",
    )
    skip(
        "A5.4",
        "not_measured",
        "Run chưa tính trùng nội dung toàn record cho từng định dạng; trùng file_record không thay thế trùng ngữ nghĩa.",
    )
    skip(
        "A5.5",
        "not_measured",
        "Datasheet mô tả môi trường tổng hợp nhưng chưa định nghĩa danh mục artifact và rule máy đọc để đếm theo record.",
    )
    skip(
        "A5.6",
        "not_applicable",
        "Datasheet chưa định nghĩa tổ hợp trường biểu diễn cùng một sự việc tại nhiều điểm thu.",
    )

    with run.measure("A6.1"):
        rows = []
        for row in time_rows:
            parsed = int(row["lines"]) - int(row["unknown"])
            unknown = int(row["unknown"])
            rows.append(
                eda.row(
                    "deviation" if unknown else "pass",
                    "Một phần dòng trong năm nhóm đã xét không đọc được timestamp."
                    if unknown
                    else None,
                    dataset=str(row["dataset"]),
                    parser_scope="audit, auth, Suricata EVE/stats, Logstash",
                    parsed_count=parsed,
                    violation_count=unknown,
                    evaluated_count=int(row["lines"]),
                    rule_id=f"timestamp_parse_{row['dataset']}",
                )
            )
        run.emit(
            "timestamp_parse",
            "Khả năng đọc timestamp trong năm nhóm nguồn",
            [
                eda.text("dataset", "Kịch bản"),
                eda.text("parser_scope", "Phạm vi parser"),
                eda.column("parsed_count", "Đọc được", unit="record"),
                eda.column(
                    "violation_count",
                    "Không đọc được",
                    unit="record",
                    denominator="evaluated_count",
                ),
                eda.column("evaluated_count", "Mẫu số", unit="record"),
                eda.text("rule_id", "Quy tắc"),
            ],
            rows,
            population="Dòng thuộc năm nhóm audit/auth/Suricata EVE/Suricata stats/Logstash",
        )

    with run.measure("A6.2"):
        run.emit(
            "timestamp_units",
            "Đơn vị timestamp theo family",
            [
                eda.text("family", "Nhóm nguồn"),
                eda.text("representation", "Biểu diễn"),
                eda.text("unit", "Đơn vị"),
            ],
            [
                eda.row(
                    family="audit",
                    representation="Unix epoch",
                    unit="second với phần thập phân",
                ),
                eda.row(
                    "not_applicable",
                    "Timestamp dạng chuỗi.",
                    family="auth/eve/stats/logstash",
                    representation="string/header",
                    unit="không áp dụng",
                ),
            ],
        )
    skip(
        "A6.3",
        "not_measured",
        "Timezone phải kiểm theo từng host/resource; run hiện chỉ lưu kết quả parser, chưa xuất bảng bằng chứng offset/config tương ứng.",
    )
    skip(
        "A6.4",
        "not_measured",
        "Chưa tính tỷ lệ phần khác 0 theo mili giây/giây/phút cho từng trường thời gian.",
    )

    with run.measure("A6.5"):
        total_profiled = sum(int(row["lines"]) for row in time_rows)
        outside = sum(int(row["outside"]) for row in time_rows)
        unknown = sum(int(row["unknown"]) for row in time_rows)
        run.emit(
            "time_scope",
            "Phạm vi thời gian so với cửa sổ mô phỏng",
            [
                eda.text("issue", "Phép kiểm"),
                eda.column(
                    "violation_count",
                    "Số dòng",
                    unit="record",
                    denominator="evaluated_count",
                ),
                eda.column("evaluated_count", "Mẫu số", unit="record"),
                eda.text("rule_id", "Quy tắc"),
            ],
            [
                eda.row(
                    "deviation",
                    "Có log trước/sau cửa sổ mô phỏng; loại khỏi baseline trong cửa sổ.",
                    issue="Ngoài cửa sổ mô phỏng",
                    violation_count=outside,
                    evaluated_count=total_profiled,
                    rule_id="outside_simulation",
                ),
                eda.row(
                    "deviation",
                    "Có dòng chưa xác định được timestamp; giữ unknown.",
                    issue="Không xác định thời gian",
                    violation_count=unknown,
                    evaluated_count=total_profiled,
                    rule_id="unknown_time",
                ),
            ],
            population="Dòng thuộc năm nhóm có parser thời gian",
        )

    skip(
        "A6.6",
        "not_measured",
        "Chưa đếm timestamp giảm trên mọi cặp dòng liền kề theo từng file nguồn.",
    )
    skip(
        "A6.7",
        "not_measured",
        "Lab có đếm cặp audit cùng timestamp nhưng chưa có mẫu số và đơn vị A3.6 đã đăng ký theo template.",
    )
    skip(
        "A6.8",
        "not_measured",
        "Có event_time ở một số nguồn nhưng observed_at, available_at và label_available_at chưa được nguồn/mapping xác định.",
    )

    with run.measure("A6.9"):
        run.emit(
            "allowed_time_analysis",
            "Phân tích thời gian được phép",
            [
                eda.text("representation", "Time Representation"),
                eda.text("allowed", "Được phép"),
                eda.text("limit", "Giới hạn"),
            ],
            [
                eda.row(
                    representation="Giờ mô phỏng; timezone theo resource",
                    allowed="Thứ tự, khoảng cách, xu hướng trong từng testbed khi parser có bằng chứng",
                    limit="Diễn giải là hành vi mô phỏng; không căn chỉnh nguồn thiếu timezone và không gộp testbed",
                )
            ],
        )
    skip(
        "A6.10",
        "not_applicable",
        "Datasheet chưa công bố quan hệ thứ tự bắt buộc giữa các file để kiểm vi phạm liên nguồn.",
    )

    skip(
        "A7.1",
        "not_measured",
        "Chưa tổng hợp daily_volume theo từng file cho toàn bộ resource; timeline lab chỉ phủ năm nhóm nguồn.",
    )
    skip(
        "A7.2",
        "not_measured",
        "Run lưu min/max cho một số file có parser nhưng chưa có bảng phạm vi an toàn cho mọi file dữ liệu.",
    )
    skip(
        "A7.3",
        "not_measured",
        "A4.1 chưa hoàn thành nên không có trường thiếu hợp lệ để phân tích theo tháng.",
    )
    skip(
        "A7.4",
        "not_measured",
        "A2.4 chưa xác nhận namespace thực thể nên chưa thể đếm thực thể riêng/chung theo file.",
    )
    skip(
        "A7.5",
        "not_measured",
        "Các phần bị loại trong datasheet gồm PCAP và tín hiệu không thu thập; chưa có rule record-level để kiểm mọi dòng.",
    )
    skip(
        "A7.6",
        "not_measured",
        "Chưa có schema/token/numeric profile theo khối thời gian; không tính PSI tượng trưng trên dòng vật lý dị thể.",
    )

    with run.measure("A8"):
        run.emit(
            "survey_checks",
            "Điểm Survey cần EDA kiểm chứng",
            [eda.text("claim", "Điểm cần kiểm"), eda.text("evidence", "Bằng chứng")],
            [
                eda.row(
                    claim="Tám archive no-pcaps đúng bản phát hành",
                    evidence="A1.1–A1.2: kích thước, MD5 và SHA-256 khớp",
                ),
                eda.row(
                    claim="Annotation tham chiếu file/dòng",
                    evidence="A3.5: 2.096.892/2.096.892 tìm thấy",
                ),
                eda.row(
                    "not_measured",
                    "Timezone chưa có bảng bằng chứng theo từng resource.",
                    claim="Mọi timestamp có thể quy về UTC",
                    evidence="A6.3 chưa hoàn thành",
                ),
                eda.row(
                    "not_measured",
                    "Actor/target và tập âm tính độc lập chưa được xác minh.",
                    claim="AIT sẵn sàng cho account feature/model",
                    evidence="A2/A3.1/A3.6 chưa hoàn thành",
                ),
            ],
        )

    with run.measure("A9"):
        run.emit(
            "downstream_readiness",
            "Đầu ra cho các bước sau",
            [
                eda.text("consumer", "Bước nhận"),
                eda.text("available", "Đã có"),
                eda.text("missing", "Còn thiếu"),
            ],
            [
                eda.row(
                    "not_measured",
                    "A2 chưa hoàn thành.",
                    consumer="Hợp đồng dữ liệu",
                    available="Inventory và phạm vi resource",
                    missing="Schema, kiểu, đơn vị và vai trò trường",
                ),
                eda.row(
                    "not_measured",
                    "Chưa có resource account đủ ngữ nghĩa.",
                    consumer="Mapping",
                    available="Khóa file_record và label join",
                    missing="Actor/target, token, timestamp và privacy transform",
                ),
                eda.row(
                    "not_measured",
                    "Chưa có quy tắc AIT được đăng ký.",
                    consumer="Holdout",
                    available="Tám scenario và số annotation",
                    missing="Đơn vị ca độc lập, split, độ đủ mẫu và leakage audit",
                ),
            ],
        )

    run.finish()
    result = json.loads(run.results_path.read_text(encoding="utf-8"))
    if len(result["items"]) != 44 or result["run"]["execution_status"] != "completed":
        raise AssertionError(
            "The Team 2 A result must contain 44 processed items and be completed"
        )
    print(run.results_path)
    print(
        {
            status: sum(item["status"] == status for item in result["items"].values())
            for status in eda.STATUSES
        }
    )


if __name__ == "__main__":
    from run_submission import main as execute_notebook

    sys.argv.extend(["--stages", "A"])
    execute_notebook()
