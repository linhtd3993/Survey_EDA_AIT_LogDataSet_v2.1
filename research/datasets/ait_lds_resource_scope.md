# AIT-LDS v2.1 — Resource Scope

Cập nhật: 2026-12-02. Nguồn: 8 archive `*_no-pcaps.zip` của AIT Log Data Set v2.1 (`fox`, `harrison`, `russellmitchell`, `santos`, `shaw`, `wardbeck`, `wheeler`, `wilson`).

## Ma trận phạm vi theo nhóm nguồn

| Resource family | Vai trò | Định dạng | Grain quan sát được | Phạm vi EDA A | Phạm vi Mapping / EDA B / EDA C | Giới hạn chính |
|---|---|---|---|---|---|---|
| `auth.log` / `auth.log.*` | Nhật ký xác thực & phiên cục bộ trên từng host | Syslog text không header | 1 dòng syslog / thông điệp dịch vụ | Full 8 ZIP (73.373 dòng vật lý) | **Trong phạm vi**: chỉ các mẫu có ngữ nghĩa rõ (`Accepted`, `Failed`, `pam_unix(dovecot:auth)`, `pam_unix(*:session)`, `sudo`) | Thiếu năm/múi giờ trong từng dòng (lấy năm từ `dataset.yaml`, clock cục bộ); không có `available_at` native; 3.582 dòng khác giữ ngoài mapping |
| `audit.log` | Linux auditd key=value | Key=value đa record/event | 1 record kỹ thuật (`SYSCALL`, `USER_AUTH`, `CRED_ACQ`, ...) | Full 8 ZIP (222.570 dòng; cùng `auth.log` đạt 228 file / 295.943 dòng) | **Ngoài phạm vi snapshot `ait-auth-v3`**: `acct` có thể là target, nhiều record thuộc cùng 1 event | Chưa nối nhóm `msg=audit(ts:id)` thành 1 thao tác logic; không mặc định `acct` là actor |
| Suricata (`eve.json` / logs) | IDS / mạng | JSON / text | Cảnh báo / luồng mạng (~217M dòng, ~83% corpus) | Inventory & tham chiếu nhãn | Không áp dụng cho behavior tài khoản | Thiếu định danh tài khoản nhất quán |
| DNS / Apache / Exim / Dovecot / Syslog khác | Dịch vụ ứng dụng & hệ thống | Text / JSON đa dạng | Yêu cầu dịch vụ / thư / hệ thống | Inventory, kiểm đếm & kiểm tra nhãn | Không đưa vào `account_events` | Thiếu trường `account_key` hoặc grain không phải thao tác tài khoản |
| `labels/` (trong archive) | Ground-truth annotation theo file/dòng | Text / JSONL | Lượt gán nhãn trên `(dataset, path, line_number)` | Đối soát tham chiếu nhãn (A3) | **Tách rời hoàn toàn** khỏi event/feature theo contract | Thiếu annotation không đồng nghĩa benign; không dùng làm ca ATO độc lập |

## Quyết định phạm vi cho Pipeline & EDA B/C
1. **Không trộn log dị thể**: Chỉ `auth.log*` (với các mẫu đã chứng minh ngữ nghĩa) được chuẩn hóa vào `account_events` (`ait-auth-v3`).
2. **Bảo toàn mẫu số toàn corpus ở EDA A**: Các mục A không nâng tập con `audit/auth` thành pass toàn corpus; phần ngoài phạm vi ghi rõ `not_measured` kèm mẫu số.
3. **Không nối danh tính xuyên host/scenario**: Namespace giả danh hóa bắt buộc là `ait_lds.2.1.<scenario>.<host>`.
