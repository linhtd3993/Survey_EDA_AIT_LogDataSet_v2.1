# Feature dictionary — AIT-LDS v2.1

Nguồn định nghĩa: [`research/feature_specs/ait_lds.yaml`](../feature_specs/ait_lds.yaml). Bằng chứng đo: `reports/eda/ait_lds/results_b.json` và `results_c.json`, snapshot development `ait-auth-v3`. Đây là feature nghiên cứu hồi cứu, chưa chứng nhận tính được tại thời điểm vận hành vì nguồn không có `available_at` độc lập.

Đơn vị chấm điểm là một sự kiện `auth.log` đã mapping của `account_key` trong namespace `(scenario, host)`. Lịch sử chỉ lấy các sự kiện có `source_event_time < cutoff` của sự kiện hiện tại; các sự kiện cùng timestamp bị loại khỏi lịch sử. Khi không có lịch sử trước đó, trạng thái là `insufficient_history` và giá trị feature là `null`. Không dùng annotation, lịch tấn công hoặc holdout để tính feature.

| Feature | Ý nghĩa cho analyst | Cách tính và đơn vị | Bằng chứng B | Giới hạn |
| --- | --- | --- | --- | --- |
| `prior_event_count_1h` | Mức hoạt động gần đây của tài khoản trên host | Số event trong một giờ trước cutoff; integer, đơn vị event | B1.1, B5.1 | Cần actor và timestamp có provenance; volume không tự là tấn công. |
| `action_unseen_before` | Loại hành động hiện tại có mới với lịch sử tài khoản không | 1 nếu action hiện tại chưa có trong toàn bộ lịch sử trước cutoff, ngược lại 0 | B3.2, B5.2 | Cold start dễ tạo novelty giả; action_type phụ thuộc mapping. |
| `failed_login_count_1h` | Số lần xác thực thất bại gần đây | Đếm event failure trong một giờ trước cutoff; integer, đơn vị event | B1.1 | Chỉ phản ánh loại failure parser đã xác nhận; không phải số ca brute force. |
| `distinct_network_count_24h` | Độ đa dạng nguồn mạng gần đây | Số `network_key` khác nhau trong 24 giờ trước cutoff; integer, đơn vị network | B2, B5.2 | IP/network có thể thiếu; khóa HMAC theo namespace, không nối xuyên scenario. |

Code tính nằm tại `src/ait_eda/features.py`; notebook `03_features.ipynb` đo coverage, phân phối, tương quan, stability và replay C5. Trước khi chuyển vào Team 2, cần ánh xạ spec/code sang package `absg_data`, đăng ký snapshot và kiểm lại theo protocol Team 2.
