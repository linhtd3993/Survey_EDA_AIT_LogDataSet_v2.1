---
source_id: ait_lds
document_type: eda_report
template_version: 1.3.1
run_date: 2026-12-01
notebooks: ../../../notebooks/eda/ait_lds/
datasheet: ../../../research/datasets/datasheets/ait_lds.md
source_manifest: ../../../data/sources/ait_lds.yaml
---

# EDA AIT-LDS v2.1 — chất lượng và khả năng phục vụ HKDN

## Phạm vi và lineage

Tám archive no-pcaps, inventory intake `ait-v21-hkdn-a-01`. Đơn vị toàn nguồn là file/dòng vật lý/annotation, chưa là login/session/account event. Notebook canonical là nơi thực hiện phép đo; báo cáo này tóm tắt cùng JSON. Raw ZIP/cache và outputs nằm ngoài Git. Nguồn công bố được dẫn trong [datasheet](../../../research/datasets/datasheets/ait_lds.md); số dưới đây là số đo [M], không gán cho tác giả.

| Phần | Run | Số mục | Trạng thái | Số hình |
| --- | --- | --- | --- | --- |
| A | ait_lds-A-20261201T153517Z-6b99a8107920 | 44 | {'pass': 6, 'not_measured': 31, 'not_applicable': 5, 'deviation': 2} | 4 |
| B | ait_lds-B-20261201T153535Z-5d23dea9f68c | 23 | {'not_measured': 23} | 0 |
| C | ait_lds-C-20261201T153537Z-fa9c1ab5e901 | 7 | {'not_measured': 7} | 0 |

`completed` xác nhận đã xử lý các mục; không chứng nhận mọi phép đo đã thực hiện. Xem [A_PROGRESS](A_PROGRESS.md), [B_PROGRESS](B_PROGRESS.md), [C_PROGRESS](C_PROGRESS.md).

## A. Bằng chứng và quyết định

Inventory toàn nguồn của intake có 5.483 file log: 3.860 text và 1.623 binary, 261.402.985 dòng text. Annotation join: 2.096.892 tham chiếu file/dòng hợp lệ và 6.284.252 lượt gán nhãn. Số này không phải số login hoặc ca ATO độc lập. Năm family được parser thời gian lab xét có 225.191.589 dòng; phần còn lại không được đưa vào timeline như đã parse đủ.

Phép đo mới đọc toàn bộ 228 file audit/auth của tám scenario, 295,943 dòng; không lấy mẫu và không đọc annotation/lịch tấn công. Đã giải mã UTF-8 nghiêm ngặt, kiểm type/token và độ phủ trường, tách vắng theo cấu trúc khỏi token rỗng, kiểm IP, dòng trùng và thời gian.

| Phép kiểm | Số lượng | Mẫu số / phạm vi | Ý nghĩa |
| --- | --- | --- | --- |
| Lỗi UTF-8 | 0 | 295943 | Đầu đọc text đạt trên audit/auth; chưa chứng minh mọi family |
| Dòng trùng nội dung trong file | 331 | 295943 | Giữ nguyên; cần phân biệt record lặp với business event trùng |
| Timestamp đọc được | 295943 | 295943 | Audit epoch; auth cần year và timezone config host |
| Timestamp giảm ở cặp liền kề | 0 | 295715 | Không thấy giảm trong từng file audit/auth; không suy thứ tự liên file |
| Dòng có timestamp trùng dòng khác trong cùng file | 235359 | 295943 | Tie có thể là nhiều record của cùng thao tác; không tự xếp chuỗi nhân quả |
| addr không hợp lệ sau loại token thiếu | 0 | 87834 | Không xuất IP; IP đúng cú pháp không chứng minh địa lý hoặc identity |

Phân lớp auth bằng token văn bản quan sát được:

| Lớp dòng | Số dòng |
| --- | --- |
| accepted_token | 323 |
| failure_token | 746 |
| other | 2638 |
| session_close_token | 33150 |
| session_open_token | 33344 |
| sudo_token | 3078 |

`accepted_token`/`failure_token` chỉ là lớp dòng theo parser, chưa phải bộ login attempt chuẩn hóa và khử trùng. Lượng dòng session lớn hơn nhiều cho thấy không thể lấy mọi dòng auth làm mẫu số login. Audit record types và res phụ thuộc loại record: thiếu acct ở SERVICE_START không tự là lỗi account bị mất. Phần A4 còn có bảng độ phủ theo record type để kiểm giả thuyết này, chưa suy nguyên nhân hành vi từ missingness gộp.

### Giới hạn của kết quả A

31 mục vẫn `not_measured` ở mức toàn corpus; nhiều mục nay có bảng đo audit/auth. Không nâng kết quả tập con thành pass toàn nguồn. A1.5 cache, schema/parser các family còn lại, A3.6 holdout và một số phép đo theo file/tháng còn mở. A6.8 cho thấy chưa có bằng chứng độc lập về `available_at`; timestamp parse thành công không đủ chứng nhận feature online.

## B. Hành vi và mức phù hợp feature

Notebook 02 xử lý đủ 23 mục bằng đánh giá đầu vào và nguyên nhân chưa thực hiện. **Chưa có phép đo hành vi trên development** vì chưa có mapping AIT, holdout rule, publish snapshot, audit và preregistration hợp lệ. Không đọc raw để thay thế cổng này.

