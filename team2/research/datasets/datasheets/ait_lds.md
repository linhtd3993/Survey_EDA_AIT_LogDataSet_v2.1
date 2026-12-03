---
source_id: ait_lds
title: AIT Log Data Set V2.1 (no-pcaps)
document_type: dataset_survey
last_updated: 2026-12-02
source_manifest: ../../../data/sources/ait_lds.yaml
---

# Dataset survey: AIT Log Data Set V2.1 (no-pcaps)

> **Tóm tắt:** `ait_lds` phù hợp **có điều kiện** cho nghiên cứu phát hiện chiếm quyền, leo thang đặc quyền nội bộ (`www-data → su → sudo`) và tương quan sự kiện đa nguồn (VPN – Web – Auth – Audit – DNS).
> Dữ liệu được thu từ testbed ảo hóa chạy phần mềm Linux thật (OpenStack + Ubuntu), nhưng toàn bộ hành vi nhân viên và chiến dịch tấn công đều là tổng hợp hoàn toàn (`Fully Synthetic`) trong thời lượng ngắn 4–6 ngày trên 8 mạng doanh nghiệp độc lập. Dataset không đánh giá được RBA theo vị trí địa lý (`GeoIP/ASN`), xác thực đa yếu tố (`MFA`), hành vi dài hạn nhiều tháng hay tỷ lệ báo động giả thực tế của SOC.

## 1. Thông tin định danh

| Thuộc tính | Giá trị |
|---|---|
| Dataset Name | AIT Log Data Set V2.1 (biến thể `*_no-pcaps.zip`) [S1] |
| Abbreviation | `AIT-LDS v2.1`; dự án dùng `ait_lds` [S1, S2] |
| Version / Release | `2.1` (cập nhật kế thừa họ AIT-LDS V2.0); khớp `release` trong manifest [S1] |
| Institution / Publisher | AIT Austrian Institute of Technology phối hợp với Vienna University of Technology (TU Wien, Áo); phân phối trên Zenodo [S1, S2] |
| Publication Year | 2026 (bản V2.1; bản V2.0 công bố năm 2022) [S1, S2] |
| DOI / Persistent Identifier | Dataset V2.1: `10.5281/zenodo.19483937` [S1]; bài báo: `10.1109/TDSC.2022.3201582` [S2] |
| Official URL | Zenodo: <https://zenodo.org/records/19483937> [S1]; testbed: <https://github.com/ait-aecid/kyoushi-environment> [S3]; labeling: <https://github.com/ait-aecid/kyoushi-dataset> [S4] |
| Primary Citation | Landauer, M., Skopik, F., Frank, M., Hotwagner, W., Wurzenberger, M., & Rauber, A. (2023). *Maintainable Log Datasets for Evaluation of Intrusion Detection Systems*. IEEE Transactions on Dependable and Secure Computing, 20(4), 3466–3482 [S1, S2] |
| License | CC BY-NC-SA 4.0 (phi thương mại, chia sẻ cùng giấy phép); khớp `license: CC-BY-NC-SA-4.0` trong manifest [S1] |

## 2. Mục đích tạo dataset

| Thuộc tính | Giá trị |
|---|---|
| Target Task | Intrusion detection (HIDS/NIDS), log anomaly detection, SIEM multi-source alert correlation, multi-step attack reconstruction, log parsing, federated / cross-organization learning [S1, S2] |
| Động cơ của tác giả | Khắc phục hạn chế của các bộ dữ liệu IDS cũ (lỗi thời, thiếu đa dạng nguồn log, thiếu nhãn chính xác theo dòng) bằng một quy trình testbed tự động hóa (Kyoushi) có thể tái tạo nhiều mạng doanh nghiệp độc lập kèm nhãn tự động theo xuất xứ tấn công [S2, S3] |

## 3. Tổ chức phát sinh dữ liệu

Log trong dataset ghi lại hoạt động bên trong các tổ chức giả định sau.

| Thuộc tính | Giá trị |
|---|---|
| Source Organization | Giả định — 8 mạng doanh nghiệp hư cấu độc lập tương ứng 8 kịch bản: `fox`, `harrison`, `russellmitchell`, `santos`, `shaw`, `wardbeck`, `wheeler`, `wilson` [S1, S3] |
| Organization Type | Doanh nghiệp vừa và nhỏ (giả định) với kiến trúc mạng 3 vùng (Internet giả lập, DMZ, Intranet) [S2, S3] |
| Industry | Không rõ (mô phỏng môi trường văn phòng chung có email, WordPress intranet, OwnCloud chia sẻ tệp và tài liệu nội bộ) [S2, S3] |
| User Type | Nhân viên nội bộ và nhân viên làm việc từ xa qua OpenVPN (giả định), cùng các tổ chức đối tác trao đổi email bên ngoài [S3] |
| Geography | Quốc gia: Không rõ (mạng ảo hóa cục bộ). Múi giờ phải kiểm theo cấu hình từng host và định dạng từng log; timestamp không có offset không tự chứng minh UTC [S3]. |

