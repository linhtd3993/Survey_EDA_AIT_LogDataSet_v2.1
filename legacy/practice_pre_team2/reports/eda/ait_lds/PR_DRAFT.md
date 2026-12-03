# Draft hồ sơ review AIT — chưa mở PR

Contribution chuẩn bị Survey/EDA AIT-LDS v2.1. Notebook A được tổ chức theo 44 mục và bổ sung phép đo toàn bộ audit/auth, bảng/hình/JSON có cùng run. Notebook B/C công bố đánh giá khả năng thực hiện từng trục và lý do feature chưa đủ điều kiện. Xem WORK_SUMMARY.md và SUBMISSION_FILES.md để chọn file chuyển sang nhánh từ dev.

## Đã kiểm

Chạy sạch ba notebook bằng scripts/run_submission.py, validator schema/requirements/output Team 2, unit test lab + parser + prototype + kiểm chéo artifact. Log kiểm chứng nằm trong VERIFICATION.md sau khi chạy các lệnh.

## Chưa hoàn thành

- 31 mục A chưa đo đủ toàn corpus; cache/parser và holdout còn thiếu.
- B/C thực nghiệm: chưa có mapping AIT, snapshot development publish/audit và preregistration hợp lệ.
- Prototype feature chưa tích hợp scorer; chưa có C5 trên dữ liệu thật.
- Input layout Practice cần tích hợp vào landing/cache của Team 2; chưa có integration run trong repo nhóm.

## Privacy và contract

Chỉ commit aggregate, loại record/token phân loại an toàn và PNG. Không commit account/IP gốc, raw, ZIP, cache, key hoặc nội dung dòng log. Chưa sửa contract hoặc utility chung của Team 2. Chưa đưa nhãn/lịch tấn công vào prototype predictor.

Đây là draft giúp review công việc và khoảng trống; không mô tả B/C là measured hoặc contribution đã được nhóm duyệt.
