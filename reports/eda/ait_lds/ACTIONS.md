# Hành động và mục đích của EDA A 44 mục

Tài liệu này đối chiếu `AIT_CONTRIBUTION_QUALITY_CHECKLIST.md` với `results_a.json`. Nó giải thích việc đã làm và lý do của từng nhóm; không thay thế JSON hay báo cáo khoa học. `execution_status: completed` nghĩa là writer Team 2 đã xử lý đủ 44 mã A1.1–A9, **không có nghĩa 44 phép đo đều đạt**.

## Quy trình tạo và kiểm

| Hành động | Mục đích | Bằng chứng |
|---|---|---|
| Đọc đúng danh sách 44 mục từ template trên Team 2 `origin/dev` tại `b187608` | Không tự đặt tên mục hoặc dùng schema cũ | Bản template được writer lưu trong `runs/<run_id>/inputs/template.md` |
| Dùng `absg_data.eda.results.Run` của Team 2 để ghi và `finish()` để validate | Bảo đảm khóa, status, bảng, mẫu số, flag và reference theo schema `1.1.0` | `scripts/build_results_a.py`, `results_a.json` |
| Băm lại SHA-256 của cả tám ZIP và so với manifest | Xác định đúng input trước khi dùng số liệu | A1.1–A1.2; 8/8 checksum khớp |
| Tái dùng bảng của full intake `ait-v21-hkdn-a-01` | Giữ số liệu truy vết về tám archive, không viết tay từ báo cáo cũ | `outputs/runs/ait-v21-hkdn-a-01/manifest.json`, `totals.csv`, `extended_quality.csv` |
| Gắn `not_measured`/`not_applicable` có lý do thay vì tạo số giả | Thực hiện checklist A5, D3 và D5: phép đo phải phù hợp grain AIT | Lý do có cấu trúc trong từng item của `results_a.json` |
| Thêm test cấu trúc độc lập | Phát hiện thiếu mã, status không hợp lệ hoặc fingerprint đầu vào lệch | `tests/test_results_a.py` |

## Trạng thái theo nhóm và ý nghĩa

| Nhóm | Mục tiêu đối với AIT | Hành động/kết quả hiện tại | Việc còn lại để nâng chất lượng |
|---|---|---|---|
| A1 — file và cache | Chứng minh đúng tám gói, đúng bản phát hành và đầu đọc/cache có kiểm soát | A1.1, A1.2, A1.4 `pass`; A1.3 và A1.5 `not_measured` | Kiểm UTF-8/delimiter/header/lỗi theo resource; chỉ tạo cache canonical khi có đối soát dòng nguồn ↔ record |
| A2 — schema và trường | Biết tên, kiểu, token, định danh, missing và phân phối theo từng resource | A2.1–A2.6 `not_measured` vì intake hiện mới ở grain file/dòng vật lý | Viết parser/profile riêng cho audit, auth, Suricata, DNS/Logstash và các family khác; không gộp schema dị thể |
| A3 — thực thể, khóa, liên kết, holdout | Xác định actor/target, khóa và khả năng chia development/holdout | A3.5 `pass` cho 2.096.892/2.096.892 annotation; A3.2–A3.3 `not_applicable`; A3.1, A3.4, A3.6 `not_measured` | Chứng minh namespace account, quan hệ liên file và đơn vị ca độc lập trước khi thiết kế split |
| A4 — dữ liệu thiếu | Đo missing đúng trên các field có schema | A4.1–A4.3 `not_measured` | Hoàn thành A2 trước; sau đó đo theo resource và nhóm so sánh hợp lệ |
| A5 — miền, nhất quán, trùng, artifact | Phát hiện giá trị sai và dấu vết tổng hợp mà không nhầm dòng với event | A5.3, A5.6 `not_applicable`; A5.1, A5.2, A5.4, A5.5 `not_measured` | Định nghĩa rule/parser theo resource và phân biệt trùng vật lý với trùng ngữ nghĩa |
| A6 — thời gian | Xác định timestamp đọc được, đơn vị, timezone, phạm vi và phép phân tích được phép | A6.1, A6.5 `deviation`; A6.2, A6.9 `pass`; A6.10 `not_applicable`; còn lại `not_measured` | Bổ sung bằng chứng timezone/độ phân giải, thứ tự/tie theo file, observed/available time; giữ dòng ngoài cửa sổ và unknown tách riêng |
| A7 — coverage/drift | Biết độ phủ theo ngày/file/tháng/thực thể và thay đổi cấu trúc | A7.1–A7.6 `not_measured` | Chỉ đo sau A2/A4/A6; phân tầng theo testbed, host và source, không áp PSI lên dòng dị thể |
| A8 — đối chiếu Survey | Kiểm claim nguồn bằng phép đo và ghi claim chưa chứng minh | `not_measured` tổng thể: archive/label join có bằng chứng, timezone và mức sẵn sàng feature chưa có | Hoàn thành bảng timezone và actor/negative/holdout; cập nhật datasheet nếu bằng chứng làm thay đổi claim |
| A9 — đầu ra downstream | Quyết định có đủ điều kiện cho contract, mapping và holdout hay chưa | `not_measured`: đã có inventory/label join nhưng thiếu schema, actor/target, privacy và split | Không mở pipeline/B/C cho tới khi các đầu ra thiếu được giải quyết hoặc Team 2 duyệt dừng |

## Cách đọc kết quả

- `pass`: phép đo đã chạy và không thấy vi phạm theo rule đã khai báo; không tự mở rộng kết luận ra ngoài population.
- `deviation`: phép đo đã chạy và tìm thấy vấn đề cần quyết định, không đồng nghĩa script lỗi.
- `not_applicable`: mục không có khái niệm tương ứng trong AIT/datasheet hiện tại.
- `not_measured`: cần thêm parser, schema, mapping, snapshot hoặc bằng chứng; đây là việc còn mở, không phải “đạt”.

Theo checklist, file hiện giải quyết phần cấu trúc của A5/A7/T3 và công bố khoảng trống theo D5/R3. Nó chưa đủ để đánh dấu toàn bộ EDA A đạt: 31 mục còn `not_measured`, và hai `deviation` thời gian phải được giữ trong Data Quality Log.
