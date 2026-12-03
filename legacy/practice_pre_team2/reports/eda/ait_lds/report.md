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
| A | ait_lds-A-20261201T214709Z-b8595a0aeab2 | 44 | {'pass': 6, 'not_measured': 31, 'not_applicable': 5, 'deviation': 2} | 4 |
| B | ait_lds-B-20261201T214745Z-15e934f82cd4 | 23 | {'measured': 18, 'not_applicable': 5} | 14 |
| C | ait_lds-C-20261201T214755Z-43a2a193d498 | 7 | {'measured': 7} | 7 |

Snapshot `ait-auth-v3` được tạo từ 73,373 dòng `auth.log*`, gồm 51,907 development events và 18,536 holdout events. B có 18 mục `measured`; C có 7 mục `measured`. `not_applicable` là giới hạn có bằng chứng, không phải phép đo thất bại.

## Kết luận sử dụng dữ liệu

AIT phù hợp có điều kiện để nghiên cứu authentication/session/sudo trong namespace `(scenario, host)`, độ mới network/device và feature lịch sử source-time. AIT không đủ để đánh giá ATO thực tế, MFA, GeoIP/impossible travel hoặc hiệu quả online vì thiếu ground truth account-compromise độc lập và native `available_at`. Dòng không annotation không được coi là benign.

EDA B chỉ đọc development. EDA C tính feature từ kết quả B; C5 kiểm độc lập 1.000 scoring units. Holdout không được dùng trong B/C và không được gọi là blind evaluation vì đã từng được xem ở lab cũ.

## Ranh giới pipeline Team 2

AIT là ZIP syslog, còn mapping schema Team 2 chưa có reader tương ứng. `research/adapters/ait_lds_auth_log.yaml` là đặc tả adapter cục bộ, không phải mapping YAML đã qua validator Team 2. Trước khi merge, team cần phê duyệt adapter stage hoặc mở rộng mapping reader. Raw ZIP, snapshot CSV, khóa HMAC và cấu hình local không được commit.


# Phần A. Cấu trúc và chất lượng

Run `ait_lds-A-20261201T214709Z-b8595a0aeab2`; population: Toàn bộ tám archive AIT-LDS v2.1 no-pcaps; đơn vị intake là file và dòng vật lý. Mỗi trạng thái áp dụng trong phạm vi ghi tại bảng nguồn.

## A1. Các phép kiểm A1

### A1.1 — Danh mục file

**Trạng thái:** `pass`. **Giải thích:** Phép kiểm đã hoàn tất trong phạm vi công bố; trạng thái đạt không khẳng định phù hợp nghiệp vụ.

**Bằng chứng:** bảng `archive_inventory` trong `results_a.json`; phép tính và output ở notebook A.

### A1.2 — Checksum

**Trạng thái:** `pass`. **Giải thích:** Phép kiểm đã hoàn tất trong phạm vi công bố; trạng thái đạt không khẳng định phù hợp nghiệp vụ.

**Bằng chứng:** bảng `archive_checksums` trong `results_a.json`; phép tính và output ở notebook A.

### A1.3 — Định dạng và kết quả đọc

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `reader_quality` trong `results_a.json`; phép tính và output ở notebook A.

### A1.4 — Đối chiếu số bản ghi với tài liệu

**Trạng thái:** `pass`. **Giải thích:** Phép kiểm đã hoàn tất trong phạm vi công bố; trạng thái đạt không khẳng định phù hợp nghiệp vụ.

**Bằng chứng:** bảng `published_scale` trong `results_a.json`; phép tính và output ở notebook A.

### A1.5 — Bản cache

**Trạng thái:** `not_measured`. **Giải thích:** Chưa có cache Parquet canonical trong data/cache/ait_lds và chưa có đối soát một-một giữa dòng nguồn với cache.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

## A2. Các phép kiểm A2

### A2.1 — Đối chiếu tên trường

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `observed_fields` trong `results_a.json`; phép tính và output ở notebook A.

### A2.2 — Kiểu thực tế

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `field_representation` trong `results_a.json`; phép tính và output ở notebook A.

### A2.3 — Token của trường không phải định danh

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `category_tokens` trong `results_a.json`; phép tính và output ở notebook A.

