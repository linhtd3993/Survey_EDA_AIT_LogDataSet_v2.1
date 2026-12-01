# Tiến độ EDA A

Kiểm chất lượng input và khả năng quan sát trường theo loại log. Đã đo thêm toàn bộ audit/auth; các family khác còn thiếu parser/schema. Số not_measured không giảm vì không nâng kết quả tập con thành kết quả toàn nguồn.

Run: `ait_lds-A-20261201T153517Z-6b99a8107920`. Schema: `1.1.0`.

| Mục | Câu hỏi | Trạng thái | Số bảng | Lý do / bằng chứng |
| --- | --- | --- | --- | --- |
| A1.1 | Danh mục file | pass | 1 | Xem population và bảng trong notebook |
| A1.2 | Checksum | pass | 1 | Xem population và bảng trong notebook |
| A1.3 | Định dạng và kết quả đọc | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A1.4 | Đối chiếu số bản ghi với tài liệu | pass | 1 | Xem population và bảng trong notebook |
| A1.5 | Bản cache | not_measured | 0 | Chưa có cache Parquet canonical trong data/cache/ait_lds và chưa có đối soát một-một giữa dòng nguồn với cache. |
| A2.1 | Đối chiếu tên trường | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A2.2 | Kiểu thực tế | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A2.3 | Token của trường không phải định danh | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A2.4 | Hồ sơ trường định danh | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A2.5 | Token rỗng theo quy ước | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A2.6 | Hồ sơ phân phối của trường số | not_measured | 0 | Chưa có field profile đầy đủ cho mọi resource. Audit/auth có bằng chứng tập con ở các mục tương ứng. |
| A3.1 | Thực thể | not_measured | 0 | Đã đếm host và nhóm scenario-host-acct, nhưng A2.4 chưa xác nhận đầy đủ trường định danh và namespace trên mọi resource. |
| A3.2 | Loại tài khoản | not_applicable | 0 | Datasheet không định nghĩa loại tài khoản production có thể suy trực tiếp từ event; context.yml là metadata mô phỏng, không phải rule account type tại thời điểm chấm. |
| A3.3 | Khóa bản ghi | not_applicable | 0 | Log nguồn không có khóa bản ghi chung; định danh intake là scenario + đường dẫn nguồn + số dòng vật lý (file_record). |
| A3.4 | Liên kết giữa các file | not_measured | 0 | Có nhiều file nhưng chưa có mapping chứng minh trường định danh cùng nghĩa và quan hệ cha-con giữa các resource. |
| A3.5 | Liên kết nhãn với dữ liệu | pass | 1 | Xem population và bảng trong notebook |
| A3.6 | Kiểm tra quy tắc holdout | not_measured | 0 | Chưa có quy tắc holdout AIT được đăng ký; annotation theo dòng và tám scenario chưa chứng minh là các ca ATO độc lập để tính độ đủ mẫu. |
| A4.1 | Tỷ lệ thiếu theo trường | not_measured | 2 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A4.2 | Mẫu thiếu đồng thời | not_measured | 2 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A4.3 | Cơ chế thiếu | not_measured | 0 | Cơ chế thiếu được đánh giá ở B7 sau khi có development snapshot và nhóm so sánh hợp lệ. |
| A5.1 | Miền giá trị | not_measured | 0 | Chưa có parser và miền giá trị theo từng trường/resource để kiểm toàn corpus. |
| A5.2 | Định dạng định danh | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A5.3 | Quy tắc nhất quán | not_applicable | 0 | Datasheet chưa công bố quy tắc nhất quán giữa các trường/event đủ cụ thể để thực thi. |
| A5.4 | Trùng lặp | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A5.5 | Artifact tổng hợp đã công bố | not_measured | 0 | Datasheet mô tả môi trường tổng hợp nhưng chưa định nghĩa danh mục artifact và rule máy đọc để đếm theo record. |
| A5.6 | Trùng ngữ nghĩa | not_applicable | 0 | Datasheet chưa định nghĩa tổ hợp trường biểu diễn cùng một sự việc tại nhiều điểm thu. |
| A6.1 | Đọc timestamp | deviation | 1 | Một phần dòng trong năm nhóm đã xét không đọc được timestamp. |
| A6.2 | Đơn vị của timestamp dạng số | pass | 1 | Xem population và bảng trong notebook |
| A6.3 | Múi giờ | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A6.4 | Độ phân giải | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A6.5 | Phạm vi | deviation | 1 | Có log trước/sau cửa sổ mô phỏng; loại khỏi baseline trong cửa sổ. Có dòng chưa xác định được timestamp; giữ unknown. |
| A6.6 | Thứ tự | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A6.7 | Trùng thời điểm | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A6.8 | Các mốc thời gian có trong dữ liệu | not_measured | 1 | No independently verified collection/availability timestamp. |
| A6.9 | Phân tích thời gian được phép ở giai đoạn B | pass | 1 | Xem population và bảng trong notebook |
| A6.10 | Nhất quán thời gian giữa các file | not_applicable | 0 | Datasheet chưa công bố quan hệ thứ tự bắt buộc giữa các file để kiểm vi phạm liên nguồn. |
| A7.1 | Khối lượng theo ngày | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A7.2 | Khoảng thời gian của từng file | not_measured | 1 | Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed. |
| A7.3 | Tỷ lệ thiếu theo tháng | not_measured | 0 | A4.1 chưa hoàn thành nên không có trường thiếu hợp lệ để phân tích theo tháng. |
| A7.4 | Thực thể theo file | not_measured | 0 | A2.4 chưa xác nhận namespace thực thể nên chưa thể đếm thực thể riêng/chung theo file. |
| A7.5 | Đối chiếu phạm vi dữ liệu với datasheet mục 8.2 | not_measured | 0 | Các phần bị loại trong datasheet gồm PCAP và tín hiệu không thu thập; chưa có rule record-level để kiểm mọi dòng. |
| A7.6 | Ổn định cấu trúc theo thời gian | not_measured | 0 | Chưa có schema/token/numeric profile theo khối thời gian; không tính PSI tượng trưng trên dòng vật lý dị thể. |
| A8 | Đối chiếu với datasheet | not_measured | 1 | Timezone chưa có bảng bằng chứng theo từng resource. Actor/target và tập âm tính độc lập chưa được xác minh. |
| A9 | Đầu ra cho các bước sau | not_measured | 1 | A2 chưa hoàn thành. Chưa có resource account đủ ngữ nghĩa. Chưa có quy tắc AIT được đăng ký. |

