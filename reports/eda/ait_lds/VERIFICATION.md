# Bằng chứng kiểm tra hồ sơ AIT

Mốc Team 2: `b187608`. Ngày kiểm: 02/12/2026 (Việt Nam). Snapshot: `ait-auth-v2` (`70.443` events từ `73.373` dòng `auth.log*` trên 8 ZIP; `51.907` development / `18.536` holdout; `contract_check`: 0 lỗi).

| Phần | Run | Kết quả |
|---|---|---|
| A | `ait_lds-A-20261201T180944Z-19a9bc580d9b` | 44 mục, 29 bảng, 4 PNG; 6 pass / 2 deviation / 5 not_applicable / 31 not_measured |
| B | `ait_lds-B-20261201T181003Z-fc9c3144a7a2` | 23 mục, 14 PNG; **18 measured / 5 not_applicable / 0 not_measured** trên `51.907` development events (`177` host-scoped `account_key`) |
| C | `ait_lds-C-20261201T181015Z-18381a9f1d84` | 7 mục, 7 PNG; **7 measured / 0 not_applicable / 0 not_measured**; C1 computable `51.610 / 51.907` (`99,43%`); C5 replay `1.000` units thật / `4.000` phép so sánh khớp `100%` (`mismatches = 0`, `seed = 271828`) |

## Lệnh và kết quả

- `ait_eda.pipeline.build(..., run_id='ait-auth-v2')`: tạo snapshot `outputs/pipeline/ait_lds/ait-auth-v2/` (bao gồm `746` Dovecot PAM authentication failures có đủ `user` và `rhost`).
- `scripts/run_submission.py --team2-root <Team2-project> --stages ABC --run-id ait-v21-hkdn-a-01`: cả 3 notebook `01/02/03` chạy từ kernel sạch, qua `validate` và `validate_notebook_outputs`.
- `python -m unittest discover -s tests -v`: **26/26 tests đạt** (gồm parser SSH + Dovecot PAM, behavior metrics, C5 replay 1.000 units, artifact lineage, figure bytes và count conservation).

## Giới hạn công bố

- `availability_status = unknown`: C5 chứng minh tính đúng đắn của **source-time replay** (`< source_event_time`), không chứng nhận vận hành online.
- Cả 8 scenario đã được khảo sát ở lab trước (`ait-v21-01`), nên `holdout` là partition tái lập (Conditional), không phải holdout chưa từng chạm tới.
- 31 mục `not_measured` ở EDA A phản ánh giới hạn thực tế của các family log ngoài `audit/auth` (Suricata, DNS, Apache, Exim) chưa có parser toàn corpus.