## 4. Hệ thống sinh ra dữ liệu

Các bản ghi bắt nguồn từ hoạt động của hạ tầng máy chủ và máy trạm Linux trong testbed.

| Thuộc tính | Giá trị |
|---|---|
| System Category | Hạ tầng mạng và máy chủ doanh nghiệp đa tầng: cổng VPN, tường lửa/DNS, máy chủ Web & CMS, lưu trữ đám mây nội bộ, email/Webmail, xác thực hệ điều hành & kiểm toán nhân Linux, NIDS, giám sát tài nguyên [S1, S2, S3] |
| Specific Software / Platform | OpenStack + Ubuntu Linux 18.04; OpenVPN 2.4.4, Apache 2.4.29, WordPress 5.8.3 (plugin wpDiscuz có lỗ hổng `CVE-2020-24186`), OwnCloud, Exim4, Horde Webmail, Dnsmasq, Shorewall, Linux PAM / OpenSSH / `sudo` / `cron`, Linux Auditd, Suricata, Metricbeat / Logstash 7.13.2 [S2, S3] |
| Log Sources | Nhiều nguồn (thu thập từ `/var/log/` của toàn bộ máy ảo trên từng kịch bản); 8 họ nguồn cốt lõi phục vụ hành vi và đối chiếu nhãn liệt kê dưới đây [S3, S4] |

| Nguồn log | Hệ thống / phần mềm | Ghi lại hoạt động gì |
|---|---|---|
| `dnsmasq.log*` | Dnsmasq (máy chủ DNS nội bộ) | Truy vấn (`query`), chuyển tiếp (`forwarded`), phản hồi (`reply`, `cached`) tên miền, bao gồm kênh rò rỉ `DNSteal` [S3, S4] |
| `apache2/*access*`, `horde/*access*` | Apache HTTP Server (WordPress, OwnCloud, Horde) | Yêu cầu HTTP/HTTPS, địa chỉ IP nguồn, phương thức, URI, mã trạng thái, dung lượng phản hồi, `User-Agent` [S3, S4] |
| `apache2/*error*`, `horde/*error*` | Apache HTTP Server / PHP | Lỗi ứng dụng Web và đầu ra `stderr` của tiến trình con (bao gồm thực thi Webshell) [S3, S4] |
| `auth.log*` | Linux PAM, OpenSSH, `su`, `sudo`, `cron` | Mở/đóng phiên PAM, đăng nhập SSH, chuyển tài khoản (`su`), thực thi lệnh đặc quyền (`sudo`), tác vụ `cron` [S3, S4] |
| `audit/audit.log*` | Linux Auditd | Kiểm toán lời gọi hệ thống nhân Linux (`USER_ACCT`, `USER_CMD`, `SYSCALL`, `EXECVE`, `uid`, `auid`, `ses`, `exe`) [S3, S4] |
| `openvpn.log*` | OpenVPN | Kết nối đường hầm từ xa, xác thực chứng chỉ TLS (`CN=<user>`) và địa chỉ IP máy khách [S3, S4] |
| `exim4/mainlog*` | Exim4 SMTP | Nhận (`<=`), gửi (`=>`) và hoàn tất (`Completed`) thư điện tử giữa nhân viên và đối tác ngoài [S3, S4] |
| `*system.cpu.log` | Metricbeat / Logstash | Mẫu đo định kỳ mức sử dụng CPU của máy chủ `intranet-server` (ghi nhận tải tăng vọt khi bẻ khóa mật khẩu) [S3, S4] |
| Nguồn phụ (`suricata/`, `logstash/`, `sm.log`, `attacks.log`...) | Suricata NIDS, Logstash, Kyoushi Simulator | Cảnh báo/sự kiện mạng NIDS, chỉ số hệ thống phụ và nhật ký điều phối nội bộ của bộ sinh mô phỏng [S2, S3, S4] |

**Observable Scope:**

- **Ghi được:** kết nối OpenVPN từ xa kèm chứng chỉ TLS; yêu cầu HTTP/HTTPS vào ứng dụng nội bộ; sự kiện xác thực PAM, `su`, `sudo` và kiểm toán nhân Linux (`auditd`); giao dịch email SMTP; truy vấn tên miền DNS (`dnsmasq`) và tải CPU máy chủ [S2, S3, S4].
- **Không ghi được:** không có tên tài khoản trên log truy cập HTTP (ứng dụng Web xác thực bằng cookie phiên, trường `auth_user` là `-`); không có xác thực đa yếu tố (`MFA/OTP`), luồng khôi phục tài khoản, token SSO đám mây, vị trí địa lý thật (`GeoIP/ASN`) hay thiết bị di động; bản `*_no-pcaps.zip` không bao gồm gói tin mạng thô `.pcap` [S1, S3]. Lưu ý `sm.log`, `attacks.log` và `context.yml` là dữ liệu điều phối nội bộ của bộ mô phỏng, không phải log vận hành thực tế [S3, S4].

