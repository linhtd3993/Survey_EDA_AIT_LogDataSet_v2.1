# Rà soát lab AIT để nộp vào HKDN Team 2

**Ngày rà soát:** 01/12/2026 (giờ Việt Nam)
**Repo lab:** `main` tại `bd9109a`; branch cần xem: `origin/toan` tại `70a8517` (cùng merge base `bd9109a`).
**Repo nhóm đối chiếu:** `origin/dev` tại `b187608`.
**Mục tiêu:** giữ bằng chứng Survey/EDA đã nghiệm thu của lab, chọn phần có giá trị từ `toan`, rồi chuẩn bị bộ file AIT tương thích với cách review của Team 2. Bảng dưới là kết quả kiểm tra mã và lịch sử Git, không tự chứng nhận một run mới của ba notebook trên `toan`.

## 1. Trạng thái hiện tại

| Nguồn | Đã có và kiểm được | Giới hạn hiện tại |
|---|---|---|
| `main` trước tập hợp | Lab độc lập gồm bộ đọc, kiểm kê, ghép nhãn, kiểm thời gian, notebook, Survey, EDA, nghiệm thu và 5 test đạt. Run `ait-v21-01` có 8 ZIP và artifact local; commit gốc `bd9109a` được lưu ở branch `Linh`. | Cấu trúc chưa theo bộ file `data/sources/`, `research/datasets/datasheets/`, `notebooks/eda/01–03`, `reports/eda/` của Team 2. Nghiệm thu là cho lab độc lập, không phải run của pipeline Team 2. |
| `origin/toan` | Thêm manifest/datasheet AIT, ba notebook 01–03 có output, báo cáo DOCX và tài liệu nghiên cứu. Có ba commit mới: `321f78f`, `50c4998`, `70a8517`. | Diff xóa 8 script và 2 test của `main`, bỏ ignore toàn thư mục `data/`, thêm nhiều file RBA/LANL/CERT không thuộc contribution AIT. Chưa có `reports/eda/ait_lds/report.md`, test cho notebook mới hay bằng chứng một run Team 2 có snapshot development. |
| HKDN `dev` | Team 2 có workflow, template, pipeline và ví dụ RBA/LANL để đối chiếu. | Tên file có mặt trong Git chưa đủ chứng minh run toàn nguồn; AIT cần thiết kế theo grain và giới hạn của chính dữ liệu này. |

`origin/toan` đi thẳng từ `main` và đi trước ba commit, nên Git có thể fast-forward về mặt đồ thị. **Không fast-forward nguyên branch:** nội dung hiện tại làm mất phần tái lập đã nghiệm thu của lab và mở rộng vùng dữ liệu được Git nhìn thấy.

## 2. Các điểm cần sửa trước khi coi là bộ nộp AIT

| Mức | Checklist | Bằng chứng đã thấy | Việc cần làm / điều kiện đạt |
|---|---|---|---|
| Chặn | G1, T5 | Diff `main...origin/toan` xóa `scripts/archive_manifest.py`, `download.py`, `extended_time.py`, `inventory.py`, `log_reader.py`, `profile_events.py`, `run_notebook.py`, `verify.py` và hai test. | Giữ nguyên mã/test lab gốc. Chỉ thay entry point khi đã có kiểm thử tương đương và chạy lại nghiệm thu. |
| Chặn | G3, F8 | `toan` bỏ dòng `/data/` khỏi `.gitignore`; chỉ thêm `*.zip`, `*.parquet`, `*.tmp`. Các loại dữ liệu/cache khác trong `data/` có thể hiện trong Git. | Giữ `/data/` hoặc dùng allowlist hẹp chỉ cho `data/README.md` và `data/sources/*.yaml`; kiểm `git check-ignore` và staged diff trước commit. |
| Chặn | B1, P2, C2 | Notebook 02 đọc trực tiếp `events_*.parquet` từ cache 01, có truy vấn `is_attack` và `NOT is_attack` trong phép đo hành vi. Notebook 03 cũng đọc cache này, dùng `is_attack` cho phân tích nhãn và split. | Tách annotation khỏi bảng event dùng để profiling; nếu làm EDA B/C theo Team 2, chỉ đọc development snapshot đã publish và protocol gắn run. Phân tích nhãn là tác vụ riêng, không dùng nhãn để xây baseline/feature. |
| Cao | D3, A2, R2 | 01 tuyên bố “một hàng = một bản ghi sự kiện chuẩn hóa” và nạp 8 họ nguồn; lab `main` đã nghiệm thu ở grain **dòng vật lý** trên 3.860 file văn bản, còn phân tích thời gian chỉ bao phủ 5 nhóm nguồn. | Ghi rõ tập con nào được parser mới chuyển thành event, số dòng vào/ra, lỗi, và không mang số liệu của tập con sang toàn corpus. Giữ số liệu `main` làm mốc đối soát đúng đơn vị. |
| Cao | A4, D3 | Datasheet/01 gán UTC cho toàn bộ nguồn và dùng `context.yml` để phân loại tài khoản; trong lab `main`, một số timestamp không có offset và nguyên nhân lệch DNS chưa xác minh. | Với từng parser, ghi bằng chứng timezone/độ phân giải và trạng thái unknown; `context.yml` là metadata mô phỏng, không phải bằng chứng actor hay feature có sẵn lúc chấm điểm. |
| Cao | S5, D5, R3 | Datasheet `toan` gọi một số câu hỏi phát hiện chiếm quyền/leo thang là `Suitable`, đồng thời nói log không gắn nhãn là nền giả lập. Nghiệm thu `main` chỉ kết luận AIT là nguồn bổ trợ và không có tập âm tính/ca ATO độc lập. | Hạ kết luận về đúng câu hỏi có bằng chứng; phân biệt `không có annotation` với benign đã xác minh. Không báo metric theo ca hoặc khả năng phát hiện sớm khi chưa có mốc và đơn vị độc lập. |
| Cao | F4–F7, T2–T3 | Ba notebook `toan` có output lưu, nhưng 02/03 có ô nạp cache không lưu execution count; không có JSON `results_a/b/c.json` và report Markdown theo Team 2 được track. | Chạy sạch từ kernel mới với input, config và run ID cố định; lưu kết quả/hình/report cùng một run. Xác minh output notebook khớp code hiện tại; không dùng output cũ làm bằng chứng chạy lại. |
| Vừa | S1–S3 | `toan` có manifest AIT 8 ZIP và datasheet; manifest dùng đường dẫn `landing/ait_lds/`, trong lab `main` ZIP đang ở `data/archives/`. | Quyết định bố trí input cho Team 2; đối chiếu 8 MD5/kích thước và SHA-256 local, rồi ghi hướng dẫn đặt dữ liệu. Không di chuyển/tải lại archive chỉ để làm tài liệu. |
| Vừa | F1, R1 | `toan` còn đưa vào manifest/datasheet RBA, LANL, CERT, template, research spec chung và báo cáo DOCX. | Với PR AIT, chọn riêng file AIT và nội dung thật sự cần; giữ tài liệu nguồn khác ở nhánh riêng. Bỏ notebook rút gọn trùng mục tiêu khỏi bộ nộp, hoặc ghi rõ nó là bản trình bày không phải pipeline chính. |
| Vừa | P1–P6, B/C | `toan` chưa có mapping AIT, test mapping, snapshot/publish, protocol AIT hay feature spec AIT; ba notebook đọc cache riêng. | Chốt contribution gồm Survey/EDA A hay cả pipeline/B/C. Nếu B/C chưa có đầu vào hợp lệ, ghi trạng thái chưa thực hiện và điều kiện mở; không tạo số đo tượng trưng. |