![categorical_frequency — A2.3](../../../reports/eda/ait_lds/figures/ait_lds-A-20261201T214709Z-b8595a0aeab2/A2.3_profile.png)

### A2.4 — Hồ sơ trường định danh

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `identifier_profiles` trong `results_a.json`; phép tính và output ở notebook A.

### A2.5 — Token rỗng theo quy ước

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `missing_tokens` trong `results_a.json`; phép tính và output ở notebook A.

### A2.6 — Hồ sơ phân phối của trường số

**Trạng thái:** `not_measured`. **Giải thích:** Chưa có field profile đầy đủ cho mọi resource. Audit/auth có bằng chứng tập con ở các mục tương ứng.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

## A3. Các phép kiểm A3

### A3.1 — Thực thể

**Trạng thái:** `not_measured`. **Giải thích:** Đã đếm host và nhóm scenario-host-acct, nhưng A2.4 chưa xác nhận đầy đủ trường định danh và namespace trên mọi resource.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A3.2 — Loại tài khoản

**Trạng thái:** `not_applicable`. **Giải thích:** Datasheet không định nghĩa loại tài khoản production có thể suy trực tiếp từ event; context.yml là metadata mô phỏng, không phải rule account type tại thời điểm chấm.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A3.3 — Khóa bản ghi

**Trạng thái:** `not_applicable`. **Giải thích:** Log nguồn không có khóa bản ghi chung; định danh intake là scenario + đường dẫn nguồn + số dòng vật lý (file_record).

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A3.4 — Liên kết giữa các file

**Trạng thái:** `not_measured`. **Giải thích:** Có nhiều file nhưng chưa có mapping chứng minh trường định danh cùng nghĩa và quan hệ cha-con giữa các resource.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A3.5 — Liên kết nhãn với dữ liệu

**Trạng thái:** `pass`. **Giải thích:** Phép kiểm đã hoàn tất trong phạm vi công bố; trạng thái đạt không khẳng định phù hợp nghiệp vụ.

**Bằng chứng:** bảng `label_line_join` trong `results_a.json`; phép tính và output ở notebook A.

### A3.6 — Kiểm tra quy tắc holdout

**Trạng thái:** `not_measured`. **Giải thích:** Chưa có quy tắc holdout AIT được đăng ký; annotation theo dòng và tám scenario chưa chứng minh là các ca ATO độc lập để tính độ đủ mẫu.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

## A4. Các phép kiểm A4

### A4.1 — Tỷ lệ thiếu theo trường

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `missing_by_field, missing_by_record_type` trong `results_a.json`; phép tính và output ở notebook A.

![missingness — A4.1](../../../reports/eda/ait_lds/figures/ait_lds-A-20261201T214709Z-b8595a0aeab2/A4.1_profile.png)

### A4.2 — Mẫu thiếu đồng thời

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `missing_field_count_distribution, top_missing_patterns` trong `results_a.json`; phép tính và output ở notebook A.

![missing_patterns — A4.2](../../../reports/eda/ait_lds/figures/ait_lds-A-20261201T214709Z-b8595a0aeab2/A4.2_profile.png)

### A4.3 — Cơ chế thiếu

**Trạng thái:** `not_measured`. **Giải thích:** Cơ chế thiếu được đánh giá ở B7 sau khi có development snapshot và nhóm so sánh hợp lệ.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

## A5. Các phép kiểm A5

### A5.1 — Miền giá trị

**Trạng thái:** `not_measured`. **Giải thích:** Chưa có parser và miền giá trị theo từng trường/resource để kiểm toàn corpus.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A5.2 — Định dạng định danh

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `ip_format_check` trong `results_a.json`; phép tính và output ở notebook A.

### A5.3 — Quy tắc nhất quán

**Trạng thái:** `not_applicable`. **Giải thích:** Datasheet chưa công bố quy tắc nhất quán giữa các trường/event đủ cụ thể để thực thi.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A5.4 — Trùng lặp

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `physical_duplicates` trong `results_a.json`; phép tính và output ở notebook A.

### A5.5 — Artifact tổng hợp đã công bố

**Trạng thái:** `not_measured`. **Giải thích:** Datasheet mô tả môi trường tổng hợp nhưng chưa định nghĩa danh mục artifact và rule máy đọc để đếm theo record.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A5.6 — Trùng ngữ nghĩa

