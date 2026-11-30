

# **LANL Cyber1 bản tóm tắt** 

# **Nguồn gốc và mục đích**

LANL Cyber1, còn được gọi là LANL 2015, là tập nhật ký bảo mật đa nguồn của Los Alamos National Laboratory được khử định danh. Nhóm báo cáo lấy dữ liệu từ bản mirror Taqui/lanl-cyber-datasets trên Hugging Face, tại revision 85b361245274f8098ef0915fa96e75acc76309cf. Mục đích gốc là nghiên cứu bảo mật và hành vi thực thể trên mạng nội bộ; với HKDN, đây là nguồn tham khảo cho hành vi xác thực tài khoản với máy tính, không phải log ứng dụng của gateway đang xây. \[1, 5\]

# **Dữ liệu có gì**

| Nguồn | Mỗi dòng cho biết | Có thể hỏi |
| :---- | :---- | :---- |
| auth | Một sự kiện xác thực: tài khoản nguồn và đích, máy nguồn và đích, loại và kết quả | Tài khoản xác thực tới máy nào, thất bại hay thành công? |
| proc | Một lần bắt đầu hoặc kết thúc tiến trình trên máy | Tài khoản nào có hoạt động tiến trình trên máy? |
| dns | Máy nguồn và máy được phân giải | Máy nào truy vấn về máy nào? |
| flows | Một luồng mạng, thời lượng, số gói và byte | Máy nào trao đổi lưu lượng với máy nào? |
| redteam | Danh sách sự kiện xác thực bị xâm nhập đã biết | Có thể đối chiếu hồi cứu khóa nào với auth? |

Thời gian trong các file là giây tương đối, bắt đầu từ 1\. Dataset không cho phép suy ra ngày lịch, múi giờ, giờ làm việc hoặc cuối tuần. Các mã tài khoản và máy được khử định danh; cùng máy và gần thời gian chỉ tạo khả năng tương quan giữa nguồn, chưa chứng minh quan hệ nhân quả. \[2, 5\]

# **Báo cáo hiện đã làm đến đâu**

Bốn nguồn log lớn mới được khảo sát trên 417.647 dòng mẫu: 186.902 auth, 71.771 proc, 89.490 dns và 69.484 flows. Mẫu gồm phần đầu file, các đoạn theo vị trí byte và các cửa sổ quanh redteam; vì vậy các tỷ lệ trên mẫu chưa đại diện đều cho toàn bộ LANL. File redteam nhỏ được đọc toàn bộ: 749 dòng tương ứng 715 khóa bốn trường duy nhất. Trong mẫu auth, 18 khóa được tìm lại; tỷ lệ 18/715 mô tả khả năng tìm khóa trong mẫu hiện có, không đo hiệu quả phát hiện tấn công. \[1, 3, 4\]

Báo cáo chất lượng ghi 4.096 byte cuối bản text auth trên mirror đều là NUL. Nguồn gốc lỗi và tính toàn vẹn của archive nén chưa được xác minh. Các ngày xuất hiện trong mẫu là 20 ngày ở auth, 17 ở proc và dns, 15 ở flows; đó không phải các chuỗi ngày liên tục. Phần phân tích hành vi theo tài khoản, so sánh với nhóm đối chứng và đồ thị đa biến vẫn chủ yếu ở mức đề xuất. \[3, 4\]

# **Có thể dùng cho câu hỏi nào của HKDN**

| Câu hỏi | Mức hỗ trợ hiện tại |
| :---- | :---- |
| Tài khoản truy cập nhiều máy hoặc máy mới | Có thể khảo sát trên các đoạn auth có đủ lịch sử và định danh; cần phân biệt tài khoản người dùng, máy và dịch vụ. |
| Nhiều thất bại trước một lần thành công | Có thể khảo sát có điều kiện; nguồn đã lọc một phần sự kiện Fail và mẫu có khoảng chưa tải. |
| Tương quan auth với proc, dns, flows | Có thể tạo case study theo tài khoản, máy và thời gian; không có khóa sự kiện chung để nối một một. |
| MFA, phiên ứng dụng, thiết bị vật lý, thao tác nhạy cảm | Không quan sát được trực tiếp trong LANL này. |
| Tỷ lệ báo nhầm hoặc hiệu quả gateway thực tế | Chưa đánh giá được từ mẫu và nhãn hiện có. |