## 5. Bản chất dữ liệu

### 5.1. Môi trường phát sinh

**Phân loại:** Testbed [S2, S3]

**Mô tả:** Hạ tầng mạng doanh nghiệp ảo hóa đầy đủ được triển khai tự động bằng khung công cụ Kyoushi (Terraform, Packer, Ansible) trên đám mây OpenStack với hệ điều hành Ubuntu và phần mềm dịch vụ thật. Toàn bộ hoạt động hằng ngày của nhân viên giả lập (lướt web nội bộ, gửi nhận email, dùng OwnCloud) và chuỗi tấn công xâm nhập nhiều bước đều do các máy trạng thái (`kyoushi-simulation`) cùng công cụ tấn công thật thực thi tự động [S2, S3].

### 5.2. Tính xác thực của dữ liệu

**Phân loại:** Fully Synthetic (trên nền phần mềm và giao thức thật); khớp `data_origin: public_synthetic` trong manifest [S1, S2]

Cú pháp dòng log, mã phản hồi giao thức và dấu vết hệ điều hành khi khai thác lỗ hổng (`CVE-2020-24186`, bẻ khóa mật khẩu, `su`/`sudo`, `DNSteal`) là phản ứng thật của phần mềm Linux. Tuy nhiên, hành vi người dùng do máy trạng thái sinh ra trong khung thời gian ngắn (4–6 ngày) nên đều đặn hơn người dùng thật, và toàn bộ địa chỉ IP nằm trong dải quy hoạch cục bộ của testbed nên không mang ý nghĩa địa lý hay nhà mạng công cộng [S2, S3].

## 6. Bối cảnh thời gian

| Thuộc tính | Giá trị |
|---|---|
| Collection Start | Khác nhau theo từng kịch bản; sớm nhất `2022-01-14 00:00:00` UTC (`santos`) [S1, S3] |
| Collection End | Khác nhau theo từng kịch bản; muộn nhất `2022-02-09 00:00:00` UTC (`harrison`, `wilson`) [S1, S3] |
| Duration | 4 đến 6 ngày mỗi kịch bản (tổng 40 ngày = 960 giờ vận hành chính thức trên 8 kịch bản) [S1, S3] |
| Time Representation | Ngày giờ thực của lần chạy testbed [S2, S3] |
| Time Resolution | 1 giây (`auth.log`, `dnsmasq.log`, `apache_access`, `openvpn.log`, `exim4`); mili-giây (`audit.log`, `system.cpu.log`); micro-giây (`apache_error`, `attacks.log`) [S3, S4] |
| Timezone của timestamp | Có nguồn chứa offset hoặc Unix epoch; Syslog và một số định dạng khác thiếu offset. Chỉ chuẩn hóa UTC khi cấu hình host/nguồn xác nhận được; phần còn lại ghi `unknown` [S3, M: lab `ait-v21-01`]. |

Các tệp định dạng Syslog truyền thống (`auth.log`, `dnsmasq.log`) không ghi năm `YYYY` trong từng dòng; năm phải suy từ tệp cấu hình `dataset.yaml` của từng kịch bản [S3, S4]. Ngoài ra, trên bản V2.0 cũ, kịch bản `wilson` được mô tả chạy `27/01–01/02/2022`, nhưng cấu hình `dataset.yaml` của bản V2.1 ghi `2022-02-03` đến `2022-02-09` UTC [S1, S3].

## 7. Thành phần dữ liệu

| Thuộc tính | Giá trị |
|---|---|
| Record Unit | Một dòng log văn bản hoặc một bản ghi JSONL theo từng nguồn; một thao tác nghiệp vụ (ví dụ lệnh `sudo` hoặc lượt truy vấn DNS) có thể sinh nhiều dòng liên tiếp [S2, S4] |
| Quy mô công bố | 8 gói `*_no-pcaps.zip` (~6,44 GB nén, ~69 GiB giải nén), gồm 8 kịch bản độc lập với hàng chục máy ảo Linux mỗi kịch bản và chuỗi tấn công 5 bước trên mỗi kịch bản [S1, S2] |

