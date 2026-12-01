---
source_id: ait_lds
document_type: eda_report
template_version: 1.3.1
run_date: 2026-12-02
notebooks: ../../../notebooks/eda/ait_lds/
datasheet: ../../../research/datasets/datasheets/ait_lds.md
source_manifest: ../../../data/sources/ait_lds.yaml
---

# EDA AIT-LDS v2.1 — khả năng phục vụ HKDN

## Kết quả hiện hành

| Stage | Run | Số mục | Trạng thái | Số hình |
| --- | --- | --- | --- | --- |
| A | ait_lds-A-20261201T212454Z-5e9052c79c1e | 44 | {'pass': 6, 'not_measured': 31, 'not_applicable': 5, 'deviation': 2} | 4 |
| B | ait_lds-B-20261201T212516Z-0b5ec52c3660 | 23 | {'measured': 18, 'not_applicable': 5} | 14 |
| C | ait_lds-C-20261201T212523Z-34ac7e8519d5 | 7 | {'measured': 7} | 7 |

Snapshot `ait-auth-v3` được tạo từ 73,373 dòng `auth.log*`, gồm 51,907 development events và 18,536 holdout events. B có 18 mục `measured`; C có 7 mục `measured`. `not_applicable` là giới hạn có bằng chứng, không phải phép đo thất bại.

## Kết luận sử dụng dữ liệu

AIT phù hợp có điều kiện để nghiên cứu authentication/session/sudo trong namespace `(scenario, host)`, độ mới network/device và feature lịch sử source-time. AIT không đủ để đánh giá ATO thực tế, MFA, GeoIP/impossible travel hoặc hiệu quả online vì thiếu ground truth account-compromise độc lập và native `available_at`. Dòng không annotation không được coi là benign.

EDA B chỉ đọc development. EDA C tính feature từ kết quả B; C5 kiểm độc lập 1.000 scoring units. Holdout không được dùng trong B/C và không được gọi là blind evaluation vì đã từng được xem ở lab cũ.

## Ranh giới pipeline Team 2

AIT là ZIP syslog, còn mapping schema Team 2 chưa có reader tương ứng. `research/adapters/ait_lds_auth_log.yaml` là đặc tả adapter cục bộ, không phải mapping YAML đã qua validator Team 2. Trước khi merge, team cần phê duyệt adapter stage hoặc mở rộng mapping reader. Raw ZIP, snapshot CSV, khóa HMAC và cấu hình local không được commit.