**Trạng thái:** `not_applicable`. **Giải thích:** Datasheet chưa định nghĩa tổ hợp trường biểu diễn cùng một sự việc tại nhiều điểm thu.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

## A6. Các phép kiểm A6

### A6.1 — Đọc timestamp

**Trạng thái:** `deviation`. **Giải thích:** Một phần dòng trong năm nhóm đã xét không đọc được timestamp.

**Bằng chứng:** bảng `timestamp_parse` trong `results_a.json`; phép tính và output ở notebook A.

### A6.2 — Đơn vị của timestamp dạng số

**Trạng thái:** `pass`. **Giải thích:** Phép kiểm đã hoàn tất trong phạm vi công bố; trạng thái đạt không khẳng định phù hợp nghiệp vụ.

**Bằng chứng:** bảng `timestamp_units` trong `results_a.json`; phép tính và output ở notebook A.

### A6.3 — Múi giờ

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `timezone_evidence` trong `results_a.json`; phép tính và output ở notebook A.

### A6.4 — Độ phân giải

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `time_precision` trong `results_a.json`; phép tính và output ở notebook A.

### A6.5 — Phạm vi

**Trạng thái:** `deviation`. **Giải thích:** Có log trước/sau cửa sổ mô phỏng; loại khỏi baseline trong cửa sổ. Có dòng chưa xác định được timestamp; giữ unknown.

**Bằng chứng:** bảng `time_scope` trong `results_a.json`; phép tính và output ở notebook A.

### A6.6 — Thứ tự

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `time_order` trong `results_a.json`; phép tính và output ở notebook A.

### A6.7 — Trùng thời điểm

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `timestamp_ties_by_file` trong `results_a.json`; phép tính và output ở notebook A.

### A6.8 — Các mốc thời gian có trong dữ liệu

**Trạng thái:** `not_measured`. **Giải thích:** No independently verified collection/availability timestamp.

**Bằng chứng:** bảng `time_milestones` trong `results_a.json`; phép tính và output ở notebook A.

### A6.9 — Phân tích thời gian được phép ở giai đoạn B

**Trạng thái:** `pass`. **Giải thích:** Phép kiểm đã hoàn tất trong phạm vi công bố; trạng thái đạt không khẳng định phù hợp nghiệp vụ.

**Bằng chứng:** bảng `allowed_time_analysis` trong `results_a.json`; phép tính và output ở notebook A.

### A6.10 — Nhất quán thời gian giữa các file

**Trạng thái:** `not_applicable`. **Giải thích:** Datasheet chưa công bố quan hệ thứ tự bắt buộc giữa các file để kiểm vi phạm liên nguồn.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

## A7. Các phép kiểm A7

### A7.1 — Khối lượng theo ngày

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `daily_volume` trong `results_a.json`; phép tính và output ở notebook A.

![daily_volume — A7.1](../../../reports/eda/ait_lds/figures/ait_lds-A-20261201T214709Z-b8595a0aeab2/A7.1_daily.png)

### A7.2 — Khoảng thời gian của từng file

**Trạng thái:** `not_measured`. **Giải thích:** Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.

**Bằng chứng:** bảng `file_time_ranges` trong `results_a.json`; phép tính và output ở notebook A.

### A7.3 — Tỷ lệ thiếu theo tháng

**Trạng thái:** `not_measured`. **Giải thích:** A4.1 chưa hoàn thành nên không có trường thiếu hợp lệ để phân tích theo tháng.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A7.4 — Thực thể theo file

**Trạng thái:** `not_measured`. **Giải thích:** A2.4 chưa xác nhận namespace thực thể nên chưa thể đếm thực thể riêng/chung theo file.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A7.5 — Đối chiếu phạm vi dữ liệu với datasheet mục 8.2

**Trạng thái:** `not_measured`. **Giải thích:** Các phần bị loại trong datasheet gồm PCAP và tín hiệu không thu thập; chưa có rule record-level để kiểm mọi dòng.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

### A7.6 — Ổn định cấu trúc theo thời gian