# **Cách đọc các kết luận**

Một dấu hiệu hiếm chưa tự là hành vi xấu. Một tài khoản truy cập nhiều máy có thể là tài khoản quản trị hoặc dịch vụ. Một lần xác thực Success vẫn có thể nằm trong redteam; một dòng không khớp redteam chỉ là chưa gán nhãn. Khi dùng kết quả cho HKDN, nhóm mình nên hỏi: tài khoản nào, so với lịch sử nào, trong đoạn dữ liệu nào, và hành động bảo mật nào có căn cứ từ kết quả đó? \[2, 4\]

**Câu hỏi hành vi tài khoản trên LANL Cyber1**

**Cách dùng danh sách câu hỏi**

Với mỗi câu, nhóm nên xác định đơn vị quan sát, cửa sổ thời gian, nhóm so sánh và phần dữ liệu thực sự có mặt. Sau đó ghi rõ kết quả ở một trong bốn trạng thái: báo cáo đã trả lời; kiểm tra được trên mẫu; cần thêm dữ liệu hoặc lần chạy; LANL không quan sát được. Biểu đồ chỉ nên được bổ sung khi giúp phân biệt các cách giải thích và dẫn đến một việc kiểm tra hoặc quyết định cụ thể.

**Câu hỏi về hành vi xác thực**

**Một tài khoản truy cập nhiều máy có đáng lo không**

Trong một cửa sổ thời gian, số máy đích khác nhau của tài khoản tăng bao nhiêu so với lịch sử trước đó của chính tài khoản và các tài khoản cùng loại? Có phải máy mới hay chỉ là máy quen được truy cập nhiều lần? Tài khoản quản trị hoặc dịch vụ có thể có mức truy cập nhiều máy hợp lệ. Vì vậy, một ngưỡng chung cho mọi tài khoản có thể tạo nhiều cảnh báo khó xử lý.

**Gợi ý kiểm tra:** Vẽ phân bố số máy đích theo tài khoản và nhóm tài khoản; thêm đường thời gian cho những tài khoản thay đổi mạnh. Chỉ tính máy đích có mã host hợp lệ. Trạng thái: kiểm tra được có điều kiện trên các đoạn auth đủ lịch sử.

**Một tài khoản xuất hiện từ nhiều máy nguồn nghĩa là gì**

Có bao nhiêu máy nguồn mới của cùng tài khoản trong một khoảng thời gian? Việc đổi máy nguồn có trùng với thay đổi máy đích, loại xác thực hoặc số lần thất bại không? LANL ghi mã máy tính, chưa chứng minh người dùng đăng nhập từ nhiều thiết bị vật lý hoặc nhiều địa điểm.

**Gợi ý kiểm tra:** Dùng timeline theo tài khoản với máy nguồn, máy đích, kết quả và loại xác thực; so sánh trước và sau điểm đổi máy. Trạng thái: kiểm tra được có điều kiện; không trả lời được câu hỏi thiết bị vật lý hay vị trí.

**Nhiều lần thất bại rồi thành công có gợi ý điều gì**

Chuỗi Fail trước Success xảy ra trên cùng tài khoản và máy đích hay trải qua nhiều máy? Trong nhóm tài khoản tương tự, chuỗi đó có hiếm không? Có thể là nhập sai mật khẩu, tác vụ tự động lỗi hoặc dấu hiệu lạm dụng thông tin đăng nhập; cần thêm bối cảnh để phân biệt.

**Gợi ý kiểm tra:** So sánh số Fail trong cửa sổ trước sự kiện với số máy đích mới bằng scatter hoặc ô mật độ; đánh dấu đoạn dữ liệu liên tục. Trạng thái: kiểm tra được có điều kiện vì nguồn đã lọc một phần Fail và mẫu còn khoảng chưa tải.

**Khi nào hành vi trở nên khác lịch sử**

Một máy đích mới hoặc một loại đăng nhập mới xuất hiện sau bao nhiêu ngày quan sát của tài khoản? Tài khoản mới trong dữ liệu có thể chỉ đang ở giai đoạn chưa đủ lịch sử. Cần tách trường hợp này trước khi gọi là bất thường.