| File / bảng | Record Unit | Nội dung | Quy mô theo tài liệu |
|---|---|---|---|
| `gather/<host>/logs/*` | Dòng log văn bản / JSONL | Toàn bộ nhật ký hệ thống, dịch vụ, ứng dụng và NIDS gom từ các máy ảo | 8 kịch bản `*_no-pcaps.zip` (~6,44 GB nén) [S1, S3] |
| `labels/<host>/logs/*` | Bản ghi JSONL ánh xạ theo số dòng (`line`) | Nhãn đối chứng từng dòng tương ứng đối xứng đường dẫn với `gather/` | Tệp nhãn đi kèm từng kịch bản [S1, S4] |
| `gather/attacker_0/logs/attacks.log` | Dòng mốc thời gian kịch bản | Nhật ký bắt đầu/kết thúc từng bước tấn công của máy tấn công | 1 tệp mỗi kịch bản [S3, S4] |
| `dataset.yaml`, `environment/model/context.yml` | Metadata cấu hình YAML | Khung thời gian `[start, end]`, danh sách nhân viên, vai trò máy chủ, cấu trúc mạng | 1 bộ mỗi kịch bản [S3] |
| `rules/*.yaml`, `processing/config/*.yaml` | Quy tắc gán nhãn YAML | Bộ luật biểu thức chính quy và điều kiện đối sánh để sinh `labels/` | Đi kèm gói xử lý `kyoushi-dataset` [S4] |

| Nhóm trường | Trường | Ý nghĩa theo tài liệu |
|---|---|---|
| Siêu dữ liệu kịch bản | `scenario`, `host`, `rel_path` | Định danh công ty giả lập (1 trong 8 kịch bản), tên máy ảo và đường dẫn tệp log [S3, S4] |
| Thời gian | `timestamp` (Syslog / ISO-8601 / Epoch) | Thời điểm sự kiện cần parser và bằng chứng timezone theo nguồn; `audit.log` dùng Unix epoch kèm `serial`, Syslog thiếu năm [S3, S4] |
| Tài khoản & Phiên | `user`, `auid`, `uid`, `ses`, `CN` | Tài khoản Linux/PAM, ID kiểm toán hạt nhân (`4294967295` nghĩa là chưa gán phiên người dùng), tên chứng chỉ OpenVPN [S3, S4] |
| Mạng & Web | `client_ip`, `method`, `uri`, `status`, `bytes`, `user_agent`, `qname` | Địa chỉ IP nội bộ/VPN, thông tin yêu cầu HTTP Apache và tên miền truy vấn DNS [S3, S4] |
| Nhãn (tách riêng) | `line`, `labels`, `rules` (trong `labels/`) | Số thứ tự dòng 1-based trong tệp log gốc, danh sách nhãn pha tấn công và tên quy tắc khớp [S4] |

## 8. Thu thập, lựa chọn và xử lý trước khi công bố

### 8.1. Đường thu thập

**Cách thu thập:** Gom trực tiếp toàn bộ tệp log từ `/var/log/` của các máy ảo sau khi kết thúc kịch bản vào nhánh `gather/<host>/logs/`; riêng chỉ số tài nguyên CPU/hệ thống được thu qua Metricbeat và Logstash nội bộ [S2, S3].

### 8.2. Phạm vi dữ liệu

**Mức đầy đủ:** Một phần (đối với biến thể `*_no-pcaps.zip` do loại bỏ tệp bắt gói tin mạng `.pcap`), nhưng giữ đầy đủ toàn bộ tệp log hệ thống, ứng dụng và NIDS trên mọi máy ảo trong kịch bản [S1, S2].

