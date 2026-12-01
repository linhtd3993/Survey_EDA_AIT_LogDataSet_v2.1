# Trạng thái nộp AIT vào HKDN Team 2

**Repo Practice, nhánh `data/ait-hkdn-submission`.** File này ghi cổng còn mở; `report.md` là nội dung khoa học, `results_a.json` là kết quả schema Team 2, còn `results_a.lab.json` và `results_a.recheck.json` là bằng chứng lab/chuyển tiếp. JSON Team 2 đã xử lý đủ 44 mục nhưng chưa chứng minh mọi phép đo hoàn tất.

| Cổng | Bằng chứng hiện có | Còn cần để đạt |
|---|---|---|
| G/S — nguồn và Survey | 8/8 ZIP khớp MD5 và SHA-256 local; manifest/datasheet đã đối chiếu với lab | Rà từng claim `[S#]`, timezone theo host/resource, quy tắc license khi chuyển repo |
| A — cấu trúc/chất lượng | Run `ait-v21-hkdn-a-01` toàn tám ZIP; JSON schema `1.1.0` đủ 44/44 mục và được validator Team 2 chấp nhận; 6 pass, 2 deviation, 5 không áp dụng, 31 chưa đo | Hoàn thành parser/schema/time/coverage/holdout cho 31 mục; đưa hai deviation vào Data Quality Log; notebook phải hiển thị phép đo gốc, không chỉ đọc JSON |
| P — mapping/publish | Chưa có mapping AIT | Chọn resource account có actor/target rõ, tách annotation, privacy/HMAC, test mapping, holdout/protocol, publish development snapshot và audit |
| B — hành vi | Notebook 02 canonical chạy và công bố `not_measured` | Chỉ đọc snapshot development; bỏ logic `is_attack` khỏi baseline, đo các trục phù hợp AIT và lưu `results_b.json` |
| C — feature | Notebook 03 canonical chạy và công bố `not_measured` | B hợp lệ, feature spec AIT với cutoff/available-at, test point-in-time, profiling và `results_c.json` |
| R/T — báo cáo, kiểm thử | `report.md`, `ACTIONS.md`, test lab và test cấu trúc JSON; notebook 01–03 canonical có trạng thái rõ | Rà report ↔ JSON ↔ hình ↔ manifest cùng run; chuyển phép đo vào notebook theo template; chạy test Team 2 trên nhánh từ `dev`; kiểm staged diff và privacy trước PR |

## Lệnh tái kiểm local

Từ gốc repo Practice, trong PowerShell, đặt `AIT_RUN_ID=ait-v21-hkdn-a-01`, rồi dùng `.venv/Scripts/python.exe` chạy theo thứ tự: `scripts/archive_manifest.py`, `scripts/inventory.py`, `scripts/profile_events.py`, `scripts/extended_time.py`, `scripts/verify.py`. `archive_manifest.py` ghi manifest đầu vào ở `outputs/archive_manifest.json`; các script còn lại ghi vào `outputs/runs/<AIT_RUN_ID>/`. Dữ liệu ZIP local ở `data/archives/`. Đặt `ABSG_TEAM2_ROOT` tới checkout Team 2 `origin/dev`, chạy `scripts/build_results_a.py`, rồi chạy `python -m unittest discover -s tests -v` và notebook 01 từ kernel mới. Không sửa tay `results_a.json`; không chạy lại cùng intake `run_id` sau khi sửa code, chọn ID mới để giữ lineage.

## Quyết định phạm vi

AIT hiện phù hợp **có điều kiện** cho phân tích xác thực và audit theo scenario–host–account; chưa phù hợp để khẳng định hiệu quả phát hiện ATO, tỷ lệ báo nhầm thực tế hay feature online. Feature ứng viên và ý nghĩa của từng phép EDA nằm trong datasheet và `report.md`. B/C chỉ được nâng từ `not_measured` khi cổng P có bằng chứng. Bộ file hiện tại chưa sẵn sàng để mở PR vào repo HKDN.