**Gợi ý kiểm tra:** Vẽ tỷ lệ máy đích mới theo độ dài lịch sử đã quan sát; báo riêng nhóm chưa đủ lịch sử. Trạng thái: cần đo độ phủ liên tục theo tài khoản trước khi kết luận.

**Câu hỏi về sự kiện redteam và bối cảnh đa nguồn**

**Trước khóa redteam đã có tín hiệu nào**

Ở những khóa redteam khớp mẫu auth, hoạt động của tài khoản thay đổi gì trước thời điểm t: Fail, máy đích mới, số máy đích, loại xác thực? Tín hiệu nào chỉ xuất hiện sau t thì chỉ giúp điều tra hồi cứu. Các khóa khớp có thể tập trung trong các cửa sổ được chọn vì biết trước redteam.

**Gợi ý kiểm tra:** Làm vài timeline có trục thời gian tương đối, đánh dấu vùng đã tải, mốc t và dữ liệu trước/sau. Trạng thái: case study khám phá trên 18 khóa; chưa đánh giá sức phát hiện trên toàn dataset.

**Nhóm chưa gán nhãn có khác nhóm redteam không**

Nếu so sánh, nhóm đối chứng có tương tự về loại tài khoản, ngày tương đối và độ phủ dữ liệu không? Mức khác biệt của Fail hoặc số máy đích có còn khi đổi cách chọn đối chứng không? Nhóm chưa gán nhãn chưa phải nhóm an toàn đã xác minh.

**Gợi ý kiểm tra:** Dùng ECDF hoặc boxplot cho từng chỉ số, ghi cỡ mẫu và cách ghép đối chứng. Trạng thái: chưa được báo cáo trả lời; cần thiết kế đối chứng và kiểm tra thiên lệch lấy mẫu.

**Các nguồn khác giúp giải thích đến mức nào**

Quanh một sự kiện auth, có bao nhiêu proc, DNS và flow cùng tài khoản hoặc máy trong cửa sổ phù hợp? Một auth có thể nối tới nhiều ứng viên hay không? Có thể mô tả đồng xuất hiện, nhưng chưa thể gán một flow cho tài khoản chỉ vì dùng chung máy.

**Gợi ý kiểm tra:** Làm bảng số ứng viên nối theo cửa sổ thời gian và một sơ đồ chuỗi cho case được chọn. Trạng thái: cần kiểm tra cardinality và độ phủ trước khi vẽ chuỗi đa nguồn.

**Biểu đồ nên có trong bản EDA tiếp theo**

| Ưu tiên | Biểu đồ | Câu hỏi được trả lời |
| :---- | :---- | :---- |
| 1 | Heatmap nguồn theo ngày hoặc giờ tương đối, đánh dấu đoạn đã tải | Khoảng nào thực sự quan sát được để tính hành vi? |
| 2 | Phân bố số sự kiện, số máy đích và Fail theo tài khoản | Mức nền và độ lệch giữa các tài khoản ra sao? |
| 3 | Scatter Fail trước t và máy đích mới hoặc fan out | Hai tín hiệu đi cùng nhau hay thuộc các kiểu hành vi khác nhau? |
| 4 | Timeline của vài khóa redteam và đối chứng | Tín hiệu xuất hiện trước t hay chỉ thấy sau t? |
| 5 | Heatmap loại xác thực theo loại sự kiện và tỷ lệ thiếu | Giá trị thiếu tập trung theo cấu trúc sự kiện hay trải đều? |

Các hình hiện trong tài liệu chủ yếu minh họa dòng log và các báo cáo mới có bảng thống kê. Nhóm mình đề nghị ưu tiên hình số 1 trước các hình hành vi, vì một khoảng chưa tải dễ bị đọc nhầm thành thời gian không hoạt động. Mỗi hình nên ghi nguồn, đơn vị đếm, khoảng quan sát, mẫu số, phân nhóm và một câu nêu hệ quả đối với bài toán HKDN. \[2, 3, 4\]

**Ý nghĩa đối với gateway**