Các điểm trên là phát hiện để sửa, không có nghĩa toàn bộ nội dung `toan` phải bỏ. Manifest và datasheet có phần nghiên cứu hữu ích; các notebook có thể chứa phép đo đáng giữ sau khi kiểm lại dữ liệu và ngữ nghĩa.

## 3. Cách gộp chọn lọc vào `main`

**Giai đoạn tập hợp (01/12/2026):** đã giữ nguyên bộ file lab và chép bản gốc từ `toan` của manifest, datasheet, ba notebook EDA, báo cáo Survey DOCX và báo cáo EDA DOCX đầy đủ. Đây là tài liệu/mã nguồn để chỉnh theo checklist ở giai đoạn sau, chưa phải bộ nộp đã đạt chuẩn. Notebook vẫn ở thư mục `ait_lds_v2.1/`; tên thư mục, nội dung và output chưa được chuẩn hóa hoặc chạy lại.

1. Giữ branch `Linh` tại commit `bd9109a` làm mốc nghiệm thu lab độc lập. Dùng `main` của Practice làm nơi tập hợp và chỉnh bộ nộp HKDN; không merge hoặc cherry-pick nguyên ba commit `toan` vì commit thứ ba đổi `.gitignore`, và các commit trước xóa mã/test gốc.
2. Rà `data/sources/ait_lds.yaml` và `research/datasets/datasheets/ait_lds.md` đã tập hợp với báo cáo lab; thống nhất đường dẫn input, giấy phép và các claim. Chỉ đưa manifest/datasheet nguồn khác vào nếu có nhiệm vụ riêng.
3. Rà ba notebook `toan` đã tập hợp; giữ phép đo có ích trong code có test và notebook AIT theo cấu trúc Team 2. Tách dữ liệu nhãn, metadata mô phỏng và event; đối soát số liệu với `ait-v21-01`. Chưa lấy output đã lưu làm kết quả của code mới.
4. Viết `reports/eda/ait_lds/report.md` từ run mới, phân biệt `[S]` công bố, `[M]` đo trực tiếp, mẫu số/phạm vi và kết luận phù hợp HKDN. Link manifest, notebook, hình, Data Quality Log và giới hạn. Hai DOCX đã tập hợp là tài liệu tham khảo, không thay report có `run_id`.
5. Trước khi nộp vào repo HKDN: kiểm diff chỉ còn file AIT cần thiết, `git check-ignore` cho dữ liệu thật, test lab gốc + test mới, chạy notebook từ kernel mới trên phạm vi đã công bố và đối soát artifact. Tạo nhánh contribution từ `dev` của Team 2; không dùng `origin/toan` trực tiếp.

## 4. Việc đã làm trong lượt rà soát

- Đã đọc cả `main` và remote `toan`; fetch `toan` thành ref `origin/toan`, không thay `main`.
- Đã chạy lại 5 unit test của `main`: tất cả đạt.
- Đã tạo branch `data/ait-hkdn-readiness` từ `main` để lưu kết quả rà soát và các chỉnh sửa tiếp theo.
- Đã tạo và push branch `Linh` tại `bd9109a` để lưu bản lab độc lập. Đã tập hợp bảy file AIT mới từ `toan` trên branch tích hợp, không nhập thay đổi xóa script/test hoặc `.gitignore` của `toan`.
- Chưa chạy toàn corpus hoặc ba notebook `toan`; kết quả trong chúng chưa được tái kiểm trên máy này.
