# Data Quality Log

Mỗi flag trong JSON có một dòng. `danh_dau` không xóa input; loại khỏi baseline chỉ thực hiện theo protocol ở pipeline sau này.

| id | Mục | Vấn đề | Số lượng | Mẫu số | Quyết định | Lý do |
| --- | --- | --- | --- | --- | --- | --- |
| A5.4.audit_auth_duplicate_lines | A5.4 | Repeated physical line content within audit/auth files | 331 | 295943 | giu_nguyen | Keep as observed; a repeated log line is not proof of a duplicate business event. |
| A6.1.timestamp_parse_fox | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 385767 | 29323438 | danh_dau | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.1.timestamp_parse_harrison | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 393547 | 28855039 | danh_dau | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.1.timestamp_parse_shaw | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 448782 | 32182480 | danh_dau | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.1.timestamp_parse_wardbeck | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 379994 | 27222363 | danh_dau | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.1.timestamp_parse_wheeler | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 380235 | 27532704 | danh_dau | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.1.timestamp_parse_wilson | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 456020 | 34420173 | danh_dau | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.1.timestamp_parse_russellmitchell | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 314293 | 23168187 | danh_dau | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.1.timestamp_parse_santos | A6.1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. | 306939 | 22487205 | danh_dau | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.5.outside_simulation | A6.5 | Có log trước/sau cửa sổ mô phỏng; loại khỏi baseline trong cửa sổ. | 28077729 | 225191589 | danh_dau | Có log trước/sau cửa sổ mô phỏng; loại khỏi baseline trong cửa sổ. |
| A6.5.unknown_time | A6.5 | Có dòng chưa xác định được timestamp; giữ unknown. | 3065577 | 225191589 | danh_dau | Có dòng chưa xác định được timestamp; giữ unknown. |
| A6.7.audit_auth_timestamp_ties | A6.7 | Audit/auth records with non-unique timestamp within a file | 235359 | 295943 | giu_nguyen | Keep; multiple records may describe one operation. Do not infer fine-grained causal order. |