Nếu một tín hiệu xuất hiện, câu hỏi cuối cùng là nhóm vận hành cần làm gì: chỉ ghi nhận, tăng mức ưu tiên điều tra, hay yêu cầu xác minh bổ sung? LANL hỗ trợ nghiên cứu cách tạo tín hiệu xác thực theo tài khoản và máy. Quyết định chặn hoặc yêu cầu MFA trong hệ thống thật còn cần log ứng dụng, chính sách, nhãn xác minh và khả năng đo cảnh báo sai mà mẫu này chưa cung cấp.

**Câu hỏi kiểm định báo cáo và dữ liệu LANL Cyber1**

**Phạm vi và tính toàn vẹn**

**Phạm vi mẫu có tái tạo được không**

Nhóm có thể cung cấp bảng cho từng nguồn với revision, kích thước file, dải byte đã đọc, segment, số dòng hợp lệ, số offset trùng đã loại và khoảng thời gian tương đối không? 417.647 dòng là tổng sau bước xử lý nào? Mẫu đầu file, mẫu theo byte và cửa sổ redteam có tỷ trọng bao nhiêu?

**Gợi ý kiểm tra:** Đối chiếu metadata.json, acquisition.json, các JSONL mẫu và summary.json; báo rõ phần nào là số đo trên mẫu và phần nào là số LANL công bố.

**Đuôi file auth có NUL ảnh hưởng tới kết luận nào**

Báo cáo ghi 4.096 trên 4.096 byte cuối bản text auth là NUL. Lỗi này thuộc bản text mirror, quá trình giải nén, hay file nén nguồn? Đã kiểm tra CRC, EOF, hash và số dòng của archive gốc chưa? Những biểu đồ hoặc tỷ lệ nào phụ thuộc vào phần auth chưa được xác minh?

**Gợi ý kiểm tra:** Giữ trạng thái partial\_eda\_only cho tới khi có kiểm tra toàn vẹn; lập bảng các kết luận có thể giữ trên các đoạn đã đọc.

**Các khoảng thời gian có thật sự liên tục không**

Mẫu có 20 ngày auth, 17 ngày proc và DNS, 15 ngày flows. Những ngày này có những đoạn đã tải nào và có khoảng trống bao lâu? Khoảng nhảy timestamp lớn nhất do lấy mẫu hay có thể là thiếu log ở nguồn?

**Gợi ý kiểm tra:** Thêm bản đồ coverage theo nguồn và ngày tương đối, phân biệt chưa tải với đã tải nhưng không có sự kiện.

**Schema và đơn vị đo**

**Số tài khoản đang đếm cùng một khái niệm không**

Trong mẫu auth có 16.734 source\_user và 18.306 destination\_user, còn số nguồn công bố là 12.425 users. Một người có thể có tài khoản máy, dịch vụ hoặc nhiều domain không? Sau khi hợp nhất hai cột theo toàn chuỗi user@domain, số tài khoản duy nhất là bao nhiêu?

**Gợi ý kiểm tra:** Bảng định nghĩa user, account và account class, kèm số lượng sau hợp nhất; giữ nhóm chưa phân loại.

**Dấu thiếu có nghĩa gì theo từng loại sự kiện**

107.090 trên 186.902 auth thiếu authentication\_type và 28.098 thiếu logon\_type. Tỷ lệ này thay đổi thế nào theo orientation, outcome và loại tài khoản? Có trường hợp dấu ? biểu thị không áp dụng cho loại sự kiện, thay vì thất lạc log không?

**Gợi ý kiểm tra:** Bảng thiếu có mẫu số áp dụng theo nhóm sự kiện và heatmap; ghi riêng dấu ? với chuỗi rỗng.

**Dữ liệu đúng số cột đã hợp lệ chưa**

Báo cáo nêu 417.647 dòng đúng số cột, nhưng kiểm tra kiểu số và miền giá trị chưa hoàn tất. Có bao nhiêu time không dương, duration hoặc byte âm, protocol ngoài miền, outcome hoặc action mới? Các đích TGT và U... được giữ và loại khỏi phép đếm host ra sao?

**Gợi ý kiểm tra:** Data Quality Log có số dòng theo loại lỗi và quyết định giữ, loại, hoặc đánh dấu; không coi non host target là dòng hỏng.

