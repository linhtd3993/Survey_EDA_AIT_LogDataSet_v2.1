# AIT-LDS v2.1 — Record Semantics (`auth.log`)

Cập nhật: 2026-12-02. Phạm vi: toàn bộ file `*/auth.log*` trong 8 archive `*_no-pcaps.zip` (73.373 dòng vật lý).

## 1. Bảng ánh xạ ngữ nghĩa chuẩn hóa (`ait-auth-v2`)

| Mẫu nguồn (`auth.log` syslog body) | `event_class` | `action_type` | `stage` | `outcome` | Trường thực thể trích xuất |
|---|---|---|---|---|---|
| `Accepted (password\|publickey\|keyboard-interactive) for <user> from <ip>` | `authentication` | `login` | `attempted` | `success` | `account_key` (`user`), `network_key` (`ip`), `target_device_key` (`host`), `auth_method`/`auth_factor` |
| `Failed (password\|publickey\|keyboard-interactive) for [invalid user] <user> from <ip>` | `authentication` | `login` | `attempted` | `failure` | `account_key` (`user`), `network_key` (`ip`), `target_device_key` (`host`), `auth_method`/`auth_factor` |
| `pam_unix(dovecot:auth): authentication failure; ... rhost=<ip> user=<user>` | `authentication` | `login` | `attempted` | `failure` | `account_key` (`user`), `network_key` (`ip`), `target_device_key` (`host`) |
| `pam_unix(*:session): session opened for user <user>` | `session_activity` | `session_create` | `completed` | `success` | `account_key` (`user`), `target_device_key` (`host`) |
| `pam_unix(*:session): session closed for user <user>` | `session_activity` | `logout` | `observed` | `unknown` | `account_key` (`user`), `target_device_key` (`host`) |
| `sudo: <actor> : ... USER=<target> ;` | `account_change` | `user_impersonate` | `attempted` | `unknown` | `account_key` (`actor`), `target_account_key` (`target`), `target_device_key` (`host`) |

## 2. Bằng chứng thực nghiệm và phản ví dụ trên dữ liệu thật

* **Bẫy từ khóa `"Failed"`**: Không khớp chuỗi con `"Failed"` tùy tiện vì có thể bắt nhầm lỗi daemon/service. Parser chỉ nhận mẫu SSH `Failed ... for ... from ...` và mẫu PAM có cấu trúc.
* **Kiểm chứng 746 dòng `failure` trong `unmapped_semantics`**: Khi kiểm tra toàn bộ 3.582 dòng bị loại trước khi bổ sung `PAM_FAIL`, toàn bộ 746 dòng chứa `"fail"`/`"invalid"`/`"error"` đều là `auth: pam_unix(dovecot:auth): authentication failure; logname= uid=0 euid=0 tty=dovecot ruser=<USER> rhost=<RHOST> user=<USER>`. Kiểm tra thực tế cho thấy **746/746** dòng đều có cả `user`, `rhost` và `ruser` khác rỗng (`Counter({(True, True, True): 746})`), nên hợp lệ để chuẩn hóa thành `authentication / login / attempted / failure`.
* **Các dòng giữ ngoài mapping (`unmapped_semantics`)**: Gồm các thông điệp quản trị/hệ thống không phải thao tác xác thực phiên đầu cuối trực tiếp (`useradd`, `systemd-logind`, `groupadd`, `sshd` daemon info, `sudo` không khớp cấu trúc, `chage`, `chfn`, `usermod`, `chpasswd`, `su`), cùng 94 dòng `not_syslog` (header/dòng không chuẩn syslog).
* **Quy tắc thời gian**: `source_event_time` ghép năm từ `dataset.yaml` (`start`) với timestamp syslog (`MMM DD HH:MM:SS`). Do thiếu offset/múi giờ trên từng dòng, `event_time`, `observed_at`, `available_at` đều giữ `null` và `*_status = "unknown"`.
