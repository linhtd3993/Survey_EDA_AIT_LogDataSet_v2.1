---
source_id: ait_lds
document_type: eda_report
template_version: 1.3.1
run_date: 2026-12-01
notebooks: ../../../notebooks/eda/ait_lds/
datasheet: ../../../research/datasets/datasheets/ait_lds.md
source_manifest: ../../../data/sources/ait_lds.yaml
---

# EDA AIT-LDS v2.1 cho HKDN Team 2

## 0. Trạng thái và phạm vi

`source_id: ait_lds`; release `2.1`; tám archive `*_no-pcaps.zip`. Mốc lịch sử là lab độc lập `ait-v21-01` nghiệm thu 26/11/2026. Run intake mới **`ait-v21-hkdn-a-01`** đã chạy lại kiểm kê, ghép nhãn, định giờ, đối soát và notebook 01 trên tám ZIP; số tổng hợp khớp mốc lịch sử. Artifact chi tiết ở `outputs/runs/ait-v21-hkdn-a-01/` trên máy chạy. [Kết quả A theo schema Team 2](results_a.json) có run **`ait_lds-A-20261201T145640Z-bdc3a23cf76f`** và đã xử lý đủ 44 mục; 31 mục vẫn `not_measured`, vì vậy đây là hồ sơ khoảng trống có kiểm soát chứ chưa phải EDA A đạt toàn bộ. Đơn vị mặc định là dòng vật lý trong file văn bản.

| Giai đoạn | Trạng thái | Điều kiện mở tiếp |
|---|---|---|
| Survey | Đang rà claim theo manifest và số đo lab | Chốt timezone, nhãn và mức phù hợp từng câu hỏi |
| A: cấu trúc/chất lượng | Đủ 44 mã A1.1–A9 trong JSON schema 1.1.0: 6 `pass`, 2 `deviation`, 5 `not_applicable`, 31 `not_measured` | Hoàn thành parser/schema/time/holdout cho các mục còn mở; xử lý hai deviation trong Data Quality Log |
| B: hành vi | `not_measured` | Mapping AIT, development snapshot đã publish và protocol gắn snapshot |
| C: feature | `not_measured` | B hợp lệ, feature spec với cutoff/available-at và test leakage |

Lần tái kiểm trên máy này: 8/8 MD5 và 8/8 SHA-256 trong manifest nguồn khớp archive local; `verify.py` đối soát tám tập. Notebook 01 đã chạy từ kernel mới và ghi `results_a.recheck.json`; 02/03 chạy từ kernel mới để xuất trạng thái chặn, **không có phép đo B/C**. `scripts/build_results_a.py` dùng writer/validator chính thức của Team 2 để tạo JSON 44 mục; test cấu trúc kiểm lại danh sách mục, lý do status và fingerprint. Bản tổng hợp không chứa dòng log hay định danh gốc.

### Ma trận kết quả 44 mục

| Trạng thái | Số mục | Cách hiểu |
|---|---:|---|
| `pass` | 6 | Đã có phép đo phù hợp population và không thấy vi phạm theo rule đã ghi |
| `deviation` | 2 | Đã đo và phát hiện timestamp không đọc được hoặc nằm ngoài phạm vi; cần giữ dấu vết xử lý |
| `not_applicable` | 5 | Khái niệm/rule không tồn tại hoặc chưa được datasheet định nghĩa cho AIT |
| `not_measured` | 31 | Còn thiếu parser, schema, mapping, timezone, holdout hoặc snapshot; không được hiểu là đạt |

Chi tiết hành động, mục đích và việc còn lại theo từng nhóm nằm ở [ACTIONS.md](ACTIONS.md). Việc có đủ 44 mã đáp ứng yêu cầu bao phủ của checklist A5; việc 31 mục chưa đo vẫn giữ các cổng A/T/R ở trạng thái chưa hoàn thành.

## A. Cấu trúc và chất lượng: bằng chứng lab hiện có

| Câu hỏi | Kết quả `ait-v21-hkdn-a-01` (khớp lab cũ) | Phạm vi/giới hạn |
|---|---:|---|
| Đầu vào có đúng bản công bố? | 8/8 ZIP khớp kích thước và MD5 | Chỉ bản no-pcaps; `configs/archives.csv` và `outputs/archive_manifest.json` |
| Có bao nhiêu log? | 5.483 file thuộc `gather/<host>/logs/`, gồm 3.860 file văn bản và 1.623 file nhị phân | 261.402.985 dòng văn bản toàn file, cả ngoài mô phỏng; không phải số login/event chuẩn hóa |
| Nhãn nối được tới dòng nào? | 2.096.892/2.096.892 annotation tham chiếu hợp lệ; 6.284.252 lượt gán nhãn | Khóa gồm scenario, đường dẫn file, số dòng; nhiều nhãn trên một dòng; vắng annotation không chứng minh benign |
| Thời gian đo được? | 225.191.589 dòng thuộc năm nhóm có bộ định giờ; 194.048.283 trong mô phỏng, 28.077.729 ngoài, 3.065.577 không xác định | 36.211.396 dòng văn bản còn lại chưa có parser thời gian trong lab; timestamp thiếu offset cần bằng chứng cấu hình host |
| Tín hiệu tài khoản quan sát được? | 182.972/222.664 dòng audit trong mô phỏng có `acct` và loại sự kiện dùng được | `acct` chưa mặc nhiên là actor; 166 nhóm scenario–host–acct, không phải 166 người độc lập |

