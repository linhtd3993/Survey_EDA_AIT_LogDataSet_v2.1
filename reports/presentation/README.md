# Báo cáo trình bày AIT-LDS

Mở `ait_lds_survey_eda.html` bằng Chrome, Edge hoặc Firefox. HTML gồm 8 trang,
17 biểu đồ SVG vẽ từ bảng tổng hợp, 2 hình gốc và phụ lục 74 mục A/B/C.
Tất cả dữ liệu/hình/mã đều nhúng trong một file; không cần server hay kết nối mạng.
Nút **In / Lưu PDF** in toàn bộ 8 trang và 74 mục, kể cả khi đang lọc phụ lục.

## Cách trình bày và tương tác

- Sidebar chuyển giữa các trang; mỗi trang có kết luận, KPI, biểu đồ và hệ quả.
- Trang chất lượng: chọn scenario cho timestamp; chọn scenario/family cho dòng
  theo ngày. Bộ lọc chỉ đổi biểu đồ tương ứng, không đổi các KPI toàn nguồn.
- Trang feature: chọn feature để xem định nghĩa, phân vị, độ thưa và quyết định.
- Phụ lục: lọc A/B/C, trạng thái hoặc tìm câu hỏi; mở “Bằng chứng” xem lý do gốc.
- Rê chuột trên biểu đồ SVG để xem giá trị qua tooltip trình duyệt.

Không có bộ lọc role: snapshot AIT hiện chưa xác minh role theo thời điểm.
Không tạo bộ lọc development theo scenario khi bảng B/C chưa có breakdown đó.

## Nguồn kết quả

Báo cáo sử dụng bản Team 2 được lưu trong thư mục `team2/` của repo cá nhân,
được sao chép từ nhánh `data/eda-ait_lds-Linh` tại `4db8d6e`, với run A/B/C
`ait_lds-A-20261203T155512Z-85f32f2552f4`,
`ait_lds-B-20261203T155545Z-8ce510ba6d88` và
`ait_lds-C-20261203T155557Z-d82e5e0766a9` của ngày 03/12/2026 UTC.
Phần 8 ghi run ID đầy đủ, SHA-256 JSON và revision của repo cá nhân tại thời điểm
tạo HTML. Kết quả khác các run `ait-auth-v3` cũ trong `legacy/`.

Đây là tài liệu trình bày cá nhân. Notebook A/B/C và Team 2 normalize đã chạy local;
CI/review của Team 2 là quy trình riêng. HTML không thuộc bộ file chuẩn trong PR Team 2.

## Tạo lại

Chạy từ gốc Practice Project với Python 3.12+ (chỉ dùng thư viện chuẩn):

```powershell
python scripts/build_presentation_html.py --source-root 'team2'
Start-Process '.\reports\presentation\ait_lds_survey_eda.html'
```

Khi chạy ở thư mục gốc repo cá nhân, `team2/` là source root. Cần ba JSON và các
hình tương ứng trong thư mục này; không cần raw ZIP, snapshot hay khóa HMAC để dựng
lại riêng báo cáo HTML.

Generator ghim đúng ba run ID đã rà soát. Khi có run mới, cần rà lại nội dung,
biểu đồ và số liệu trước khi cập nhật `EXPECTED_RUNS` trong script rồi tạo lại HTML.
SHA-256 nguồn và hình nhúng được đọc lại mỗi lần tạo. Không dùng script này để
thay đổi kết quả EDA.

Giao diện/nội dung được lưu tại `dashboard.template.html`; script đọc JSON và
nhúng các bảng tổng hợp cần thiết. HTML là bản để mở/gửi; template là nguồn biên tập.

## Nội dung 8 trang

1. Tổng quan: sáu phát hiện chính và phân bố action/outcome.
2. Dataset và phương pháp: từ corpus đa nguồn tới snapshot auth.
3. Chất lượng: timestamp, ngoài cửa sổ, khối lượng intake theo ngày.
4. Hành vi nền: tập trung theo account, lifecycle phiên, khác biệt action.
5. Network và chuỗi: missingness, novelty, độ nhạy phiên, chuyển tiếp.
6. Feature: coverage, giá trị 0, phân vị, tương quan, PSI, source-time replay.
7. Quyết định: dùng AIT cho phần nào của HKDN và việc cần nghiên cứu thêm.
8. Phụ lục: kết quả có diễn giải, lý do gốc, nhóm file, giới hạn và provenance.
