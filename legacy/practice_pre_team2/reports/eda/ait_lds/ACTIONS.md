# Hành động, mục đích và bằng chứng

| Nhóm checklist | Hành động hiện hành | Mục đích | Bằng chứng / giới hạn |
| --- | --- | --- | --- |
| G/F/S | Chuẩn hóa README, manifest, datasheet, scope và semantics | Người ngoài hiểu nguồn và bộ file nộp | `data/sources`, `research/datasets`; claim nguồn tách số đo |
| A/D | Chạy EDA A 44 mục và EDA B trên development snapshot | Đo đúng phạm vi thay vì sao chép RBA/LANL | A còn 31 not measured toàn corpus; B 18 measured, 5 not applicable |
| P | Viết adapter, HMAC, split, snapshot và integrity checks | Tạo đầu vào hành vi tái lập | `ait-auth-v3`; adapter chưa được tích hợp pipeline Team 2 |
| C | Chốt bốn feature từ B và replay độc lập | Kiểm feature theo strict-prior cutoff | 7/7 C measured; C5 1.000 units, 0 mismatch; không chứng nhận online |
| T | Thêm test parser, window, cold-start, artifact và lineage | Chặn regression logic và bằng chứng | 29 test đạt; ruff check đạt |
| R | Tách canonical/legacy, sinh progress/report/submission manifest | Bộ nộp dễ đọc, không lẫn lab/Toan/run cũ | `legacy/` không nộp; chỉ giữ latest run ở canonical |

File cần nộp và file sinh ra khi chạy được phân biệt tại
[SUBMISSION_FILES.md](SUBMISSION_FILES.md). Không nộp raw ZIP/log, `outputs/`,
HMAC key, cấu hình local hoặc nội dung `legacy/`.