| Khía cạnh | Phần được giữ lại | Phần bị loại bỏ | Kiểu tiêu chí | Ảnh hưởng tới phân tích | Nguồn |
|---|---|---|---|---|---|
| User | Toàn bộ nhân viên nội bộ, nhân viên từ xa qua VPN, đối tác email ngoài và kẻ tấn công giả lập trên 8 kịch bản | Người dùng thật; biến động nhân sự (nghỉ việc, đổi vai trò) | Theo mục đích nghiên cứu | Không đánh giá được thay đổi vai trò hợp lệ hoặc hành vi người thật | [S2, S3] |
| Loại tài khoản | Nhân viên thường, quản trị viên (`ssh_admin`/`sudo`), tài khoản hệ thống (`root`), tài khoản dịch vụ (`www-data`...) | Tài khoản Active Directory / Windows, tài khoản SSO đám mây | Theo mục đích nghiên cứu | Phải tách tài khoản hệ thống/dịch vụ (`root`, `cron`, `www-data`) khỏi nhân viên trước khi lập baseline | [S3, S4] |
| Host / thiết bị | Toàn bộ máy ảo Linux (máy chủ DMZ/Intranet, VPN, firewall/DNS, máy trạm nhân viên, máy tấn công) | Máy trạm Windows/macOS, thiết bị di động | Theo mục đích nghiên cứu | Chỉ đại diện hạ tầng máy chủ và máy trạm Ubuntu Linux | [S2, S3] |
| Dịch vụ / nguồn log | Toàn bộ log hệ thống, PAM/SSH/`su`/`sudo`, Auditd, Apache, Exim4, OpenVPN, Dnsmasq, Suricata, Metricbeat | Tệp bắt gói tin mạng `.pcap` (trong bản `*_no-pcaps.zip`); log MFA/SSO | Theo kỹ thuật / tiện lợi (bỏ `.pcap` giảm dung lượng) | Đủ phân tích log đa nguồn nhưng không kiểm tra được payload gói tin thô | [S1, S2] |
| Loại sự kiện | Mọi sự kiện thành công, thất bại và tác vụ định kỳ `cron` 24/7 từ lúc dựng máy đến khi thu hồi | Xác thực đa yếu tố (MFA), đổi thông tin khôi phục tài khoản | Giữ toàn bộ (trong phạm vi phần mềm testbed) | Chứa cả log dựng hạ tầng (Ansible) trước mốc `start` chính thức, cần lọc khi tính hành vi nền | [S2, S3] |
| Địa lý / vùng mạng | Lưu lượng giữa 3 vùng mạng ảo hóa cục bộ (Internet giả lập, DMZ, Intranet) | Lưu lượng Internet công cộng đa quốc gia | Theo mục đích nghiên cứu | Không dùng cho phân tích GeoIP/ASN hay di chuyển bất khả thi | [S3] |
| Khối lượng | Không cắt giới hạn dòng trên mỗi máy ảo | Thời lượng giới hạn 4–6 ngày mỗi kịch bản | Theo kỹ thuật / mục đích nghiên cứu | Khó đánh giá hành vi dài hạn nhiều tháng và ước lượng tỷ lệ báo động giả dài hạn | [S1, S2] |

### 8.3. Ẩn danh hóa

Nhà phát hành **không áp dụng ẩn danh hóa** vì toàn bộ tổ chức, tên nhân viên, email, hostname và địa chỉ IP đều là dữ liệu giả lập không chứa PII thật [S2, S3]. Khi xử lý trong pipeline và báo cáo của dự án ABSG, nhóm áp dụng băm giả danh một chiều (`USR_*`, `IP_*`, `HOST_*`) theo từng `scenario` để tuân thủ quy tắc bảo vệ định danh.

| Thực thể | Có ẩn danh không | Cách ẩn danh | Nhất quán giữa các bản ghi / file | Giữ được quan hệ giữa các thực thể |
|---|---|---|---|---|
| User | Không (tên giả lập) | Không áp dụng từ nguồn | Có (trong cùng 1 kịch bản; 8 kịch bản độc lập nhau) | Có [S2, S3] |
| IP | Không (IP testbed cục bộ) | Không áp dụng từ nguồn | Có (trong cùng 1 kịch bản) | Có [S3] |
| Host | Không (tên máy ảo testbed) | Không áp dụng từ nguồn | Có (trong cùng 1 kịch bản) | Có [S3] |

### 8.4. Known Gaps / Errors

| Vấn đề | Phạm vi | Nguồn |
|---|---|---|
| Biến thể kịch bản `shaw` ẩn lưu lượng rò rỉ dữ liệu khỏi nhật ký DNS (vắng `dnsteal` trên `dnsmasq.log`) | Kịch bản `shaw`, nguồn `core_dns` | [S1, S2] |
| Biến thể kịch bản `wheeler` bỏ bước bẻ khóa mật khẩu (*John the Ripper*) nên không có nhãn tải CPU | Kịch bản `wheeler`, nguồn `core_cpu_metric` | [S1, S2] |
| Lệch khung thời gian kịch bản `wilson` giữa tài liệu bản V2.0 cũ (`27/01–01/02/2022`) và cấu hình V2.1 (`03/02–09/02/2022`) | Kịch bản `wilson`, `dataset.yaml` | [S1, S3] |
| Định dạng Syslog thiếu năm `YYYY`; tồn tại tệp xoay vòng rỗng (0 byte) và tệp ghi trùng (`mail.info` vs `mail.log` qua `rsyslog`) | Cả 8 kịch bản, `auth.log`, `dnsmasq.log`, `mail.*` | [S3, S4] |

## 9. Nhãn

| Thuộc tính | Giá trị |
|---|---|
| Label Availability | Có — gồm thư mục `labels/` (nhãn từng dòng) và tệp `attacks.log` (mốc thời gian bước tấn công) [S1, S4] |
| Labeling Method | Tự động theo quy tắc có ngữ cảnh xuất xứ (*Provenance-guided Rule Matching*): `kyoushi-dataset` đối chiếu mốc thời gian/tham số từ nhật ký máy tấn công với bộ quy tắc `rules/*.yaml` [S2, S4] |
| Mức chi tiết của nhãn | Hai mức: (1) mức **bản ghi** (số dòng 1-based trong `labels/`), và (2) mức **kịch bản / bước tấn công** (`attacks.log`) [S4] |
| Độ phủ | Nhãn phản ánh các dòng khớp quy tắc của tác giả; nguồn ngoài `rules/*.yaml` có thể không có nhãn dòng. Vắng annotation nghĩa là **chưa được gắn nhãn**, không phải benign đã xác minh. Không có tập âm tính độc lập để tính tỷ lệ báo nhầm thực tế [S2, S4; M: lab `ait-v21-01`]. |

