# Data Quality Log

Mỗi flag trong JSON có đúng một dòng; không tự xóa raw record.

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
