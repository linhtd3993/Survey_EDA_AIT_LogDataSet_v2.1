# File nộp Team 2 và file sinh khi chạy

## File đưa vào nhánh đóng góp

| File/nhóm | Mục tiêu | Quyết định |
| --- | --- | --- |
| data/sources/ait_lds.yaml | Nguồn/release/checksum | Nộp |
| research/datasets/datasheets/ait_lds.md | Survey và giới hạn | Nộp |
| research/datasets/ait_lds_*.md | Phạm vi resource và record semantics | Nộp |
| research/protocols/ait_lds.md | Split, exposure, replay | Nộp |
| research/adapters/ait_lds_auth_log.yaml | Đặc tả adapter | Nộp để review tích hợp |
| research/feature_specs/ait_lds.yaml | Feature chốt từ B | Nộp |
| research/feature_dictionaries/ait_lds.md | Ý nghĩa và giới hạn của bốn feature | Nộp |
| src/ait_eda/*.py | Adapter, B metrics, C features | Nộp/chuyển vào package Team 2 |
| notebooks/eda/ait_lds/01–03 | Notebook canonical đã chạy | Nộp |
| reports/eda/ait_lds/results_*.json | Kết quả machine-readable | Nộp |
| reports/eda/ait_lds/figures/<latest>/ | Hình latest run | Nộp |
| reports/eda/ait_lds/report.md | Báo cáo A/B/C và Data Quality Log | Nộp sau review |
| scripts/run_submission.py | Chạy và validate | Nộp |
| tests/test_*.py | Kiểm parser/lineage/replay | Chuyển test phù hợp sau tích hợp package |

## File sinh ra

| Đầu ra | Lệnh tạo | Nội dung | Có nộp? |
| --- | --- | --- | --- |
| outputs/pipeline/ait_lds/<snapshot>/ | pipeline.build | CSV + manifest | Không |
| outputs/private/ait_hmac.key | pipeline.build | Khóa HMAC | Tuyệt đối không |
| notebooks/eda/ait_lds/*.ipynb | run_submission.py | Inline output | Có |
| reports/eda/ait_lds/results_*.json | run_submission.py | Kết quả A/B/C | Có |
| reports/eda/ait_lds/figures/<run>/ | run_submission.py | PNG | Latest |
| reports/eda/ait_lds/*_PROGRESS.md, report.md | write_submission_reports.py | Báo cáo | Có |

`research/adapters/ait_lds_auth_log.yaml` là tài liệu review, chưa phải mapping Team 2. `src/ait_eda/` và runner cần tích hợp vào package Team 2 trước khi nộp như code chính thức. B/C JSON và hình hiện có là kết quả practice, cần chạy lại sau snapshot pipeline Team 2. Không nộp `runs/`, các file `*_PROGRESS.md`, `ACTIONS.md`, `PR_DRAFT.md`, `READINESS.md`, `SUBMISSION_FILES.md`, `VERIFICATION.md`, `WORK_SUMMARY.md`, `QUALITY_LOG.md`, `intake_quality.json`, raw ZIP/log, `outputs/`, HMAC key, `configs/local_paths.json`, `.venv`, `tmp` hoặc `legacy/`.
