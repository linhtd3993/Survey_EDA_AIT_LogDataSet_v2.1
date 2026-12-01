# Tổng công việc hoàn thành và phần còn mở

## Mục tiêu sau yêu cầu

Hoàn thiện EDA theo ngữ nghĩa AIT, giải thích khả năng dùng từng nhóm feature cho HKDN, chuẩn bị các file cần nộp và công bố tiến độ riêng A/B/C. Bảng dưới lấy trực tiếp từ JSON, không tính tỷ lệ hoàn thành dựa trên số cell.

| Phần | Run | Số mục | Trạng thái | Số hình |
| --- | --- | --- | --- | --- |
| A | ait_lds-A-20261201T153517Z-6b99a8107920 | 44 | {'pass': 6, 'not_measured': 31, 'not_applicable': 5, 'deviation': 2} | 4 |
| B | ait_lds-B-20261201T153535Z-5d23dea9f68c | 23 | {'not_measured': 23} | 0 |
| C | ait_lds-C-20261201T153537Z-fa9c1ab5e901 | 7 | {'not_measured': 7} | 0 |

## Công việc đã hoàn thành

- Thay notebook 01 hai cell bằng notebook từng mục A1.1–A9. Phép đo ghi bảng/hình/JSON ngay tại ô đo và kết thúc bằng Run.finish() thật.
- Đo mới 228 file, 295,943 dòng audit/auth trên tám scenario: UTF-8, trường, thiếu và vắng theo cấu trúc, dạng record, định danh tổng hợp, IP, dòng trùng, timestamp, tie, thứ tự và daily coverage. Không đọc nhãn để profiling.
- Tạo bốn PNG chất lượng A và nhúng vào notebook. Bảng hình dùng chung số tổng hợp đã lưu.
- Notebook 02 xử lý đủ 23 mục B, giải thích vì sao chưa đo và dữ liệu cần bổ sung; B8 có ma trận ứng viên và giải thích thay thế vô hại.
- Notebook 03 xử lý đủ 7 mục C, đánh giá lý do giữ/chặn/loại ứng viên. Thêm spec prototype, code history với cutoff/available_at nghiêm ngặt và test synthetic cho future/tie/late arrival/namespace.
- Thêm protocol, hướng dẫn chạy ba notebook, progress riêng, inventory bộ nộp, Data Quality Log và báo cáo tổng này.
- CLI build_results_a giờ thực thi notebook gốc, không tạo riêng một JSON ngoài notebook.

## Giới hạn thực chất

**Chưa hoàn thành EDA B/C thực nghiệm theo Team 2.** Cả 23 mục B và 7 mục C chưa có population development đủ điều kiện. Việc có notebook và JSON hợp schema không chứng nhận B/C đã đo. Mapping, holdout, publish snapshot, audit và preregistration AIT còn thiếu. Test feature chỉ là fixture, không là C5 trên dữ liệu thật. Không có model metric.

**EDA A còn 31 mục not_measured ở mức toàn nguồn.** Một số mục này nay có bằng chứng tập con audit/auth. Cần parser theo các resource còn lại; không dùng số tổng hợp audit để thay các loại log khác.

## Công việc tiếp theo theo phụ thuộc

1. Chọn một resource xác thực có thể mapping đúng ngữ nghĩa; audit cần rule actor/target theo record type. Kết quả sơ bộ auth chỉ có ít dòng chứa token Accepted/Failed; không coi toàn bộ session/PAM là login attempt.
2. Hoàn thiện cache và schema của resource được chọn; ghi exposure từ lab cũ đã xem toàn corpus trong thiết kế đánh giá.
3. Đăng ký holdout/protocol phù hợp câu hỏi, kiểm A3.6; không tự tạo tập âm tính/ca ATO từ dòng không nhãn.
4. Viết mapping, fixture expected output, privacy và ingest/split/publish/audit theo Team 2.
5. Đo B từ snapshot development, chốt feature spec từ phát hiện B; tích hợp code feature vào pipeline rồi đo C và replay C5 trên đơn vị thật.

## Checklist liên quan

Đã bổ sung bằng chứng cho F4–F9, A5/A7/A8, D1–D7, T1–T4 và R2–R3 trong phạm vi nêu trên. G2/P1–P6/B1/C1–C3 chưa đạt. F10/R4 mới có draft để reviewer đọc; chưa mở PR.

Đọc [A_PROGRESS.md](A_PROGRESS.md), [B_PROGRESS.md](B_PROGRESS.md), [C_PROGRESS.md](C_PROGRESS.md), [SUBMISSION_FILES.md](SUBMISSION_FILES.md) và [QUALITY_LOG.md](QUALITY_LOG.md).