| Trường / file nhãn | Giá trị | Ý nghĩa theo tác giả | Giới hạn diễn giải |
|---|---|---|---|
| `labels/<host>/logs/*` (`labels`) | `dnsteal`, `attacker_vpn`, `network_scan`, `service_scan`, `dns_scan`, `wpscan`, `dirb`, `attacker_http`, `webshell_cmd`, `escalate`, `attacker_change_user`, `escalated_command`... | Dòng log khớp quy tắc sinh ra từ hành động của kẻ tấn công trong chiến dịch [S4] | Một dòng thường mang nhiều nhãn phân cấp (multilabel); số lượng dòng chênh lệch rất lớn giữa pha quét ồn ào và pha leo thang đặc quyền `su`/`sudo`, không đại diện số vụ tấn công độc lập |
| `gather/attacker_0/logs/attacks.log` | Tên bước tấn công + mốc `[start, end]` | Mốc thực thi kịch bản tấn công trên máy `attacker_0` [S3, S4] | Dữ liệu điều phối nội bộ của testbed; tuyệt đối không dùng làm đặc trưng đầu vào mô hình |

Ngữ nghĩa nhãn dạng máy đọc sẽ được khai báo trong [label_registry.yaml](../../../contracts/label_registry.yaml) khi tích hợp mapping cho `ait_lds`. Trường nhãn không được dùng làm feature khi suy luận.

## 10. Hướng dẫn sử dụng của tác giả

| Thuộc tính | Giá trị |
|---|---|
| Intended Use | Đánh giá và so sánh hệ thống phát hiện xâm nhập (HIDS/NIDS), phát hiện bất thường chuỗi log, tương quan cảnh báo đa nguồn (SIEM), tái dựng chuỗi tấn công nhiều bước và học liên kết đa tổ chức [S1, S2] |
| Not Recommended For | Sử dụng cho mục đích thương mại (giấy phép `CC BY-NC-SA 4.0`) [S1]; các tác giả cũng lưu ý dữ liệu testbed tổng hợp có thời lượng ngắn nên không thay thế hoàn toàn đánh giá dài hạn trên mạng sản xuất thực tế [S2] |

## 11. Đánh giá mức phù hợp với dự án

Nhóm đánh giá dựa trên mục 1–10.

| Hướng nghiên cứu | Đánh giá | Căn cứ (dẫn mục) |
|---|---|---|
| Khảo sát chuỗi xác thực và leo thang trên cùng host Linux | **Conditional** | `auth.log`/`audit.log` có tín hiệu ứng viên; phải xác định vai trò actor của `acct`, thứ tự thời gian và ranh giới session. Nhãn dòng hỗ trợ đối chiếu hồi cứu, chưa xác nhận ca chiếm quyền độc lập (mục 4, 6, 9). |
| Tương quan VPN – Web – Auth – Audit – DNS | **Conditional** | Có nhiều nguồn trong cùng testbed nhưng cần chứng minh khóa nối account/host/IP và thời điểm khả dụng cho từng cặp nguồn; không gộp tám testbed thành một tổ chức (mục 3, 4, 6). |
| Đánh giá tổng quát hóa chéo giữa các tổ chức độc lập (Cross-Scenario Split) | **Conditional** | Có 8 mạng doanh nghiệp độc lập (0% trùng thực thể), nhưng chỉ có 8 chiến dịch tấn công nên cỡ mẫu cấp chiến dịch nhỏ (mục 3, 9) |
| Hành vi nền UEBA cá nhân hóa theo thời gian & khởi động lạnh | **Conditional** | Thời lượng mỗi kịch bản chỉ 4–6 ngày và nhân viên là máy trạng thái nên hành vi nền đều hơn người thật; phải tách tài khoản hệ thống `root`/`cron` (mục 5, 6, 8.2) |
| Risk-Based Authentication theo địa lý (`GeoIP/ASN`), di chuyển bất khả thi | **Not Evaluable** | Toàn bộ IP thuộc dải mạng ảo hóa cục bộ, không có dữ liệu địa lý thật (mục 5.2, 8.2) |
| Xác thực đa yếu tố (`MFA/OTP`), SSO đám mây, khôi phục tài khoản, phun mật khẩu quy mô lớn | **Not Evaluable** | Hệ thống testbed không triển khai MFA/SSO và không có luồng xác thực đám mây (mục 4, 8.2) |
| Đánh giá độ trễ thu thập/khả dụng (`ingested_at`, `available_at`) và tỷ lệ báo động giả SOC dài hạn | **Not Evaluable** | Log gom từ `/var/log/` không có mốc độ trễ thu nhận và thời lượng chỉ 4–6 ngày (mục 6, 8.1, 8.2) |

