# Tổng công việc AIT Survey/EDA

## Đã hoàn thành

- Survey, source manifest, resource scope và record semantics.
- EDA A theo 44 mục, có JSON và hình; giữ đúng trạng thái khi AIT không hỗ trợ phép đo.
- Adapter auth.log, split scenario và snapshot bất biến có hash/row-count.
- EDA B trên development (18 mục measured) và EDA C (7/7 measured), gồm C5 replay 1.000 đơn vị.
- Notebook, JSON, hình, báo cáo và test nối với run/snapshot.

## Cổng tích hợp còn mở

- Team 2 phải chọn phê duyệt adapter stage hoặc bổ sung mapping reader cho ZIP syslog.
- Không có nhãn ATO độc lập, native availability time hoặc blind holdout; không báo cáo model/ATO accuracy.
- Log family ngoài auth/audit cần parser và câu hỏi riêng; không ép cùng phép EDA.

Snapshot manifest local: `outputs/pipeline/ait_lds/ait-auth-v3/manifest.json`; file này được tái tạo từ raw local và không nộp Git.
