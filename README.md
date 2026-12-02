# AIT-LDS Survey & EDA cho HKDN Team 2

Repository cá nhân này chuẩn bị phần đóng góp AIT-LDS v2.1 cho HKDN Team 2.
Bản hiện hành gồm Survey, EDA A/B/C, adapter `auth.log`, feature source-time
replay, kết quả machine-readable, hình và test. Không có model hoặc chỉ số ATO.

## Báo cáo HTML để trình bày

Mở [báo cáo Survey & EDA AIT-LDS](reports/presentation/ait_lds_survey_eda.html)
bằng trình duyệt: 8 trang theo phát hiện, 17 biểu đồ SVG, 2 hình gốc,
bộ chọn/lọc dữ liệu, phụ lục 74 mục và nút in/lưu PDF.
HTML dùng kết quả tích hợp Team 2 mới hơn tại `4db8d6e` (snapshot
`ait-auth-team2-v1`); các mục trạng thái lab bên dưới vẫn mô tả bản cá nhân cũ.
Xem [hướng dẫn và cách tạo lại](reports/presentation/README.md).

## Trạng thái hiện hành

| Phần | Kết quả |
| --- | --- |
| Survey | Manifest nguồn, datasheet, phạm vi resource và ngữ nghĩa record đã có |
| EDA A | 44 mục: 6 pass, 2 deviation, 5 not applicable, 31 not measured ở cấp toàn corpus; có 4 hình |
| EDA B | 23 mục: 18 measured, 5 not applicable, không còn not measured; có 14 hình |
| EDA C | 7/7 measured; C5 replay 1.000 đơn vị, 4.000 phép so sánh; có 7 hình |
| Snapshot | `ait-auth-v3`: 51.907 development và 18.536 holdout events |
| Tích hợp Team 2 | Còn cần reviewer chọn adapter stage hoặc mở rộng mapping reader cho ZIP syslog |

`not_applicable` là kết luận kỹ thuật có lý do: ví dụ AIT không có MFA hoặc
GeoIP thật. Nó không được đổi thành phép đo chỉ để tăng tỷ lệ hoàn thành.

## Cây thư mục

```text
ait_lds_survey_eda/
├── data/sources/                  # manifest nguồn; raw ZIP bị ignore
├── research/
│   ├── adapters/                  # đặc tả adapter syslog cục bộ
│   ├── datasets/                  # datasheet, resource scope, record semantics
│   ├── feature_specs/             # feature chọn từ EDA B
│   └── protocols/                 # split, exposure, source-time replay
├── src/ait_eda/                   # adapter, phép đo B, feature/replay C
├── notebooks/eda/ait_lds/         # 01–03 canonical, đã chạy
├── reports/eda/ait_lds/           # JSON, hình latest, báo cáo và quality log
├── scripts/                       # intake, tạo snapshot, chạy/validate notebook
├── tests/                         # test intake, parser, lineage, artifact, replay
├── configs/                       # metadata công bố + cấu hình local mẫu
└── legacy/                        # lab gốc, Toan reference, earlier runs; không nộp
```

## Kết luận dữ liệu

AIT phù hợp có điều kiện cho các câu hỏi về authentication/session/sudo trong
namespace `(scenario, host)`, độ mới của network/device và feature lịch sử theo
`source_event_time`. AIT không đủ để đánh giá ATO thực tế, MFA, impossible
travel, precision/recall của gateway hoặc hoạt động online vì thiếu ground truth
account-compromise độc lập và native `available_at`. Dòng không annotation
không được coi là benign.

Chi tiết nằm trong [datasheet](research/datasets/datasheets/ait_lds.md),
[protocol](research/protocols/ait_lds.md) và
[báo cáo EDA](reports/eda/ait_lds/report.md).

## Chuẩn bị môi trường

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r configs\requirements.txt
```

Tạo `configs/local_paths.json` từ `configs/local_paths.example.json`, hoặc đặt:

```powershell
$env:ABSG_TEAM2_ROOT = 'D:\path\to\intern2_sgod_uth_2026_account_data_scientists_team2'
```

Không commit `configs/local_paths.json`.

## Chuẩn bị Survey/EDA A từ raw local

Đặt đúng tám file `*_no-pcaps.zip` trong `data/archives/`. Có thể tải và kiểm
checksum theo metadata đã đăng ký:

```powershell
.\.venv\Scripts\python.exe scripts\download.py
.\.venv\Scripts\python.exe scripts\archive_manifest.py
$env:AIT_RUN_ID = 'ait-v21-hkdn-a-01'
.\.venv\Scripts\python.exe scripts\inventory.py
.\.venv\Scripts\python.exe scripts\extended_time.py
.\.venv\Scripts\python.exe scripts\profile_events.py
.\.venv\Scripts\python.exe scripts\verify.py
```

Các lệnh trên sinh inventory, totals và manifest dưới `outputs/`; tất cả bị
ignore vì chứa artifact lớn hoặc đường dẫn cục bộ.

## Tạo snapshot B/C

Mỗi `run_id` chỉ được xuất bản một lần. Không tái sử dụng tên snapshot cũ.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -c "from pathlib import Path; from ait_eda.pipeline import build; from ait_eda.runtime import resolve_team2_root; root=Path.cwd(); print(build(root, resolve_team2_root(root), 'ait-auth-v4'))"
```

Pipeline kiểm hash raw, giả danh hóa account/network/device bằng HMAC, kiểm tập
con contract/quality dùng cho adapter, ghi hash + row count cho CSV và cập nhật
`outputs/pipeline/ait_lds/current.json` nguyên tử. Khóa HMAC nằm dưới
`outputs/private/` và tuyệt đối không được nộp.

## Chạy EDA A/B/C và kiểm thử

```powershell
.\.venv\Scripts\python.exe scripts\prepare_submission_notebooks.py
.\.venv\Scripts\python.exe scripts\run_submission.py --stages ABC --run-id ait-v21-hkdn-a-01
.\.venv\Scripts\python.exe scripts\write_submission_reports.py
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`run_submission.py` tự tìm checkout Team 2 từ biến môi trường, file cấu hình
local hoặc vị trí checkout lân cận. Nó chạy từng notebook trong kernel sạch,
validate output inline và validate JSON theo writer Team 2.

## File nộp và file sinh ra

[SUBMISSION_FILES.md](reports/eda/ait_lds/SUBMISSION_FILES.md) là manifest dành
cho reviewer, phân biệt rõ:

- file cần đưa vào nhánh đóng góp Team 2;
- file được runner sinh và nên commit như kết quả EDA;
- snapshot/raw/key/config local không được commit;
- nội dung trong `legacy/` chỉ để đối chiếu, không nộp.

Đặc tả [AIT auth adapter](research/adapters/ait_lds_auth_log.yaml) không tự nhận
là mapping declarative đã hợp schema Team 2. AIT là ZIP syslog; Team 2 cần phê
duyệt adapter stage hoặc bổ sung reader trước khi hợp nhất vào pipeline chung.

## Quy tắc Git

Làm việc trên nhánh cá nhân. Trước khi chuyển file sang repository nhóm, tạo
nhánh mới từ `origin/dev`, chỉ chép các file trong manifest nộp, chạy test ở mốc
Team 2 hiện hành và mở PR vào `dev`. Không push trực tiếp vào `dev`/`master` và
không đưa raw data, output local hoặc secret vào Git.