**Vai trò đề xuất:** Nhóm đánh giá `ait_lds` dùng làm **Dataset bổ trợ đa nguồn (Complementary Multi-source Benchmark)** để kiểm thử pipeline chuẩn hóa log Linux/mạng đa định dạng, tương quan cảnh báo 5 tầng và phát hiện leo thang đặc quyền hậu xâm nhập. Không thay thế được `rba` (cho bài toán đăng nhập SSO/RBA), `cert` (cho UEBA dài hạn nhiều tháng) hay sandbox nội bộ của dự án.

**Điểm cần kiểm chứng khi làm EDA:**
- Kiểm kê toàn bộ 8 gói `*_no-pcaps.zip`: xác nhận số tệp, dung lượng của 8 họ nguồn cốt lõi so với `suricata`/`logstash`, số tệp rỗng (0 byte) và số nhóm tệp trùng mã băm SHA-256 (`mail.info` vs `mail.log`) (mục 4, 8.4).
- Kiểm chứng khung thời gian thực tế của kịch bản `wilson` trên V2.1 so với tài liệu V2.0 cũ và đo số lượng bản ghi sinh ra ngoài khung `[start, end]` do quá trình Ansible khởi tạo máy ảo (mục 6, 8.2).
- Xác minh tỷ lệ trống định danh tài khoản trên `core_http_access` / `core_dns` và khả năng bắc cầu danh tính qua địa chỉ IP + phiên OpenVPN (mục 4).
- Đo mức độ áp đảo khối lượng của tài khoản hệ thống (`root/cron`, `www-data`) so với nhân viên giả lập và tốc độ hội tụ khởi động lạnh (cold-start) trong 4–6 ngày (mục 5.2, 8.2).
- Kiểm tra trùng ngữ nghĩa cùng giây giữa `auth.log` và `audit.log` khi thực thi `sudo` (mục 7).
- Kiểm chứng độ khớp tham chiếu của toàn bộ tệp nhãn trong `labels/` (số nhãn mồ côi), mức độ mất cân bằng nhãn giữa pha quét Web/DNS với pha leo thang đặc quyền (`su`/`sudo`), hai biến thể `wheeler`/`shaw`, và nguy cơ học nhầm theo vị trí thời gian cuối kịch bản (mục 8.4, 9).

> Kiểm chứng trên toàn dữ liệu và các phát hiện định lượng: xem [báo cáo EDA AIT-LDS v2.1](../../../reports/eda/ait_lds/report.md) và 3 notebook trong `notebooks/eda/ait_lds/`.

### Feature ứng viên và phép kiểm EDA

Đây là **giả thuyết cần kiểm**, chưa phải feature đã được chọn cho mô hình. Đơn vị của các phép đếm phải là `scenario–host–account` hoặc `scenario–host`; `acct` trong audit có thể là tài khoản bị tác động thay vì người thực hiện. EDA A kiểm độ phủ trường và thời gian; EDA B chỉ đo hành vi trên development snapshot; EDA C kiểm thời điểm khả dụng và leakage.

| Ứng viên | EDA giải thích điều gì | Điều kiện để phù hợp HKDN | Trạng thái hiện tại |
|---|---|---|---|
| Số event xác thực theo cửa sổ | Nhịp hoạt động trên một host, tỷ lệ thiếu thời gian/định danh | Parser xác định đúng loại event và account; chỉ dùng event đã có trước cutoff | Conditional; mới đo độ phủ nguồn |
| Số event `su`/`sudo` và loại audit | Tần suất thao tác đặc quyền và thay đổi loại hành động | Phân biệt actor với target; loại log và timestamp đáng tin | Conditional; chưa xác nhận actor |
| Loại event audit mới trong lịch sử | Loại hoạt động lần đầu quan sát trong lịch sử ngắn của nhóm | Cần warm-up, cutoff và xử lý đồng thời; không dùng nhãn | Chỉ có số đo hồi cứu của lab, chưa là feature online |
| Mã `ses` trong audit | Khả năng nhóm event cùng mã phiên | Kiểm biên mở/đóng, tái sử dụng mã và namespace host | Chưa đủ căn cứ gọi là phiên đăng nhập |
| Volume DNS/HTTP theo host | Biến động hoạt động phụ trợ | Khóa nối sang account có chứng cứ; không suy từ IP đơn lẻ | Tín hiệu host, chưa là feature tài khoản |
| Vị trí, ASN, MFA, thiết bị quen thuộc | Những trục RBA thường dùng | Nguồn phải có trường gốc tương ứng | Not applicable: AIT không cung cấp |

