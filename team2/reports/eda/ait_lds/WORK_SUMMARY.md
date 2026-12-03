# Tổng công việc AIT Survey/EDA

## Đã hoàn thành

- Survey, source manifest, resource scope và record semantics.
- EDA A theo 44 mục, có JSON và hình; giữ đúng trạng thái khi AIT không hỗ trợ phép đo.
- Team 2 normalize `events` chạy đủ 8 archive; snapshot có hash, row count và DLQ. B/C dùng snapshot AIT riêng, split theo scenario.
- EDA B trên development (18 mục measured) và EDA C (7/7 measured), gồm C5 replay 1.000 đơn vị.
- Notebook, JSON, hình, báo cáo và test nối với run/snapshot.

## Cổng tích hợp còn mở

- Luồng nghiên cứu Team 2 (`research` split/curate/freeze) chưa hoàn tất; chưa đăng ký annotation/holdout theo các cổng nghiên cứu. Normalize `events` không thay các cổng này.
- Không có nhãn ATO độc lập, native availability time hoặc blind holdout; không báo cáo model/ATO accuracy.
- Log family ngoài auth/audit cần parser và câu hỏi riêng; không ép cùng phép EDA.

Snapshot manifest local: `outputs/pipeline/ait_lds/ait-lds-eda-linh-20261203/manifest.json`; file này được tái tạo từ raw local và không nộp Git.