**Nhãn và khả năng đánh giá**

**Vì sao chỉ khớp 18 trên 715 khóa redteam**

18 khóa đến từ segment nào, nhất là cửa sổ lấy quanh redteam? Có bao nhiêu trong 697 khóa chưa khớp nằm ngoài dải auth đã đọc? Bản text auth lỗi tail có ảnh hưởng tới tìm kiếm nhị phân và phép ghép không?

**Gợi ý kiểm tra:** Bảng audit theo khóa với vị trí redteam, trạng thái coverage, segment và số dòng auth ứng viên. Không diễn giải 18/715 là recall.

**User của redteam là source hay destination**

Hai cách ghép hiện đều tìm cùng 18 khóa. Có bao nhiêu auth rows có source\_user khác destination\_user trong vùng chứa khóa redteam? Với những dòng này, cách ghép nào được tài liệu nguồn hoặc đối chiếu trực tiếp ủng hộ? Một khóa có thể ứng với nhiều auth rows trên toàn file không?

**Gợi ý kiểm tra:** Giữ hai candidate join và báo cardinality. Chỉ phát hành quy ước một chiều khi đã có bằng chứng.

**Đơn vị nhãn và mẫu số có được giữ nhất quán không**

749 dòng redteam, 715 khóa, 18 dòng auth khớp, 104 tài khoản liên quan và số ca độc lập là những đơn vị khác nhau. Bảng và biểu đồ nào đang đếm dòng, khóa, tài khoản hoặc cửa sổ? Có cơ sở xác định ranh giới ca tấn công không?

**Gợi ý kiểm tra:** Thêm nhãn đơn vị, tử số và mẫu số tại từng bảng; giữ unlabeled là chưa xác minh, không tính precision hoặc FPR như có nhãn âm.

**Từ số liệu đến kết luận dùng được**

**Biểu đồ có thể hiện giới hạn của mẫu không**

Nếu vẽ hoạt động theo ngày, vùng không tải có được đánh dấu riêng không? Nếu so sánh redteam với phần chưa gán nhãn, đã ghép nhóm theo độ phủ, loại tài khoản và giai đoạn tương đương chưa? Một quan hệ cùng máy và gần thời gian có bị viết thành quan hệ nhân quả không?

**Gợi ý kiểm tra:** Mỗi hình ghi câu hỏi, phạm vi, đơn vị, mẫu số, điều quan sát được và điều chưa thể suy ra.

**Có thể chạy lại kết quả của báo cáo không**

Các số 417.647, 57,297%, 18/715 và bảng giao nhau giữa nguồn có truy được về cùng revision và lần chạy không? Các file summary.json, label\_join\_audit.csv và bảng chất lượng hiện được lưu ở đâu? Nếu sửa parser hoặc phép lấy mẫu, bảng và hình nào cần chạy lại?

**Gợi ý kiểm tra:** Một bảng claim, artifact, phiên chạy, phương pháp và trạng thái kiểm chứng để nhóm khác có thể đối chiếu.

**Đề xuất thứ tự trao đổi với nhóm báo cáo**

| Mức | Điểm cần làm rõ | Vì sao cần trước |
| :---- | :---- | :---- |
| Trước | Phạm vi lấy mẫu và lỗi tail auth | Quyết định số liệu nào có thể dùng cho EDA hành vi. |
| Trước | Phép ghép redteam và nguồn của 18 khóa | Quyết định cách viết về nhãn và nhóm dương đã biết. |
| Tiếp | Định nghĩa tài khoản, host và khoảng liên tục | Quyết định phép tính baseline, fan out và chuỗi. |
| Sau | Biểu đồ đối chứng và khả năng chạy lại | Biến quan sát thành kết luận có thể kiểm tra và sử dụng. |

Khi nhận câu trả lời, nhóm mình nên đánh dấu từng kết luận là: giữ được trong phạm vi mẫu, cần điều kiện kèm theo, hoặc chưa đủ bằng chứng. Đây là cách cập nhật báo cáo có ích cho dự án mà vẫn tôn trọng phạm vi công việc của nhóm thực hiện.

