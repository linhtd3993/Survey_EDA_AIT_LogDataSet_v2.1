# Báo cáo trình bày AIT-LDS

Mở `ait_lds_survey_eda.html` bằng Chrome, Edge hoặc Firefox. HTML chứa đủ 8 phần,
11 biểu đồ nhúng và phụ lục 74 mục A/B/C; không cần server hay kết nối mạng.
Nút **In / Lưu PDF** mở hộp thoại in. Phụ lục tự mở khi in để không bỏ sót nội dung.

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
cập nhật `expected_runs` trong script rồi tạo lại HTML. SHA-256 nguồn và hình nhúng
được đọc lại mỗi lần tạo. Không dùng script này để thay đổi kết quả EDA.

## Nội dung 8 phần

1. Tóm tắt điều hành và quyết định sử dụng.
2. Dataset, phạm vi resource, actor và thời gian.
3. Quy trình và vai trò nhóm file.
4. EDA A: cấu trúc, chất lượng và giới hạn toàn corpus.
5. EDA B: tập trung hoạt động, failure, novelty, phiên và missingness.
6. EDA C: bốn feature, coverage, phân phối, tương quan, ổn định, replay.
7. Mức phù hợp với từng nhu cầu HKDN.
8. Hạn chế, nguồn bằng chứng và phụ lục A/B/C.
