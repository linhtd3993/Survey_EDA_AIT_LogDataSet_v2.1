# Data Integrity Audit: AIT-LDS v2.1 (`ait-auth-v3`)

Ngày kiểm tra: 2026-12-02. Snapshot: `ait-auth-v3` (`outputs/pipeline/ait_lds/ait-auth-v3/manifest.json`).

## 1. Bảo toàn số đếm (Count Conservation)

* **Đầu vào**: 8 archive `*_no-pcaps.zip` (SHA-256 đã kiểm tra và lưu trong `manifest.json`).
* **Tổng dòng vật lý `auth.log*`**: `73.373` dòng.
  * `accepted.login.success`: `323`
  * `accepted.login.failure` (Dovecot PAM): `746`
  * `accepted.session_create.success`: `33.344`
  * `accepted.logout.unknown`: `33.150`
  * `accepted.user_impersonate.unknown` (`sudo`): `2.880`
  * `reject.not_syslog`: `94`
  * `reject.unmapped_semantics`: `2.836`
* **Tổng hợp**: `70.443` accepted + `2.930` rejected = `73.373` dòng vật lý (**chênh lệch = 0**).

## 2. Phân chia Development / Holdout & Exposure

* **Rule**: `ait-lds-v2.1-scenario-split-v1` (hash SHA-256 deterministic theo `scenario`).
* **Development (6 scenarios)**: `fox`, `russellmitchell`, `santos`, `shaw`, `wardbeck`, `wilson` → **`51.907` events**.
* **Holdout (2 scenarios)**: `harrison`, `wheeler` → **`18.536` events**.
* **Kiểm tra chồng lấn**: `51.907 + 18.536 = 70.443`; tập scenario rời nhau hoàn toàn.
* **Exposure**: Cả 8 scenario đã được khảo sát ở lab trước (`ait-v21-01`). Do đó `holdout` chỉ phục vụ partition tái lập và không mở trong EDA B/C; mọi kết luận mang tính **Conditional**.

## 3. Tách rời Nhãn, Định danh & Thời gian

* **Adapter contract/quality check (`account_events.odcs.yaml` v0.6.1)**: `70.443 / 70.443` rows đạt (`failures: {}`). Bộ kiểm gồm required/enum/pattern/additional property, uniqueness, account-missing reason, time-status consistency, requested-outcome và action-class cho các action adapter phát hành. Đây là kiểm tra cục bộ theo tập con field/action của adapter; không được gọi là đã chạy toàn bộ pipeline validator Team 2.
* **Privacy & Identity**: Toàn bộ `account_key`, `target_account_key`, `network_key`, `target_device_key` được HMAC-SHA256 ngay trong bộ nhớ bằng khóa cục bộ `outputs/private/ait_hmac.key` (nằm ngoài Git). Namespace theo từng `(scenario, host)` cho tài khoản/mạng và theo `(scenario)` cho thiết bị, không gộp định danh xuyên host/scenario.
* **Thời gian**: `source_event_time` là giờ cục bộ syslog + năm từ `dataset.yaml`; `event_time_status = unknown`, `observed_at_status = unknown`, `availability_status = unknown`.

## 4. Bất biến và fingerprint đầu ra

* Mỗi `run_id` chỉ được tạo một lần; build từ chối ghi đè snapshot đã tồn tại.
* Development/holdout CSV có `bytes`, `rows` và SHA-256 trong manifest. Resolver kiểm cả ba trước khi EDA B/C đọc dữ liệu.
* `current.json` và manifest phải có cùng `snapshot_id`; con trỏ ngoài thư mục output AIT bị từ chối.
* Snapshot được publish từ staging directory và con trỏ được thay nguyên tử; raw ZIP, CSV snapshot và khóa HMAC nằm ngoài Git.
