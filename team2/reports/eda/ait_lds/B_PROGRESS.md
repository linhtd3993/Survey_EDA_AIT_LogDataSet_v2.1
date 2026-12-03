# Tiến độ EDA B

Đo hành vi trên development snapshot đã publish; không đọc holdout hoặc annotation.

Run: `ait_lds-B-20261203T155545Z-8ce510ba6d88`. Snapshot: `ait-lds-eda-linh-20261203`. Protocol: `protocol`.

| Mục | Câu hỏi | Trạng thái | Số bảng | Lý do / bằng chứng |
| --- | --- | --- | --- | --- |
| B1.1 | Khối lượng | measured | 1 | Xem bảng và population |
| B1.2 | Mức tập trung | measured | 1 | Xem bảng và population |
| B1.3 | Độ dài lịch sử | measured | 1 | Xem bảng và population |
| B1.4 | Đột biến và điểm thay đổi | not_applicable | 1 | Mỗi scenario AIT chỉ dài ~4–6 ngày nên không đủ cửa sổ 7 ngày trước và 7 ngày sau theo quy tắc B1.4. |
| B1.5 | Ngoại lai | measured | 1 | Xem bảng và population |
| B2 | Quan hệ thực thể | measured | 1 | Xem bảng và population |
| B3.1 | Dựng phiên | measured | 1 | Xem bảng và population |
| B3.2 | Chuyển tiếp | measured | 1 | Xem bảng và population |
| B3.3 | Chuyển tiếp hiếm | measured | 1 | Xem bảng và population |
| B3.4 | Yêu cầu, quyết định, kết quả | not_applicable | 1 | auth.log không có chuỗi gateway requested -> decided -> completed/denied; các giá trị stage chỉ phản ánh syslog lifecycle. |
| B4 | Nhóm đồng cấp | not_applicable | 0 | Nguồn AIT auth.log không có thuộc tính vai trò hoặc phòng ban được xác minh tại thời điểm sự kiện. |
| B5.1 | Ổn định giữa hai cửa sổ | measured | 1 | Xem bảng và population |
| B5.2 | Khởi động lạnh | measured | 1 | Xem bảng và population |
| B5.3 | Ổn định giữa các phân đoạn | measured | 1 | Xem bảng và population |
| B6.1 | Số – số | measured | 1 | Xem bảng và population |
| B6.2 | Phân loại – phân loại | measured | 1 | Xem bảng và population |
| B6.3 | Đồ thị thực thể | measured | 1 | Xem bảng và population |
| B6.4 | Ghép đa nguồn | not_applicable | 0 | Snapshot hiện hành chỉ chuẩn hóa một nguồn auth.log; không nối đa nguồn khi thiếu khóa định danh xuyên nguồn. |
| B6.5 | Độ bền của quan hệ | measured | 1 | Xem bảng và population |
| B6.6 | Quan hệ phải có theo tài liệu | not_applicable | 0 | Datasheet AIT không quy định cặp trường có quan hệ hàm bắt buộc ở cấp auth.log như ASN-Country của RBA. |
| B7 | Cơ chế thiếu | measured | 1 | Xem bảng và population |
| B8 | Ứng viên pattern và feature | measured | 1 | Xem bảng và population |
| B9 | Đầu ra cho các bước sau | measured | 1 | Xem bảng và population |

## Lineage

Snapshot `ait-lds-eda-linh-20261203` có 51,907 development events. Split theo scenario; 8 scenario đã từng được xem ở lab cũ nên holdout không phải blind evaluation. Team 2 normalize `ait-lds-normalize-linh-20261203` là snapshot riêng: 70,443 accepted / 2,930 rejected trên auth log. B/C hiện dùng snapshot AIT development ở trên, không dùng snapshot normalize events.