Nguồn số: [notebook 01 đã chạy](../../../notebooks/eda/ait_lds/01_structure_quality.ipynb), [JSON Team 2](results_a.json), [JSON tái kiểm](results_a.recheck.json), [EDA lab](../../../docs/eda_report.md), [Survey lab](../../../docs/survey_report.md) và [nghiệm thu](../../../docs/final_acceptance.md). Bảng chi tiết/manifest nằm trong `outputs/runs/ait-v21-hkdn-a-01/`; `outputs/` bị Git bỏ qua. [JSON lab cũ](results_a.lab.json) giữ để đối chiếu và không thay JSON schema Team 2.

### Đối chiếu Survey và quyết định cho HKDN

| Claim/câu hỏi | Phép kiểm | Quyết định |
|---|---|---|
| Tám archive, nhãn theo file/dòng | MD5 và kiểm tham chiếu toàn nguồn | Đủ bằng chứng cho intake và phân tích chất lượng |
| Mọi timestamp đều UTC | Kiểm theo parser, offset và cấu hình host | Chưa chấp nhận claim toàn nguồn; giữ `unknown` khi thiếu chứng cứ |
| Dòng không nhãn là âm tính chắc chắn | Kiểm phạm vi rule và nguồn không có nhãn | Không chấp nhận; dùng `unannotated` |
| Có thể đo hành vi account | Độ phủ `acct`, sự kiện audit/auth, thứ tự có điều kiện | Conditional trong cùng scenario–host; cần mapping actor/target |
| Có thể đánh giá ATO và báo nhầm thực tế | Kiểm ranh giới ca và tập âm tính độc lập | Not evaluable trên dữ liệu hiện có |

## B. Hành vi và ý nghĩa feature ứng viên

EDA B phải đọc development snapshot đã publish, không dùng cache có `is_attack` làm baseline. Bảng sau là kế hoạch đo, **không phải kết quả B**.

| Ứng viên | EDA cần giải thích | Điều kiện dùng cho HKDN | Trạng thái |
|---|---|---|---|
| Nhịp event xác thực theo account–host | Có lịch sử đủ dài, đủ timestamp và loại success/failure không? | Chỉ event trước cutoff, account có ngữ nghĩa đúng | Conditional |
| `su`/`sudo` và loại audit | Thao tác đặc quyền có liên kết tới actor hay chỉ target? | Mapping actor/target và privacy đã kiểm | Conditional |
| Loại event audit mới | Khác biệt so với lịch sử trước đó có ý nghĩa gì? | Warm-up, thứ tự và đồng thời được xử lý | Chỉ có phép đo hồi cứu lab |
| Mã session audit | Mã có tái sử dụng hoặc thiếu biên không? | Chứng minh ranh giới session | Chưa đủ điều kiện |
| DNS/HTTP volume | Host hoạt động khác thường ra sao? | Chỉ chuyển thành feature account khi có khóa nối được chứng minh | Tín hiệu host phụ trợ |

Feature địa lý, ASN, MFA và thiết bị quen thuộc: `not_applicable`, vì nguồn không có trường gốc. Không dùng annotation, `attacks.log`, `context.yml`, tên scenario hoặc thông tin tương lai làm feature. Những trường này chỉ phục vụ đánh giá hồi cứu và phân tầng phạm vi.

## C. Khả năng tính feature

`not_measured`: chưa có development snapshot, feature spec AIT, cutoff/available-at và test point-in-time. Chưa có cơ sở báo phân phối, độ ổn định hoặc khả năng chạy online. Cần hoàn thành B và các cổng này trước khi chạy lại `03_features.ipynb`.

## Phát hiện và Data Quality Log

| Mã | Phát hiện | Số lượng/mẫu số | Xử lý |
|---|---|---|---|
| AIT-01 | File nhị phân | 1.623/5.483 file | Kiểm kê byte, không đếm dòng |
| AIT-02 | Nguồn chưa có parser thời gian lab | 36.211.396/261.402.985 dòng văn bản | Giữ trong tổng kiểm kê, không đưa vào timeline |
| AIT-03 | Dòng ngoài mô phỏng | 28.077.729/225.191.589 dòng đã xét thời gian | Ghi riêng; không làm baseline trong cửa sổ |
| AIT-04 | Không xác định giờ | 3.065.577/225.191.589 dòng đã xét thời gian | Giữ `unknown`, không tự gán UTC |
| AIT-05 | Cặp audit cùng timestamp | 66.903 cặp liền kề | Không suy thứ tự trong cùng thời điểm |
| AIT-06 | Tham chiếu nhãn ngoài biên | 0/2.096.892 annotation | Tiếp tục kiểm khi parser/reader thay đổi |

## Kết luận

AIT là nguồn **bổ trợ có điều kiện** cho khảo sát hành vi xác thực và audit trên host Linux, kiểm chất lượng pipeline đa định dạng và đối chiếu nhãn hồi cứu. Bằng chứng hiện có chưa đủ để công bố feature account online, metric ATO, false positive thực tế hoặc tổng quát hóa qua tổ chức. Tiến độ tiếp theo được chặn tại 31 phép đo A còn mở, mapping/snapshot AIT và protocol holdout; không mở B/C chỉ vì JSON A đã có đủ 44 khóa. Quyết định này được cập nhật sau mỗi run có `run_id`, manifest và kết quả A/B/C tương ứng.
