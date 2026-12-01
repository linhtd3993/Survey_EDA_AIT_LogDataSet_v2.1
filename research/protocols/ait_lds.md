# Protocol AIT: intake và cổng EDA B/C

Version: 0.1.0. Trạng thái: `blocked_pending_mapping_and_development_snapshot`.
Mốc đối chiếu Team 2: `b187608`. Không phải protocol đã được nhóm duyệt.

## Câu hỏi và phạm vi

AIT có đủ trường để mô tả hành vi xác thực/audit theo account–host trong từng scenario không?
EDA A đọc toàn bộ inventory tám ZIP và đo chi tiết toàn bộ audit/auth (không lấy mẫu).
Các log khác giữ inventory/thời gian theo mức parser đã có. Không kết luận schema audit đại diện cho DNS/HTTP/Suricata.

## Cổng trước B

1. Chọn loại record và xác minh vai trò actor/target của `acct`, `uid`, `auid` theo từng loại; không dùng chung một quy tắc cho mọi audit record.
2. Mapping đúng contract Team 2, bảo vệ định danh, tách annotation khỏi event; test record lỗi và timestamp/namespace.
3. Đăng ký holdout của AIT theo workflow trước khi xem hành vi. Lab cũ đã xem toàn corpus: phải công bố exposure này; không thể gọi cùng corpus là holdout chưa từng xem.
4. Chạy ingestion/validation/split/publish và audit bằng pipeline Team 2; cố định development snapshot và preregistration manifest.
5. Hoàn thành cổng A đối với resource được chọn. Không yêu cầu mọi log phụ trợ đều chuẩn hóa trước khi chọn một resource, nhưng phải khai báo phạm vi.

Chưa đủ cổng: notebook 02 tạo kết quả đánh giá khả năng thực hiện, mọi metric B1–B7 giữ `not_measured` với lý do cụ thể. Không đọc raw để thay snapshot.

## Cổng trước C

B hợp lệ; feature spec cố định dựa trên kết quả B; mã feature dùng chung; thời gian khả dụng có bằng chứng hoặc giả định được ghi rõ và duyệt trong protocol.
Chưa đủ cổng: notebook 03 đánh giá từng ứng viên, xuất lý do và điều kiện mở. Test fixture không thay cho C5 trên ít nhất 1.000 đơn vị thật của snapshot.

## Giới hạn và quy tắc phân tích

- Không dùng label, lịch tấn công, tên scenario hoặc metadata điều phối làm predictor.
- Không gộp namespace account giữa host/scenario chưa chứng minh là cùng thực thể.
- Không dựng session chỉ từ `ses`; không suy outcome của login từ mọi `res` trong audit.
- Phân tích thời gian theo biểu diễn mô phỏng và bằng chứng timezone của từng resource.
- Tần suất auth/audit là ứng viên mô tả; không chứng minh ATO, recall hay false positive thực tế.
- Không chọn window/threshold theo nhãn. Các window trong spec hiện là tham số prototype để kiểm code, chưa là lựa chọn mô hình.

## Tái kiểm và thay đổi protocol

Notebook 02/03 lưu checksum protocol, parent results A, feature spec và mã feature.
Khi có snapshot, phải tăng version và chạy pipeline tương ứng; hồ sơ hiện tại không tự mở cổng chỉ vì xuất hiện một file Parquet.
