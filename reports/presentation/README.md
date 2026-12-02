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

Báo cáo sử dụng bản Team 2 `data/eda-ait_lds-Linh` tại `4db8d6e`, với run A/B/C
`233006Z` / `233026Z` / `233033Z` của ngày 01/12/2026 UTC (02/12/2026 giờ Việt Nam).
Phần 8 ghi run ID đầy đủ, SHA-256 JSON và liên kết về notebook/tài liệu nguồn.
Kết quả này khác các run `ait-auth-v3` cũ trong `reports/eda/ait_lds/` của repo cá nhân.
Các file lab cũ được giữ nguyên.

Đây là tài liệu trình bày cá nhân. CI và nghiệm thu Team 2 được xác minh riêng.
HTML chưa được thêm vào PR #33 của Team 2.

## Tạo lại

Chạy từ gốc Practice Project với Python 3.12+ (chỉ dùng thư viện chuẩn):

```powershell
python scripts/build_presentation_html.py --source-root 'D:\CODE\HKND\CODE\team2_dev_for_ait\intern2_sgod_uth_2026_account_data_scientists_team2'
Start-Process '.\reports\presentation\ait_lds_survey_eda.html'
```

Đổi đường dẫn `--source-root` nếu máy khác. Cần ba JSON và các hình tương ứng trong
checkout Team 2; không cần raw ZIP, snapshot, khóa HMAC hoặc chạy lại EDA.

Generator giữ các run ID của bản trình bày này để tránh đưa số liệu mới vào phần
diễn giải cũ. Khi có run mới, cần rà lại nội dung, biểu đồ và số liệu trước khi
cập nhật `EXPECTED_RUNS` trong script rồi tạo lại HTML. SHA-256 nguồn và hình nhúng
được đọc lại mỗi lần tạo. Không dùng script này để thay đổi kết quả EDA.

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