**Trạng thái:** `not_measured`. **Giải thích:** Chưa có schema/token/numeric profile theo khối thời gian; không tính PSI tượng trưng trên dòng vật lý dị thể.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_a.json`; phép tính và output ở notebook A.

## A8. Đối chiếu với datasheet

### A8 — Đối chiếu với datasheet

**Trạng thái:** `not_measured`. **Giải thích:** Timezone chưa có bảng bằng chứng theo từng resource. Actor/target và tập âm tính độc lập chưa được xác minh.

**Bằng chứng:** bảng `survey_checks` trong `results_a.json`; phép tính và output ở notebook A.

## A9. Đầu ra cho các bước sau

### A9 — Đầu ra cho các bước sau

**Trạng thái:** `not_measured`. **Giải thích:** A2 chưa hoàn thành. Chưa có resource account đủ ngữ nghĩa. Chưa có quy tắc AIT được đăng ký.

**Bằng chứng:** bảng `downstream_readiness` trong `results_a.json`; phép tính và output ở notebook A.

# Phần B. Hành vi

Run `ait_lds-B-20261201T214745Z-15e934f82cd4`; population: Development snapshot ait-auth-v3 (51,907 auth.log events, 177 host-scoped account_keys across 6 scenarios). Mỗi trạng thái áp dụng trong phạm vi ghi tại bảng nguồn.

## B1. Các phép kiểm B1

### B1.1 — Khối lượng

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b1_1_volume` trong `results_b.json`; phép tính và output ở notebook B.

![account_volume — B1.1](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B1.1_b1_1_ccdf.png)

![failure_distribution — B1.1](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B1.1_b1_1_failure_hist.png)

### B1.2 — Mức tập trung

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b1_2_concentration` trong `results_b.json`; phép tính và output ở notebook B.

![lorenz — B1.2](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B1.2_b1_2_lorenz.png)

### B1.3 — Độ dài lịch sử

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b1_3_history` trong `results_b.json`; phép tính và output ở notebook B.

### B1.4 — Đột biến và điểm thay đổi

**Trạng thái:** `not_applicable`. **Giải thích:** Mỗi scenario AIT chỉ dài ~4–6 ngày nên không đủ cửa sổ 7 ngày trước và 7 ngày sau theo quy tắc B1.4.

**Bằng chứng:** bảng `b1_4_window_check` trong `results_b.json`; phép tính và output ở notebook B.

### B1.5 — Ngoại lai

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b1_5_outliers` trong `results_b.json`; phép tính và output ở notebook B.

## B2. Quan hệ thực thể

### B2 — Quan hệ thực thể

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b2_novelty` trong `results_b.json`; phép tính và output ở notebook B.

![window_distribution — B2](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B2_b2_window_dist.png)

![novelty_rates — B2](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B2_b2_novelty_rates.png)

## B3. Các phép kiểm B3

### B3.1 — Dựng phiên

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b3_1_sessions` trong `results_b.json`; phép tính và output ở notebook B.

![session_volume — B3.1](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B3.1_b3_1_session_ccdf.png)

### B3.2 — Chuyển tiếp

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b3_2_transitions` trong `results_b.json`; phép tính và output ở notebook B.

![transition_matrix — B3.2](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B3.2_b3_2_transition_matrix.png)

### B3.3 — Chuyển tiếp hiếm

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b3_3_rare_transitions` trong `results_b.json`; phép tính và output ở notebook B.

### B3.4 — Yêu cầu, quyết định, kết quả

**Trạng thái:** `not_applicable`. **Giải thích:** auth.log không có chuỗi gateway requested -> decided -> completed/denied; các giá trị stage chỉ phản ánh syslog lifecycle.

**Bằng chứng:** bảng `b3_4_stage_check` trong `results_b.json`; phép tính và output ở notebook B.

## B4. Nhóm đồng cấp

### B4 — Nhóm đồng cấp

**Trạng thái:** `not_applicable`. **Giải thích:** Nguồn AIT auth.log không có thuộc tính vai trò hoặc phòng ban được xác minh tại thời điểm sự kiện.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_b.json`; phép tính và output ở notebook B.

## B5. Các phép kiểm B5