`labels/`, `attacks.log`, `context.yml` và tên kịch bản chỉ dùng để kiểm hồi cứu hoặc mô tả phạm vi. Chúng không phải feature tại thời điểm chấm. Mỗi kết luận sau EDA phải dẫn tới run, mẫu số và giới hạn trong `reports/eda/ait_lds/report.md`.

## 12. Phạm vi resource đã kiểm trong EDA A và đưa vào B/C

| Nhóm nguồn | Đơn vị quan sát | Khảo sát A | Mapping và B/C | Giới hạn |
|---|---|---|---|---|
| `auth.log*` | Một dòng syslog trên host | Đọc 73.373 dòng vật lý trong 8 ZIP | Chỉ các mẫu SSH/PAM/sudo có ngữ nghĩa rõ; 70.443 event chuẩn hóa, 2.930 dòng DLQ ở run `ait-auth-team2-v1` | Dòng thiếu năm/offset; năm lấy từ `dataset.yaml`, thời điểm khả dụng không biết. |
| `audit.log*` | Một record auditd; nhiều record có thể thuộc cùng thao tác | 222.570 dòng, cùng `auth.log*` đạt 228 file và 295.943 dòng | Chưa mapping vào snapshot B/C | `acct` có thể là target; cần ghép `msg=audit(ts:id)` và xác minh actor theo record type. |
| Suricata, DNS, Apache, Exim, Dovecot và syslog khác | Cảnh báo, yêu cầu dịch vụ hoặc thông điệp hệ thống theo định dạng riêng | Kiểm kê/đối chiếu ở mức có thể; các mục A toàn corpus chưa đủ parser giữ `not_measured` | Chưa đưa vào `account_events` B/C | Chưa chứng minh khóa account và grain tương thích; không suy account từ IP đơn lẻ. |
| `labels/` và metadata kịch bản | Annotation theo file/dòng, cấu hình và mốc tấn công | Kiểm tham chiếu và mô tả phạm vi | Tách khỏi event/feature | Thiếu annotation không đồng nghĩa benign; tám scenario đã được quan sát trước khi đăng ký split. |

Tám ZIP trong manifest là đơn vị Survey; `auth_log_archives` là inventory logic của chính tám ZIP để reader dùng chung, không tạo thêm dữ liệu nguồn. Định danh trước HMAC được giới hạn theo `scenario` và `host`; không nối tài khoản xuyên hai phạm vi này. Snapshot B/C dùng sáu scenario development (51.907 event); hai scenario holdout có 18.536 event và không dùng để chọn feature. Các con số trên là phạm vi `auth.log*`, không thay mẫu số toàn corpus của EDA A.

## 13. Tài liệu tham chiếu

- **[S1]** Landauer, M., Skopik, F., Frank, M., Hotwagner, W., Wurzenberger, M., & Rauber, A. *AIT Log Data Set V2.1* [Data set]. Zenodo, <https://zenodo.org/records/19483937>, DOI `10.5281/zenodo.19483937`. v2.1 (truy cập 2026). Nội dung dùng: thông tin định danh, giấy phép, biến thể `*_no-pcaps.zip`, quy mô, biến thể kịch bản (mục 1, 2, 4, 6–10).
- **[S2]** Landauer, M., Skopik, F., Frank, M., Hotwagner, W., Wurzenberger, M., & Rauber, A. *Maintainable Log Datasets for Evaluation of Intrusion Detection Systems*. IEEE Transactions on Dependable and Secure Computing, 20(4), 3466–3482, 2023. DOI `10.1109/TDSC.2022.3201582`. Nội dung dùng: động cơ, kiến trúc testbed Kyoushi, tính xác thực, giới hạn sử dụng (mục 1–6, 8–10).
- **[S3]** AIT-AECID. *Kyoushi Testbed Environment* (`README.md`) và các tệp cấu hình đi kèm 8 gói dữ liệu (`dataset.yaml`, `environment/model/context.yml`). <https://github.com/ait-aecid/kyoushi-environment>. Nội dung dùng: cấu trúc tổ chức giả định, phần mềm dịch vụ, múi giờ UTC, khung thời gian 8 kịch bản, phạm vi thu thập (mục 1, 3–8).
- **[S4]** AIT-AECID. *Kyoushi Dataset Processing and Labeling Package* và bộ quy tắc đi kèm trong gói (`rules/*.yaml`, `processing/config/*.yaml`, `attacks.log`). <https://github.com/ait-aecid/kyoushi-dataset>. Nội dung dùng: nguồn log, đơn vị bản ghi, phương pháp gán nhãn Provenance-guided Rule Matching, danh mục nhãn (mục 4, 7–9).
