# Tiến độ EDA C

Đo feature chọn từ B và kiểm replay C5 trên 1.000 đơn vị thật.

Run: `ait_lds-C-20261201T212523Z-34ac7e8519d5`. Snapshot: `ait-auth-v3`. Protocol: `protocol`.

| Mục | Câu hỏi | Trạng thái | Số bảng | Lý do / bằng chứng |
| --- | --- | --- | --- | --- |
| C1 | Khả năng tính | measured | 1 | Xem bảng và population |
| C2 | Phân phối | measured | 1 | Xem bảng và population |
| C3 | Trùng lặp | measured | 1 | Xem bảng và population |
| C4 | Độ ổn định | measured | 1 | Xem bảng và population |
| C5 | Kiểm tra point-in-time | measured | 1 | Xem bảng và population |
| C6 | Giải thích được và chuyển được | measured | 1 | Xem bảng và population |
| C7 | Đầu ra cho các bước sau | measured | 1 | Xem bảng và population |

## Lineage

Snapshot `ait-auth-v3` có 51,907 development events. Split theo scenario; 8 scenario đã từng được xem ở lab cũ nên holdout không phải blind evaluation.
