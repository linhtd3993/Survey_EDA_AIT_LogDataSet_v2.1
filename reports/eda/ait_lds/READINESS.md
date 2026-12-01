# Trạng thái nộp AIT vào HKDN Team 2

**Repo Practice, nhánh `data/ait-hkdn-submission`.** File này ghi cổng còn mở; `report.md` là nội dung khoa học, hai JSON `results_a.lab.json` và `results_a.recheck.json` là bằng chứng số đo. Không coi các JSON chuyển tiếp là `results_a.json` theo template Team 2.

| Cổng | Bằng chứng hiện có | Còn cần để đạt |
|---|---|---|
| G/S — nguồn và Survey | 8/8 ZIP khớp MD5 và SHA-256 local; manifest/datasheet đã đối chiếu với lab | Rà từng claim `[S#]`, timezone theo host/resource, quy tắc license khi chuyển repo |
| A — cấu trúc/chất lượng | Run `ait-v21-hkdn-a-01` toàn tám ZIP; `verify.py` đạt; notebook 01 chạy sạch; tổng số khớp run `ait-v21-01` | Phủ đủ 44 mục A1–A9 của template 1.1.0, JSON `results_a.json` đúng schema, Data Quality Log cùng run, test parser theo từng resource; không dùng số tổng hợp thay cho phép đo chưa có |
| P — mapping/publish | Chưa có mapping AIT | Chọn resource account có actor/target rõ, tách annotation, privacy/HMAC, test mapping, holdout/protocol, publish development snapshot và audit |
| B — hành vi | Notebook 02 canonical chạy và công bố `not_measured` | Chỉ đọc snapshot development; bỏ logic `is_attack` khỏi baseline, đo các trục phù hợp AIT và lưu `results_b.json` |
| C — feature | Notebook 03 canonical chạy và công bố `not_measured` | B hợp lệ, feature spec AIT với cutoff/available-at, test point-in-time, profiling và `results_c.json` |
| R/T — báo cáo, kiểm thử | `report.md`, 6 unit test đạt, notebook 01–03 canonical đều chạy từ kernel mới | Rà report ↔ JSON ↔ hình ↔ manifest cùng run; chạy test Team 2 trên nhánh từ `dev`; kiểm staged diff và privacy trước PR |

## Lệnh tái kiểm local

Từ gốc repo Practice, trong PowerShell, đặt `AIT_RUN_ID=ait-v21-hkdn-a-01`, rồi dùng `.venv/Scripts/python.exe` chạy theo thứ tự: `scripts/archive_manifest.py`, `scripts/inventory.py`, `scripts/profile_events.py`, `scripts/extended_time.py`, `scripts/verify.py`. `archive_manifest.py` ghi manifest đầu vào ở `outputs/archive_manifest.json`; các script còn lại ghi vào `outputs/runs/<AIT_RUN_ID>/`. Dữ liệu ZIP local ở `data/archives/`. Cuối cùng chạy `python -m unittest discover -s tests -v` trong `.venv` và notebook 01 từ kernel mới. Không chạy lại cùng `run_id` sau khi sửa code; chọn ID mới để giữ lineage.

## Quyết định phạm vi

AIT hiện phù hợp **có điều kiện** cho phân tích xác thực và audit theo scenario–host–account; chưa phù hợp để khẳng định hiệu quả phát hiện ATO, tỷ lệ báo nhầm thực tế hay feature online. Feature ứng viên và ý nghĩa của từng phép EDA nằm trong datasheet và `report.md`. B/C chỉ được nâng từ `not_measured` khi cổng P có bằng chứng. Bộ file hiện tại chưa sẵn sàng để mở PR vào repo HKDN.
