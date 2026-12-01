# Tiến độ EDA B

Đánh giá đủ 23 mục và giải thích khả năng ứng dụng theo AIT. Chưa thực hiện phép đo hành vi trên development: thiếu mapping, holdout, snapshot publish và preregistration. File chạy hoàn tất là hồ sơ đánh giá cổng; phần thực nghiệm B chưa hoàn thành.

Run: `ait_lds-B-20261201T163746Z-ef79f5272915`. Schema: `1.1.0`.

| Mục | Câu hỏi | Trạng thái | Số bảng | Lý do / bằng chứng |
| --- | --- | --- | --- | --- |
| B1.1 | Khối lượng | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Số dòng auth/audit không phải số event của account. Cần event grain, account và outcome đã mapping. |
| B1.2 | Mức tập trung | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Không tính concentration/Gini trên tên acct thô khi namespace/actor chưa xác minh. |
| B1.3 | Độ dài lịch sử | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Lịch sử tài khoản cần identity nhất quán và snapshot development; tám scenario tách biệt. |
| B1.4 | Đột biến và điểm thay đổi | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Chuỗi thời gian thu thập ở A7 khác chuỗi hành vi account. Testbed 4–6 ngày không đủ lịch sử 7 ngày trước/sau theo template. |
| B1.5 | Ngoại lai | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Phân loại ngoại lai cần B1 và miền giá trị theo resource; hiếm không đồng nghĩa tấn công. |
| B2 | Quan hệ thực thể | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Chưa có quan hệ account-device/network có provenance; IP nội bộ không thay thiết bị/người. |
| B3.1 | Dựng phiên | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. ses chưa có bằng chứng biên phiên, mở/đóng hoặc quy tắc inactivity phù hợp. |
| B3.2 | Chuyển tiếp | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Audit type chưa ánh xạ action_type; tie giữa record cùng một thao tác không tạo thứ tự nhân quả. |
| B3.3 | Chuyển tiếp hiếm | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Cần tập chuyển tiếp đúng grain B3.2; không dùng nhãn để chọn cặp hiếm. |
| B3.4 | Yêu cầu, quyết định, kết quả | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Cần mapping stage requested/decided/completed theo record; res của audit chưa phải quyết định gateway. |
| B4 | Nhóm đồng cấp | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Chưa có thuộc tính role/phòng ban ở thời điểm event đã được xác minh; context.yml không tự là peer group. |
| B5.1 | Ổn định giữa hai cửa sổ | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Cần B1/B2 trên hai cửa sổ development; không lấy PSI của toàn log dị thể. |
| B5.2 | Khởi động lạnh | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Cần lịch sử account theo snapshot; ngưỡng warm-up không được chọn theo nhãn. |
| B5.3 | Ổn định giữa các phân đoạn | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Chưa có phân đoạn account được xác minh; scenario là ranh giới dữ liệu, không là role. |
| B6.1 | Số – số | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Cần các đại lượng B1/B2 đã đo đúng grain; không tương quan số dòng giữa family khác nhau. |
| B6.2 | Phân loại – phân loại | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Token audit res/type có thể phụ thuộc cấu trúc record; cần event mapping trước khi diễn giải là hành vi. |
| B6.3 | Đồ thị thực thể | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Chưa có event nối hai thực thể với identity được xác minh để dựng đồ thị. |
| B6.4 | Ghép đa nguồn | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Không nối log đa nguồn theo tên account hoặc IP thiếu namespace/provenance. |
| B6.5 | Độ bền của quan hệ | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Cần B6.1/B6.2 và các cửa sổ/phân đoạn hợp lệ trước kiểm độ bền. |
| B6.6 | Quan hệ phải có theo tài liệu | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Cần quan hệ trường được tài liệu xác định rõ; không áp phụ thuộc Country–ASN của RBA. |
| B7 | Cơ chế thiếu | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. A4 có thiếu theo record type ở audit; cơ chế thiếu hành vi cần snapshot và nhóm account hợp lệ. |
| B8 | Ứng viên pattern và feature | not_measured | 1 | Cần mapping account, snapshot và kết quả B1; chưa thể dùng độ phủ raw làm C1 Cần lịch sử trước cutoff, warm-up B5.2 và ánh xạ action_type Chứng minh actor/target và event grain trước phép đếm Kiểm mã và mở/đóng session theo từng loại record Cần khóa nối có provenance; không nối tùy ý bằng IP |
| B9 | Đầu ra cho các bước sau | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Downstream chưa được mở: mapping, holdout, snapshot, audit và B1–B7 còn thiếu. |

## Điều kiện mở phần thực nghiệm

Xem [protocol](../../../research/protocols/ait_lds.md). Phải chọn resource/identity có bằng chứng, đăng ký split, mapping và publish snapshot qua pipeline Team 2, cố định preregistration. C cần thêm B hợp lệ và spec đã chốt; prototype hiện chưa tích hợp mã chấm điểm của Team 2.
