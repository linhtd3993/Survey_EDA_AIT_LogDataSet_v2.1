# Tiến độ EDA C

Đánh giá đủ 7 mục và từng feature ứng viên. Có feature spec prototype và code point-in-time được kiểm fixture; chưa có feature profiling/C5 trên snapshot thật. Phần thực nghiệm C chưa hoàn thành.

Run: `ait_lds-C-20261201T163748Z-b2ffa73c88c4`. Schema: `1.1.0`.

| Mục | Câu hỏi | Trạng thái | Số bảng | Lý do / bằng chứng |
| --- | --- | --- | --- | --- |
| C1 | Khả năng tính | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Không có population đơn vị chấm từ development; tỷ lệ có acct trên raw không thay tỷ lệ tính feature. |
| C2 | Phân phối | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Chưa có feature thực đo; không vẽ phân phối giả từ fixture. |
| C3 | Trùng lặp | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Chưa có bảng feature cùng đơn vị chấm; không suy trùng lặp từ tên/công thức. |
| C4 | Độ ổn định | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Cần feature thật trên hai cửa sổ development; testbed ngắn không chứng minh ổn định dài hạn. |
| C5 | Kiểm tra point-in-time | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Thiếu available_at và snapshot. Test fixture của prototype không thay replay ít nhất 1.000 đơn vị chấm thật. |
| C6 | Giải thích được và chuyển được | not_measured | 1 | Cần mapping account, snapshot và kết quả B1; chưa thể dùng độ phủ raw làm C1 Cần lịch sử trước cutoff, warm-up B5.2 và ánh xạ action_type Chứng minh actor/target và event grain trước phép đếm Kiểm mã và mở/đóng session theo từng loại record Cần khóa nối có provenance; không nối tùy ý bằng IP |
| C7 | Đầu ra cho các bước sau | not_measured | 0 | Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo. Chưa có feature được chứng nhận để chuyển signal/model/dashboard; giữ nguyên cổng Evaluability. |

## Điều kiện mở phần thực nghiệm

Xem [protocol](../../../research/protocols/ait_lds.md). Phải chọn resource/identity có bằng chứng, đăng ký split, mapping và publish snapshot qua pipeline Team 2, cố định preregistration. C cần thêm B hợp lệ và spec đã chốt; prototype hiện chưa tích hợp mã chấm điểm của Team 2.
