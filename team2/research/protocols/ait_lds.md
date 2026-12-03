# Research Protocol: AIT-LDS v2.1 (`auth.log` Account Events)

Phiên bản: `1.0.0` (2026-12-02). Mức kết luận: **Conditional (Source-Time Replay Only)**.

## 1. Population & Đơn vị chấm điểm
* **Nguồn**: Các bản ghi `auth.log*` trên 8 scenario AIT-LDS v2.1. Reader `src/absg_data/ingestion/ait_syslog.py` và mapping `mappings/ait_lds/auth_log.yaml` đã qua CLI `normalize` Team 2; B/C đọc snapshot development do `src/ait_eda/pipeline.py` tạo.
* **Đơn vị chấm điểm**: 1 sự kiện chuẩn hóa trong `account_events` thuộc không gian tên `(scenario, host, account_key)`.
* **Không gộp danh tính**: `account_key` được HMAC-SHA256 theo namespace `ait_lds.2.1.<scenario>.<host>`.

## 2. Quy tắc chia tập (Split & Exposure)
* **Rule ID**: `ait-lds-v2.1-scenario-split-v1` (hash SHA-256 deterministic theo `scenario`).
* **Development (6 scenarios)**: `fox`, `russellmitchell`, `santos`, `shaw`, `wardbeck`, `wilson`.
* **Holdout (2 scenarios)**: `harrison`, `wheeler`.
* **Ghi nhận Exposure**: Cả 8 scenario đã được quan sát ở lab survey trước (`ait-v21-01`). Do đó split là partition phục vụ phát triển & replay lặp lại, **không** đại diện cho holdout chưa từng chạm tới. Holdout không được mở trong EDA B hoặc EDA C.

## 3. Giả định Thời gian & Khả dụng (Source-Time Replay)
* `source_event_time` ghép năm từ `dataset.yaml` với đồng hồ syslog cục bộ; `event_time_status`, `observed_at_status`, `availability_status` giữ nguyên `"unknown"`.
* **Quy tắc Replay cho EDA B & C**: Cho phép replay lịch sử offline theo `source_event_time` với cutoff chặt `< source_event_time` (các bản ghi trùng timestamp / tie bị loại khỏi lịch sử của nhau).
* **Giới hạn**: Kết quả C5 chỉ chứng minh tính đúng đắn của phép tính source-time replay theo giả định này, **không** chứng minh khả năng vận hành point-in-time online.

## 4. Quy chuẩn EDA B & C
* EDA B chỉ đọc `development/events.csv` từ snapshot đã publish (`outputs/pipeline/ait_lds/current.json`), không đọc nhãn hoặc holdout.
* Thước đo sử dụng thống kê bền (p50/p90/p99/max, Gini, PSI, Spearman, Cramér's V). Các scenario chỉ kéo dài ~4–6 ngày nên kiểm tra đột biến 7 ngày (B1.4) ghi rõ giới hạn cửa sổ nếu không đủ lịch sử 7 ngày trước/sau.
* EDA C tính feature bằng đúng module `src/ait_eda/features.py` và kiểm chứng C5 replay độc lập trên mẫu ngẫu nhiên `N = 1.000` đơn vị thật với `seed = 271828`, yêu cầu khớp 100%.

## 5. Ranh giới tích hợp Team 2

Reader `ait_syslog_zip` và mapping khai báo đã được thêm vào nhánh AIT. Run
`ait-auth-team2-v1` của CLI chung đọc 73.373 dòng vật lý, tạo 70.443 event chuẩn hóa
và 2.930 dòng DLQ; `split: {}` vì run này dùng mục đích `events`. Snapshot phục vụ
B/C có 51.907 event development và 18.536 event holdout theo quy tắc scenario đã
đăng ký. Chưa có bằng chứng chạy `split`/`curate`/`freeze` bằng CLI chung Team 2;
quyết định yêu cầu những bước này trước merge thuộc review của nhóm.

### Ngữ nghĩa `auth.log` áp dụng trong run hiện hành

| Mẫu được reader nhận | `event_class` / `action_type` | `stage` / `outcome` | Actor và thông tin liên quan |
|---|---|---|---|
| SSH `Accepted ... for <user> from <ip>` | `authentication` / `login` | `attempted` / `success` | `user` là account; IP và host được bảo vệ. |
| SSH `Failed ... for <user> from <ip>`; PAM Dovecot `authentication failure` có `rhost` và `user` | `authentication` / `login` | `attempted` / `failure` | `user` là account; không bắt chữ `Failed` tự do trong daemon message. |
| PAM `session opened for user` | `session_activity` / `session_create` | `completed` / `success` | `user` là account; không tự suy mã phiên ngoài log. |
| PAM `session closed for user` | `session_activity` / `logout` | `observed` / `unknown` | `user` là account; không suy kết quả xác thực. |
| `sudo: <actor> : ... USER=<target> ;` | `session_activity` / `user_impersonate` | `attempted` / `unknown` | Tách actor và target account; không suy lệnh thành công. |

Reader ghép năm `dataset.yaml` với đồng hồ syslog; không gán offset UTC hoặc
`available_at` khi nguồn không cung cấp. Các thông điệp không khớp mẫu không trở
thành account event và được tính trong DLQ, không lưu raw text vào event. Trước
khi bổ sung mẫu PAM Dovecot, bản khảo sát từng ghi 3.582 dòng loại và kiểm riêng
746 dòng failure; đó là phép kiểm lịch sử, không phải số DLQ của run hiện hành.