### B5.1 — Ổn định giữa hai cửa sổ

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b5_1_psi` trong `results_b.json`; phép tính và output ở notebook B.

![stability — B5.1](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B5.1_b5_1_stability.png)

### B5.2 — Khởi động lạnh

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b5_2_cold_start` trong `results_b.json`; phép tính và output ở notebook B.

![cold_start — B5.2](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B5.2_b5_2_cold_start.png)

### B5.3 — Ổn định giữa các phân đoạn

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b5_3_segment_psi` trong `results_b.json`; phép tính và output ở notebook B.

![segment_stability — B5.3](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B5.3_b5_3_segment_stability.png)

## B6. Các phép kiểm B6

### B6.1 — Số – số

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b6_1_spearman` trong `results_b.json`; phép tính và output ở notebook B.

![numeric_association — B6.1](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B6.1_b6_1_numeric_assoc.png)

### B6.2 — Phân loại – phân loại

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b6_2_cramers` trong `results_b.json`; phép tính và output ở notebook B.

![categorical_association — B6.2](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B6.2_b6_2_cat_assoc.png)

### B6.3 — Đồ thị thực thể

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b6_3_graph` trong `results_b.json`; phép tính và output ở notebook B.

![graph_degree — B6.3](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B6.3_b6_3_graph_degree.png)

### B6.4 — Ghép đa nguồn

**Trạng thái:** `not_applicable`. **Giải thích:** Snapshot hiện hành chỉ chuẩn hóa một nguồn auth.log; không nối đa nguồn khi thiếu khóa định danh xuyên nguồn.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_b.json`; phép tính và output ở notebook B.

### B6.5 — Độ bền của quan hệ

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b6_5_robustness` trong `results_b.json`; phép tính và output ở notebook B.

### B6.6 — Quan hệ phải có theo tài liệu

**Trạng thái:** `not_applicable`. **Giải thích:** Datasheet AIT không quy định cặp trường có quan hệ hàm bắt buộc ở cấp auth.log như ASN-Country của RBA.

**Bằng chứng:** bảng `không có bảng vì phép kiểm không áp dụng/chưa đủ đầu vào` trong `results_b.json`; phép tính và output ở notebook B.

## B7. Cơ chế thiếu

### B7 — Cơ chế thiếu

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b7_missingness` trong `results_b.json`; phép tính và output ở notebook B.

![missingness — B7](../../../reports/eda/ait_lds/figures/ait_lds-B-20261201T214745Z-15e934f82cd4/B7_b7_missingness.png)

## B8. Ứng viên pattern và feature

### B8 — Ứng viên pattern và feature

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b8_candidates` trong `results_b.json`; phép tính và output ở notebook B.

## B9. Đầu ra cho các bước sau

### B9 — Đầu ra cho các bước sau

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `b9_handoff` trong `results_b.json`; phép tính và output ở notebook B.

# Phần C. Feature

Run `ait_lds-C-20261201T214755Z-43a2a193d498`; population: Development snapshot ait-auth-v3 (51,907 scoring units, source-time replay). Mỗi trạng thái áp dụng trong phạm vi ghi tại bảng nguồn.

## C1. Khả năng tính

### C1 — Khả năng tính

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `c1_coverage` trong `results_c.json`; phép tính và output ở notebook C.

![coverage — C1](../../../reports/eda/ait_lds/figures/ait_lds-C-20261201T214755Z-43a2a193d498/C1_c1_coverage.png)

## C2. Phân phối

### C2 — Phân phối

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `feature_distributions` trong `results_c.json`; phép tính và output ở notebook C.

![numeric_distribution — C2](../../../reports/eda/ait_lds/figures/ait_lds-C-20261201T214755Z-43a2a193d498/C2_c2_prior_event_count_1h.png)

![numeric_distribution — C2](../../../reports/eda/ait_lds/figures/ait_lds-C-20261201T214755Z-43a2a193d498/C2_c2_action_unseen_before.png)

![numeric_distribution — C2](../../../reports/eda/ait_lds/figures/ait_lds-C-20261201T214755Z-43a2a193d498/C2_c2_failed_login_count_1h.png)

![numeric_distribution — C2](../../../reports/eda/ait_lds/figures/ait_lds-C-20261201T214755Z-43a2a193d498/C2_c2_distinct_network_count_24h.png)

## C3. Trùng lặp

