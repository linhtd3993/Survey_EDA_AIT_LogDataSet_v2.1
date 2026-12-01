# Trạng thái chuẩn bị nộp AIT

Nhánh Practice: `data/ait-hkdn-submission`. Đối chiếu Team 2 `dev` tại `b187608`.

| Phần | Đã có | Điều kiện còn mở |
|---|---|---|
| Survey | Manifest/datasheet và ma trận feature theo AIT | Rà claim/source và ngữ nghĩa actor theo record type |
| EDA A | Notebook từng mục, 44 mục, bốn hình; đo mới toàn bộ audit/auth; JSON chính thức | 31 mục còn chưa đo toàn corpus; cache, parser family khác, A3.6 holdout |
| EDA B | Notebook 23 mục, JSON và ma trận lý do giữ/chặn/loại ứng viên | B thực nghiệm chưa đo: mapping AIT, holdout, snapshot publish, audit và preregistration |
| EDA C | Notebook 7 mục, JSON, feature spec prototype và code/test point-in-time | C thực nghiệm chưa đo: B hợp lệ, spec cố định, code scoring tích hợp và replay snapshot thật |
| Bộ nộp | report, progress riêng, summary, inventory và quality log | Chưa đủ để tuyên bố nộp trọn B/C hoàn tất; chưa mở PR |

## Chạy trong Practice

Chuẩn bị `.venv` theo `configs/requirements.txt`, đủ tám ZIP ở `data/archives/` và full-intake tại `outputs/runs/ait-v21-hkdn-a-01/`. Đây là artifact local không có trong Git. Clone mới cần chạy intake trước; không thể chỉ có notebook và JSON là tái lập phép đo trên raw.

Trong PowerShell ở gốc repo, đặt `AIT_RUN_ID` trước khi chạy intake bằng thứ tự:

```powershell
$env:AIT_RUN_ID = 'ait-v21-hkdn-a-01'
.\.venv\Scripts\python.exe scripts/archive_manifest.py
.\.venv\Scripts\python.exe scripts/inventory.py
.\.venv\Scripts\python.exe scripts/profile_events.py
.\.venv\Scripts\python.exe scripts/extended_time.py
.\.venv\Scripts\python.exe scripts/verify.py
```

Nếu thay code intake, chọn `AIT_RUN_ID` mới thay vì ghi đè bằng chứng cũ. `profile_events.py` là phân tích hồi cứu của lab cũ, không được coi là EDA B hoặc dùng output nhãn làm baseline.

Chuẩn bị checkout Team 2 có code `absg_data.eda.results`, đúng mốc đã đối chiếu. Dùng đường dẫn checkout đó làm `ABSG_TEAM2_ROOT`:

```powershell
# Thay giá trị này bằng đường dẫn checkout Team 2 trên máy chạy.
$env:ABSG_TEAM2_ROOT = '<checkout-Team2>/intern2_sgod_uth_2026_account_data_scientists_team2'
.\.venv\Scripts\python.exe scripts/run_submission.py
.\.venv\Scripts\python.exe scripts/write_submission_reports.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`run_submission.py` chạy mỗi notebook từ kernel mới, lưu output kể cả khi lỗi và validate JSON/hình bằng code Team 2. B/C hiện tạo hồ sơ evaluability và không có metric snapshot. CLI `build_results_a.py` giờ gọi notebook A; không sửa tay JSON hoặc completion marker.

Trong Team 2, khi được chuyển contribution, cần chuẩn hóa input layout (`landing/ait_lds`) và intake/cache theo workflow. Bản Practice còn dùng `data/archives` và full-intake `outputs`; đây là việc tích hợp còn mở, không gọi bộ này là drop-in đã nghiệm thu trong repo nhóm.

## Cách đọc và cập nhật

- [A_PROGRESS.md](A_PROGRESS.md), [B_PROGRESS.md](B_PROGRESS.md), [C_PROGRESS.md](C_PROGRESS.md): trạng thái theo item.
- [WORK_SUMMARY.md](WORK_SUMMARY.md): việc hoàn thành, mục đích và thứ tự còn lại.
- [SUBMISSION_FILES.md](SUBMISSION_FILES.md): file nào cần chuyển và đầu vào nào phải chuẩn bị.
- [QUALITY_LOG.md](QUALITY_LOG.md): quyết định cho mọi flag.

31 mục A chưa đo không đồng nghĩa AIT không phù hợp. Cần xử lý phần thiếu triển khai riêng với giới hạn vốn có của dữ liệu. AIT có tín hiệu bổ trợ audit/auth; chưa có bằng chứng cho model account online, metric ATO hay false positive SOC thực tế.
