# Research Protocol: AIT-LDS v2.1 (`auth.log` Account Events)

Phiên bản: `1.0.0` (2026-12-02). Mức kết luận: **Conditional (Source-Time Replay Only)**.

## 1. Population & Đơn vị chấm điểm
* **Nguồn**: Các bản ghi `auth.log*` chuẩn hóa theo adapter cục bộ được mô tả tại `research/adapters/ait_lds_auth_log.yaml` trên 8 scenario AIT-LDS v2.1.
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

Team 2 hiện chưa có declarative mapping reader cho ZIP syslog. Vì vậy file trong
`research/adapters/` là đặc tả và code adapter của nguồn AIT, không được công bố
là mapping đã qua schema Team 2. Khi đưa vào nhánh `dev`, reviewer cần chọn một
trong hai hướng: phê duyệt adapter stage trước contract, hoặc mở rộng mapping
schema/reader để hỗ trợ định dạng này. Snapshot cục bộ và EDA A/B/C vẫn tái lập
được, nhưng không thay cho bước tích hợp pipeline chung đó.