### C3 — Trùng lặp

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `c3_correlation` trong `results_c.json`; phép tính và output ở notebook C.

![feature_correlation — C3](../../../reports/eda/ait_lds/figures/ait_lds-C-20261201T214755Z-43a2a193d498/C3_c3_feature_corr.png)

## C4. Độ ổn định

### C4 — Độ ổn định

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `c4_psi` trong `results_c.json`; phép tính và output ở notebook C.

![feature_stability — C4](../../../reports/eda/ait_lds/figures/ait_lds-C-20261201T214755Z-43a2a193d498/C4_c4_feature_stability.png)

## C5. Kiểm tra point-in-time

### C5 — Kiểm tra point-in-time

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `c5_replay` trong `results_c.json`; phép tính và output ở notebook C.

## C6. Giải thích được và chuyển được

### C6 — Giải thích được và chuyển được

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `c6_interpretation` trong `results_c.json`; phép tính và output ở notebook C.

## C7. Đầu ra cho các bước sau

### C7 — Đầu ra cho các bước sau

**Trạng thái:** `measured`. **Giải thích:** Đã thực hiện phép đo trong population đã khai báo; xem bảng và notebook để diễn giải phân phối.

**Bằng chứng:** bảng `c7_handoff` trong `results_c.json`; phép tính và output ở notebook C.

# Phát hiện

Các phép đo B về volume, novelty, session suy ra và quan hệ giữa biến mô tả hành vi của `auth.log` trong development. Session là cấu trúc suy ra từ ngưỡng bất hoạt, không phải phiên được nguồn xác nhận. Feature C chỉ được giữ cho nghiên cứu hồi cứu theo `source_event_time`; không có `available_at` xác minh để chứng nhận chấm điểm online. Kết quả không ước lượng precision, recall hoặc tỷ lệ báo nhầm của ATO.

# Kết luận

AIT là nguồn thực nghiệm có điều kiện cho hành vi xác thực trên host Linux. Mở rộng sang toàn bộ họ log và tích hợp pipeline Team 2 cần parser, mapping và chứng cứ thời gian/định danh theo từng resource. Quyết định merge thuộc review kiến trúc của team.

# Data Quality Log

Mỗi flag trong JSON tương ứng đúng một dòng dưới đây. Quyết định giữ/đánh dấu không sửa dữ liệu nguồn.

| Stage | ID | Mục | Vấn đề | Số | Mẫu số | Quyết định | Lý do |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | A5.4.audit_auth_duplicate_lines | A5.4 | Repeated physical line content within audit/auth files | 331 | 295943 | giữ, giới hạn suy luận | Keep as observed; a repeated log line is not proof of a duplicate business event. |
| A | A6.1.timestamp_parse_fox | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 385767 | 29323438 | đánh dấu | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A | A6.1.timestamp_parse_harrison | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 393547 | 28855039 | đánh dấu | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A | A6.1.timestamp_parse_shaw | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 448782 | 32182480 | đánh dấu | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A | A6.1.timestamp_parse_wardbeck | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 379994 | 27222363 | đánh dấu | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A | A6.1.timestamp_parse_wheeler | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 380235 | 27532704 | đánh dấu | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A | A6.1.timestamp_parse_wilson | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 456020 | 34420173 | đánh dấu | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A | A6.1.timestamp_parse_russellmitchell | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 314293 | 23168187 | đánh dấu | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A | A6.1.timestamp_parse_santos | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 306939 | 22487205 | đánh dấu | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A | A6.5.outside_simulation | A6.5 | Có log trước/sau cửa sổ mô phỏng; loại khỏi baseline trong cửa sổ. | 28077729 | 225191589 | đánh dấu | Có log trước/sau cửa sổ mô phỏng; loại khỏi baseline trong cửa sổ. |
| A | A6.5.unknown_time | A6.5 | Có dòng chưa xác định được timestamp; giữ unknown. | 3065577 | 225191589 | đánh dấu | Có dòng chưa xác định được timestamp; giữ unknown. |
| A | A6.7.audit_auth_timestamp_ties | A6.7 | Audit/auth records with non-unique timestamp within a file | 235359 | 295943 | giữ, giới hạn suy luận | Keep; multiple records may describe one operation. Do not infer fine-grained causal order. |
