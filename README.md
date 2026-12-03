# AIT-LDS Survey và EDA

Repo cá nhân này lưu bản lab, bộ chạy tương thích Team 2 và báo cáo trình bày AIT-LDS v2.1.

## Nơi làm việc chính

- [`team2/`](team2/) là bản Practice Project dựa trên project Team 2 tại commit `4db8d6e`, cộng hai cấu hình AIT cần để tái lập Survey. Chạy lệnh pipeline từ thư mục này; mã xử lý, contract, mapping, notebook, kết quả và test nằm cùng một cây thư mục.
- [`reports/presentation/ait_lds_survey_eda.html`](reports/presentation/ait_lds_survey_eda.html) là báo cáo HTML cá nhân, được tạo từ kết quả trong `team2/`.
- [`legacy/`](legacy/) giữ notebook/lần chạy lab trước để đối chiếu; không dùng các kết quả cũ thay cho run hiện hành.

## Phạm vi kết quả hiện có

Các con số B/C hiện tại là trên `auth.log*` đã chuẩn hóa, không phải toàn bộ họ log AIT. EDA A kiểm kê rộng hơn, nhưng 31/44 mục còn `not_measured` trên toàn corpus vì chưa có parser/mapping cho các resource khác. `audit.log*` được khảo sát một phần nhưng chưa vào snapshot B/C; OpenVPN, DNS, CPU, Web và Email cần parser cùng grain riêng.

| Giai đoạn | Trạng thái và phạm vi |
|---|---|
| Survey | Manifest 8 archive và datasheet ở `team2/data/` và `team2/research/` |
| EDA 01 / A | 44 mục: 6 pass, 2 deviation, 5 not applicable, 31 not measured toàn corpus |
| EDA 02 / B | 18/23 mục đo trên development snapshot `auth.log*` |
| EDA 03 / C | 7/7 mục đo trên feature tạo từ snapshot `auth.log*` |
| Team 2 normalize | Hoàn tất `purpose=events`: 73.373 auth-log lines, 70.443 accepted, 2.930 rejected (3,993%), ngưỡng AIT ghi trong manifest là 5% |
| Team 2 research | `split/curate/freeze` chưa hoàn tất; normalize events không tạo annotation hay holdout nghiên cứu |

Phân biệt “đã có notebook và kết quả chạy” với “đã phân tích toàn bộ dataset”. Báo cáo phải nêu rõ resource, population và mẫu số của từng phép đo.

B/C hiện dùng snapshot AIT riêng tạo bởi `ait_eda.pipeline.build` (51.907 development events, 18.536 holdout events), không dùng snapshot `normalize` của Team 2 (70.443 events). Holdout đã từng được xem trong lab nên không phải blind evaluation.

## Chạy từ bản Team 2 trong repo cá nhân

Đọc [`team2/README.md`](team2/README.md), [`team2/docs/guides/workflow.md`](team2/docs/guides/workflow.md) và [`team2/data/README.md`](team2/data/README.md) trước khi ingest. Cài môi trường từ thư mục `team2/`:

```powershell
Set-Location team2
uv sync --locked --group analysis
```

Đặt 8 ZIP `*_no-pcaps.zip` vào `team2/data/landing/ait_lds/` hoặc cấu hình `ABSG_INPUT_ROOT` theo hướng dẫn của Team 2. ZIP, output, snapshot, khóa HMAC và cấu hình local không được commit. Mapping `mappings/ait_lds/auth_log.yaml` chạy bằng `--purpose events`; ngưỡng reject 5% được chọn theo kết quả đo 3,993%, không thay mặc định chung 1%. Đây chưa phải luồng research có split/curate/freeze.

Để tái lập Survey A, hai file `team2/configs/archives.csv` và `team2/configs/published_windows.csv` khai báo fingerprint archive và cửa sổ thời gian. Ba script Survey dùng cùng landing path; `inventory.py` đếm cả dòng timed, còn `verify.py` đối soát tổng dòng và annotation.

Ba notebook A/B/C có output nằm tại `team2/notebooks/eda/ait_lds/`. Bản sạch trong `source/` là input đã bỏ output/count; runner dùng nó để pin hash và truy vết kết quả JSON. Không xóa `source/` nếu chưa đổi quy trình provenance và tạo lại JSON.

## So sánh với dataset khác trong Team 2

Trong `team2/notebooks/eda/`, AIT, LANL và RBA đều có ba notebook 01–03. AIT có thêm ba notebook sạch trong `source/` vì runner ghim SHA-256 đầu vào; đây không phải ba phép EDA khác. AIT có 3 JSON kết quả và 25 hình latest-run. Reader, mapping, snapshot AIT, hai cấu hình inventory và test là phần riêng cần để chạy ZIP AIT; hai datasheet phụ giải thích resource scope và ngữ nghĩa record. Báo cáo tiến độ/lab dư so với cấu trúc chuẩn, được giữ trong nhánh cá nhân để tham khảo, không phải đầu ra bắt buộc nộp Team 2.

## Thay đổi trong bản Practice Project

- Bản gốc nhánh Team 2 tại `4db8d6e` có 167 file được theo dõi; bản cá nhân giữ các mã nguồn cần thiết. Một bản `data_integrity_audit.md` trùng byte với tài liệu đã lưu trong `legacy/` được loại khỏi thư mục báo cáo đang chạy.
- Sửa `inventory.py` để đếm đúng các dòng log có timestamp; sửa đường dẫn archive cũ sang `data/landing/ait_lds/` trong ba script Survey. Chạy lại Survey/verify trên đủ tám archive.
- Cập nhật notebook A/B/C, JSON và 25 hình theo lần chạy ngày 03/12; các hình/run cũ ngày 01/12 không đưa vào bộ hiện hành. Bản notebook `source/` giữ đầu vào sạch có hash để tái lập.
- Cập nhật report generator để ghi đúng mapping/reader Team 2 và phân biệt normalize `purpose=events` với snapshot AIT riêng dùng cho B/C.
- Hai file `configs/archives.csv` và `configs/published_windows.csv` được thêm vì Survey cần chúng nhưng nhánh Team 2 nguồn không có trong snapshot đã sao chép.
- Raw ZIP, normalized data, snapshot, khóa và thư mục scratch được giữ ở local/ignore; không đưa vào Git. `legacy/practice_pre_team2/` giữ bản lab cá nhân cũ để tra cứu.

Kiểm chứng lần chạy này: Survey/verify qua đủ 8 archive; Team 2 normalize `events` cân bằng 73,373 dòng = 70,443 accepted + 2,930 rejected; EDA A/B/C sinh 44/23/7 mục và 25 hình. Ruff qua; pytest ghi nhận 288 pass, 4 lỗi môi trường được cô lập và 5 ca liên quan chạy lại đều pass. Đây chưa phải luồng Team 2 `research` split/curate/freeze.

## Tạo lại báo cáo HTML

Từ thư mục gốc repo cá nhân:

```powershell
python scripts/build_presentation_html.py --source-root team2
```

Báo cáo là sản phẩm trình bày riêng, không thay notebook, report hoặc kết quả chuẩn trong `team2/reports/eda/ait_lds/`.