## Số đo mới và cách hiểu

| Đại lượng | Kết quả |
| --- | --- |
| File audit/auth | 228 |
| lines | 295943 |
| utf8_errors | 0 |
| duplicate_lines | 331 |
| timestamp_ok | 295943 |
| timestamp_unknown | 0 |
| decreasing_pairs | 0 |
| adjacent_pairs | 295715 |
| tied_timestamp_records | 235359 |
| ip_evaluated | 87834 |
| ip_invalid | 0 |

Toàn bộ file audit/auth của tám scenario đã được đọc; không lấy first-N sample. 0 lỗi UTF-8 và 0 cặp timestamp giảm chỉ áp dụng cho tập con này. Timestamp tie có thể do nhiều record của cùng một thao tác; không là bằng chứng của nhiều login độc lập. Dòng trùng được giữ để phân tích nguyên nhân, không tự xóa.

![Hình EDA A](figures/ait_lds-A-20261201T153517Z-6b99a8107920/A2.3_profile.png)

![Hình EDA A](figures/ait_lds-A-20261201T153517Z-6b99a8107920/A4.1_profile.png)

![Hình EDA A](figures/ait_lds-A-20261201T153517Z-6b99a8107920/A4.2_profile.png)

![Hình EDA A](figures/ait_lds-A-20261201T153517Z-6b99a8107920/A7.1_daily.png)
