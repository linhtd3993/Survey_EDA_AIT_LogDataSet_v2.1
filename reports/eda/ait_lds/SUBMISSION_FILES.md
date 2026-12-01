# Danh mục bộ file chuẩn bị nộp

Bộ hồ sơ hiện review được; chưa đủ điều kiện tuyên bố B/C hoàn tất. Chỉ chuyển các file AIT cần thiết sang nhánh từ dev khi được nộp, không merge toàn lab.

| File/nhóm file | Mục tiêu | Đầu vào | Trạng thái / đầu ra |
| --- | --- | --- | --- |
| data/sources/ait_lds.yaml | Khai báo release, tám ZIP, checksum và assessment | Nguồn công bố + fingerprint | Có; cần kiểm schema trong nhánh Team 2 |
| research/datasets/datasheets/ait_lds.md | Survey ngữ nghĩa, nhãn, giới hạn, mức phù hợp | Nguồn tham khảo + đối chiếu A | Có; giữ claim/source tách số đo |
| notebooks/eda/ait_lds/01_structure_quality.ipynb | EDA A từng mục, bảng/hình/diễn giải | ZIP + full intake local | Đã chạy; còn 31 mục chưa đo toàn nguồn |
| notebooks/eda/ait_lds/02_behavior.ipynb | Đánh giá từng trục hành vi và lý do chặn | A + Survey + protocol draft | Đã chạy đánh giá cổng; B thực nghiệm chưa đạt |
| notebooks/eda/ait_lds/03_features.ipynb | Đánh giá khả năng tạo/chuyển feature | A + Survey + spec prototype | Đã chạy đánh giá cổng; C thực nghiệm chưa đạt |
| reports/eda/ait_lds/results_a.json, results_b.json, results_c.json | Kết quả schema Team 2 | Notebook cùng run | Commit aggregate; không gọi B/C là measured |
| reports/eda/ait_lds/intake_quality.json | Bằng chứng audit/auth chi tiết và an toàn | Toàn bộ file audit/auth | Commit aggregate; không có account/IP/raw line |
| reports/eda/ait_lds/figures/<A_run>/*.png | Hình từ các bảng A | Kết quả đo trong notebook | Commit bốn PNG; không có biểu đồ B/C giả |
| reports/eda/ait_lds/report.md, QUALITY_LOG.md | Kết luận khoa học và quyết định xử lý | JSON A/B/C | Đã cập nhật cùng run |
| reports/eda/ait_lds/A_PROGRESS.md, B_PROGRESS.md, C_PROGRESS.md | Tiến độ riêng từng phần | JSON A/B/C | Tài liệu hỗ trợ reviewer |
| reports/eda/ait_lds/WORK_SUMMARY.md, SUBMISSION_FILES.md | Tổng hành động và inventory mục tiêu/input/output | Checklist + trạng thái thật | Có |
| research/protocols/ait_lds.md | Câu hỏi, cổng, exposure, giới hạn | Survey + workflow | Draft chưa có split/snapshot để thực nghiệm |
| research/feature_specs/ait_lds.yaml | Công thức, grain, cutoff, missing và ứng viên bị loại | Giả thuyết từ A; chưa có B thật | Prototype; không phải spec model cuối |
| src/ait_eda/intake.py, features.py | Reader tổng hợp và prototype feature | ZIP / mapped fixture | Code cần đi cùng notebook |
| scripts/run_submission.py, build_results_a.py | Chạy sạch và validate | Checkout Team 2 + data local | Hướng dẫn tại READINESS.md |
| tests/test_ait_analysis.py, test_results_a.py, test_submission_artifacts.py | Parser/time/feature contract và lineage/artifact | Fixture tổng hợp + aggregate đã lưu | Chạy unittest; không thay test integration Team 2 |
| mappings/ait_lds/*, snapshot, preregistration | Đầu vào thực nghiệm B/C | Cần resource/semantics/split được kiểm | Chưa có; không nộp placeholder mapping |

Không nộp ZIP, raw log, cache, HMAC key, outputs/runs local hoặc reference lab khác. Báo cáo DOCX và notebook toan cũ là tài liệu tham khảo, không thay notebook canonical mới.