| Ứng viên/câu hỏi | Bằng chứng | Vì sao chưa phù hợp / điều kiện dùng | Quyết định |
| --- | --- | --- | --- |
| Tần suất xác thực | Có auth, nhưng Accepted/failure chỉ là các lớp dòng được nhận dạng | Cần login-attempt grain, account namespace và success/failure mapping; không dùng số dòng PAM/session làm số login | Conditional |
| Thao tác su/sudo và audit | Có loại USER_AUTH/USER_CMD, credential và lifecycle | acct có thể chỉ subject/target; cần rule actor theo loại record. Quản trị hợp lệ cũng sinh tín hiệu này | Conditional |
| Action mới trong lịch sử | Có nhiều loại audit record | Cần B hợp lệ, cutoff, warm-up; record hiếm không chứng minh hoạt động độc hại | Conditional |
| Session | Có trường ses ở một phần audit | Chưa kiểm biên session và tái sử dụng. Timestamp tie không tự tạo thứ tự event | Chưa đủ bằng chứng |
| DNS/HTTP volume theo account | Có nguồn DNS/HTTP theo Survey và inventory | Chưa có khóa nối account đã kiểm; có thể dùng context host khi phạm vi phù hợp | Host-only candidate |
| GeoIP/ASN/impossible travel | Survey mô tả testbed nội bộ, không cung cấp nguồn địa lý thật | Không đủ dữ liệu cho đánh giá di chuyển/ASN người dùng thực | Not Evaluable cho câu hỏi này |
| MFA/OTP | Không có resource MFA trong phạm vi Survey/manifest | Không thể suy thất bại MFA từ thất bại PAM/SSH | Not Evaluable cho câu hỏi này |
| Annotation/lịch tấn công | Có dữ liệu hồi cứu làm đối chiếu | Không được dùng predictor vì làm lộ thông tin mục tiêu | Loại khỏi feature |

Không kết luận toàn dataset không phù hợp chỉ vì một ứng viên bị loại. AIT có giá trị bổ trợ cho audit/auth Linux và kiểm chất lượng log đa nguồn; chưa có cơ sở đánh giá ATO/false-positive thực tế hoặc feature account online. Dòng không nhãn giữ `unannotated`, không mặc định benign.

## C. Khả năng tính feature và point-in-time

Notebook 03 xử lý đủ C1–C7; chưa đo phân phối, coverage, tương quan, PSI hoặc C5 trên snapshot thật. [Feature spec](../../../research/feature_specs/ait_lds.yaml) là prototype hai ứng viên: prior_event_count_1h và action_unseen_before. Mỗi ứng viên có grain, input, window, warm-up và xử lý thiếu; chưa được chọn từ EDA B thật.

[Mã prototype](../../../src/ait_eda/features.py) yêu cầu namespace và available_at, chỉ dùng event_time và available_at nhỏ hơn cutoff; loại mọi tie tại cutoff. Test synthetic kiểm future, late arrival, namespace và replay 1.099 cutoff. Đây là test hợp đồng code, không thay C5 trên ít nhất 1.000 đơn vị thật và không chứng nhận tích hợp pipeline.

## Đối chiếu Survey và quyết định downstream

Archive/checksum và label reference có bằng chứng intake. Actor/target của acct, khóa nối đa nguồn, ranh giới session và thời gian khả dụng chưa được xác minh. Claim toàn bộ timestamp UTC vẫn cần bằng chứng theo resource, không lấy cấu hình audit/auth đại diện tất cả log. Lab cũ đã xem toàn corpus; phải ghi exposure trong protocol trước khi thiết kế đánh giá, không tuyên bố holdout chưa từng xem.

| Bước nhận | Quyết định | Điều kiện |
| --- | --- | --- |
| Contract/mapping | conditional-go | Chọn record/resource có account semantics kiểm được, cache và fixture expected output |
| Holdout | no-go hiện tại | Đăng ký đơn vị và rule theo câu hỏi; không suy ca ATO/tập âm từ annotation dòng |
| EDA B thực nghiệm | no-go hiện tại | Publish và audit snapshot development, cố định protocol/preregistration |
| Feature/signal/model | no-go hiện tại | B hợp lệ, spec/code tích hợp, C1–C5 trên snapshot thật |

## Phát hiện và Data Quality Log

Mỗi flag từ JSON có đúng một dòng trong [QUALITY_LOG.md](QUALITY_LOG.md), gồm count/denominator và quyết định giữ/đánh dấu. Các issue mới về dòng trùng và timestamp tie không tự là lỗi của dữ liệu; giữ nguyên và giới hạn cách suy luận sequence.

## Tái lập và bộ hồ sơ

Xem [READINESS.md](READINESS.md) để chạy từ kernel mới. [SUBMISSION_FILES.md](SUBMISSION_FILES.md) phân biệt file cần nộp, artifact local và file pipeline chưa có. [WORK_SUMMARY.md](WORK_SUMMARY.md) ghi công việc hoàn thành, checklist liên quan và việc còn mở. Bộ hồ sơ hiện review được; B/C thực nghiệm chưa đạt điều kiện hoàn thành để nộp như kết quả đo.
