# Bằng chứng kiểm tra hồ sơ AIT

Ngày kiểm: 02/12/2026 (Việt Nam). Mốc Team 2 tham chiếu: `b187608`.
Snapshot local: `ait-auth-v3`, gồm `70.443` events từ `73.373` dòng
`auth.log*` trên 8 ZIP (`51.907` development / `18.536` holdout).

| Phần | Run | Kết quả |
| --- | --- | --- |
| A | `ait_lds-A-20261201T212454Z-5e9052c79c1e` | 44 mục, 4 PNG; 6 pass / 2 deviation / 5 not applicable / 31 not measured |
| B | `ait_lds-B-20261201T212516Z-0b5ec52c3660` | 23 mục, 14 PNG; 18 measured / 5 not applicable / 0 not measured |
| C | `ait_lds-C-20261201T212523Z-34ac7e8519d5` | 7/7 measured, 7 PNG; C5 1.000 units / 4.000 comparisons, 0 mismatch |

## Kiểm tra đã chạy

- `pipeline.build(..., 'ait-auth-v3')`: publish snapshot mới, không ghi đè;
  manifest có hash, size và row count cho development/holdout.
- `scripts/run_submission.py --stages ABC --run-id ait-v21-hkdn-a-01`: ba
  notebook chạy bằng kernel sạch, qua JSON và inline-output validator Team 2.
- `python -m unittest discover -s tests -v`: 29/29 test đạt.
- `ruff format` áp dụng cho `src/`, `scripts/`, `tests/`; `ruff check` đạt.
- Artifact test đối chiếu completion marker, parent fingerprint, PNG inline với
  file, quality flags và snapshot lineage.

## Giới hạn công bố

- C5 chỉ chứng minh source-time replay với cutoff chặt; không chứng nhận online.
- Holdout không phải blind evaluation vì tám scenario đã được xem ở lab cũ.
- 31 mục A chưa đo toàn corpus phản ánh resource/family không có parser phù hợp;
  không được đổi thành pass bằng số đo của riêng audit/auth.
- Adapter ZIP syslog chưa phải mapping declarative đã qua schema Team 2; cần
  reviewer chọn adapter stage hoặc mở rộng mapping reader trước khi merge.
