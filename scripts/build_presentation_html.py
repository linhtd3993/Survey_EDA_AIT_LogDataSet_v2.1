"""Build a portable Vietnamese report from a verified Team 2 checkout.

Usage: python scripts/build_presentation_html.py --source-root PATH
The output embeds its figures and needs neither a server nor internet access.
"""

import argparse
import base64
import hashlib
import html
import json
import subprocess
from collections import Counter
from pathlib import Path


def esc(value):
    return html.escape(str(value))


def fmt(value):
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:,.3f}".replace(",", "_").replace(".", ",").replace("_", ".")
    if isinstance(value, int):
        return f"{value:,}".replace(",", ".")
    return str(value)


def table(headers, rows):
    return '<div class="table-wrap"><table><thead><tr>' + ''.join(
        f'<th>{esc(h)}</th>' for h in headers
    ) + '</tr></thead><tbody>' + ''.join(
        '<tr>' + ''.join(f'<td>{esc(fmt(c))}</td>' for c in row) + '</tr>' for row in rows
    ) + '</tbody></table></div>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] /
                        'reports/presentation/ait_lds_survey_eda.html')
    args = parser.parse_args()
    root = args.source_root.resolve()
    result_dir = root / 'reports/eda/ait_lds'
    data = {s: json.loads((result_dir / f'results_{s}.json').read_text(encoding='utf-8'))
            for s in ('a', 'b', 'c')}
    expected_runs = {
        'a': 'ait_lds-A-20261201T233006Z-f906280aaa62',
        'b': 'ait_lds-B-20261201T233026Z-0bcbe33637fc',
        'c': 'ait_lds-C-20261201T233033Z-3f9dd8721e06',
    }
    for stage, expected in expected_runs.items():
        if data[stage]['run']['run_id'] != expected:
            raise ValueError('This editorial report targets the 02/12/2026 runs. '
                             'Review narrative and numbers before using newer results.')
    revision = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    base = ('https://github.com/luutuantrinh/intern2_sgod_uth_2026_account_data_scientists/blob/'
            + revision + '/intern2_sgod_uth_2026_account_data_scientists_team2/')
    figure_count = 0

    def rows(stage, item, table_id=None):
        tables = data[stage]['items'][item]['tables']
        return next(t['rows'] for t in tables if table_id is None or t['table_id'] == table_id)

    def fig(stage, suffix, title, caption):
        nonlocal figure_count
        artifact = next(a for a in data[stage]['artifacts']
                        if a.get('kind') == 'figure' and a['path'].endswith(suffix))
        path = (root / artifact['path']).resolve()
        if not path.is_relative_to(root):
            raise ValueError('Figure escapes source checkout')
        payload = path.read_bytes()
        figure_count += 1
        return (f'<figure><h4>{esc(title)}</h4><img alt="{esc(title)}" '
                f'src="data:image/png;base64,{base64.b64encode(payload).decode()}" '
                f'loading="lazy"><figcaption><strong>Hình {figure_count}.</strong> {esc(caption)}'
                f'<small>Nguồn: {esc(data[stage]["run"]["run_id"])} · '
                f'{esc(", ".join(artifact["item_ids"]))}</small></figcaption></figure>')

    volume = rows('b', 'B1.1')[0]
    concentration = rows('b', 'B1.2')[0]
    coverage = rows('c', 'C1')
    distributions = rows('c', 'C2')
    replay = rows('c', 'C5')[0]
    titles = ['Tóm tắt điều hành', 'Dataset và phạm vi', 'Quy trình thực hiện',
              'EDA A · Cấu trúc và chất lượng', 'EDA B · Hành vi',
              'EDA C · Feature', 'Mức phù hợp với HKDN', 'Hạn chế và bằng chứng']
    nav = ''.join(f'<a href="#s{i}"><span>0{i}</span>{t}</a>' for i, t in enumerate(titles, 1))
    sections = []

    def section(number, body):
        sections.append(f'<section id="s{number}"><div class="eyebrow">PHẦN 0{number}</div>'
                        f'<h2>{titles[number-1]}</h2>{body}</section>')

    section(1, '''
<p class="lead">AIT-LDS v2.1 phù hợp <strong>có điều kiện</strong> cho nghiên cứu hành vi xác thực Linux và feature lịch sử trong HKDN. Giá trị chính nằm ở cách diễn giải actor, phiên và thao tác theo thời gian; khả năng đánh giá phát hiện chiếm quyền tài khoản thực tế còn hạn chế.</p>
<div class="cards"><article><b>8</b><span>scenario / archive no-pcaps</span></article><article><b>70.443</b><span>event chuẩn hóa từ auth.log</span></article><article><b>51.907</b><span>event development dùng cho B/C</span></article><article><b>4</b><span>feature ứng viên đã profile</span></article></div>
<h3>Câu chuyện cần trình bày</h3>
<p>Survey xác định dataset được tạo trong testbed, có nhiều họ log và nhãn theo dòng. EDA A kiểm tra dữ liệu thực để chọn phạm vi có thể đọc đúng. Reader riêng chuẩn hóa auth.log thành event; EDA B tìm đặc điểm hành vi trong development; EDA C đánh giá bốn feature từ những hành vi đó.</p>
<div class="callout"><strong>Quyết định đề xuất: sử dụng cho nghiên cứu offline có điều kiện.</strong> Có thể khảo sát tần suất hoạt động, failed login, độ mới thao tác và lịch sử mạng. Cần giữ namespace actor và trạng thái thiếu dữ liệu; chưa dùng kết quả này để kết luận chất lượng detector ATO hay khả năng vận hành online.</div>
<h3>Ba kết quả có ảnh hưởng đến quyết định</h3>
<ul><li>Hành vi tập trung: khoảng 26,55% nhóm tài khoản tạo ra 80% event. Một ngưỡng khối lượng chung dễ phản ánh khác biệt loại tài khoản hơn là rủi ro.</li><li>IP nguồn chỉ xuất hiện ở nhóm login: 838/51.907 event (khoảng 1,61%). Feature mạng có phạm vi quan sát hẹp hơn feature đếm hoạt động.</li><li>Bốn feature tính được tại 51.610/51.907 scoring units (99,43%). Kiểm replay cho 1.000 units có 0 mismatch trong 4.000 phép so sánh; kết quả chứng minh tính nhất quán theo thời gian nguồn trong mẫu đã kiểm.</li></ul>
<p class="muted">Báo cáo này tổng hợp bằng chứng kỹ thuật hiện có. Trạng thái CI, phê duyệt PR và nghiệm thu của Team 2 cần được xác minh riêng.</p>
''')

    section(2, '''
<h3>2.1. Dữ liệu ghi lại điều gì?</h3>
<p>AIT-LDS dùng hạ tầng Linux ảo hóa với phần mềm thật; hoạt động nhân viên và tấn công được sinh bằng mô phỏng. Biến thể đã khảo sát gồm tám archive <code>*_no-pcaps.zip</code>, giữ log và nhãn nhưng không gồm gói tin PCAP. Tám scenario là fox, harrison, shaw, wardbeck, wheeler, wilson, russellmitchell và santos.</p>
<p>Log có thể gồm auth/PAM/SSH/su/sudo, auditd, Web, VPN, DNS, email, Suricata và chỉ số hệ thống. Mỗi loại có cấu trúc và đơn vị quan sát riêng. Khả năng có dữ liệu trong archive cần được phân biệt với khả năng đã parser, mapping và phân tích đầy đủ trong contribution hiện tại.</p>
''' + table(['Tầng phạm vi', 'Đầu vào / đơn vị', 'Kết luận có thể sử dụng'], [
        ['Survey / inventory', '8 archive và các họ log', 'Hiểu nguồn gốc, file, nhãn và giới hạn của corpus'],
        ['EDA A', 'File, dòng vật lý; audit/auth và năm nhóm nguồn cho timestamp', 'Kết quả có phạm vi theo từng phép kiểm; chưa có profile schema cho mọi resource'],
        ['Mapping / normalize', '73.373 dòng auth.log*', '70.443 standardized event, 2.930 DLQ'],
        ['EDA B/C', '51.907 development event từ snapshot ait-auth-team2-v1', 'Hành vi và feature trong phạm vi auth, không đại diện toàn bộ log'],
    ]) + '''
<h3>2.2. Actor và thời gian phải được hiểu theo ngữ nghĩa</h3>
<p>Cùng một chuỗi tên tài khoản trên hai máy hoặc hai scenario chưa chắc chỉ cùng một người. Actor cần gắn với namespace scenario–host và ngữ nghĩa record. Trong audit, <code>acct</code>, <code>uid</code>, <code>auid</code>, <code>ses</code> có vai trò khác nhau; không thể lấy bất kỳ trường nào làm actor hoặc session chỉ vì tên trường có vẻ phù hợp.</p>
<p>Syslog có thể thiếu năm và offset múi giờ. Chuẩn hóa thời gian phải có cấu hình nguồn/host làm căn cứ. Một dòng vật lý cũng chưa chắc tương ứng một thao tác nghiệp vụ độc lập: mở phiên, đóng phiên và ghi audit có thể mô tả các mặt khác nhau của một hoạt động.</p>
<div class="callout amber"><strong>Ý nghĩa đối với HKDN:</strong> 177 nhóm account trong development không được diễn giải thành 177 người dùng thật. Quan hệ account–device có thể chịu ảnh hưởng của namespace theo host; nó chưa chứng minh được hành vi di chuyển đa thiết bị.</div>
''')

    section(3, '''
<p>Quy trình theo hướng dẫn Team 2 đi từ khai báo nguồn và Survey đến EDA 01–03 rồi báo cáo. Với AIT, reader và snapshot là các phụ thuộc để EDA hành vi có đầu vào rõ nghĩa.</p>
<ol class="steps"><li><strong>Manifest và Survey</strong><p>Khai báo tám archive, checksum, release và datasheet; mô tả cấu trúc, nhãn, actor/time và mức phù hợp trước khi rút kết luận từ số liệu.</p></li><li><strong>EDA 01 / A</strong><p>Kiểm file, checksum, trường, timestamp và chất lượng trong phạm vi có parser. Ghi rõ phần chưa đo và phần không áp dụng.</p></li><li><strong>Reader, mapping và snapshot</strong><p>Reader ait_syslog_zip chuẩn hóa auth.log theo schema Team 2. Chạy normalize: 73.373 dòng → 70.443 event + 2.930 DLQ (khoảng 3,99% đầu vào). DLQ cần giữ để đối soát; tỷ lệ này không phải tỷ lệ mất log của toàn corpus.</p></li><li><strong>Chia development / holdout</strong><p>Snapshot adapter chứa 51.907 development event từ sáu scenario và 18.536 holdout event từ harrison/wheeler. B/C chỉ dùng development.</p></li><li><strong>EDA 02 / B → EDA 03 / C</strong><p>Phân tích hành vi, chốt bốn feature ứng viên, profile coverage/phân phối/ổn định và kiểm replay với cutoff nghiêm ngặt.</p></li><li><strong>Báo cáo và truy vết</strong><p>Lưu notebook có output, JSON theo schema và hình. Bản notebook source không output được dùng để ghim hash mã đã chạy.</p></li></ol>
<div class="callout amber"><strong>Phân biệt tiến độ:</strong> CLI chung đã có bằng chứng normalize. B/C đang dùng snapshot của adapter AIT. Chưa có bằng chứng đã chạy toàn chuỗi split/curate/freeze bằng CLI chung của Team 2; quyết định tích hợp phần này còn thuộc review kỹ thuật.</div>
<h3>Vai trò các nhóm file</h3>
''' + table(['Nhóm file', 'Mục đích khi nộp / khi chạy'], [
        ['data/sources/ait_lds.yaml', 'Khai báo nguồn và fingerprint archive'],
        ['research/datasets/datasheets/ait_lds.md', 'Survey, ngữ nghĩa record, phạm vi resource, giới hạn nghiệp vụ'],
        ['mappings/ait_lds/ + src/absg_data/ingestion/', 'Reader AIT và ánh xạ vào schema chung'],
        ['research/holdout_rules.md; protocols/; feature_specs/; feature_dictionaries/', 'Quy tắc chia tập, phạm vi đánh giá và định nghĩa feature'],
        ['notebooks/eda/ait_lds/01–03', 'Giải thích câu hỏi, thực thi và trình bày kết quả A/B/C'],
        ['src/ait_eda/ + scripts/', 'Logic đọc, chuẩn bị snapshot, phân tích và tái lập notebook/report'],
        ['reports/eda/ait_lds/', 'report.md, results_a/b/c.json, audit và hình làm bằng chứng'],
    ]))

    status_rows = [[s.upper(), len(data[s]['items']), ', '.join(
        f'{k}: {v}' for k, v in Counter(i['status'] for i in data[s]['items'].values()).items())]
        for s in data]
    section(4, '''
<p class="lead">Mục tiêu của EDA A là xác định dữ liệu nào đọc được và kết luận nào đủ căn cứ trước khi phân tích hành vi.</p>
''' + table(['Giai đoạn', 'Số mục', 'Trạng thái trong JSON'], status_rows) + '''
<h3>4.1. Định danh nguồn và tính toàn vẹn</h3>
<p>Tám archive đã được inventory và đo SHA-256. Đây là bằng chứng tái lập nguồn đầu vào. Việc checksum khớp chỉ xác nhận đúng bản dữ liệu; nó không chứng minh dữ liệu phù hợp cho mọi bài toán HKDN.</p>
<h3>4.2. Schema và missingness phụ thuộc loại log</h3>
<p>Field vắng mặt trong một loại audit record có thể là đặc tính cấu trúc. Ví dụ record không mô tả phiên người dùng có thể không chứa account/session. Vì thế cần xem coverage theo record type và phân biệt trường không tồn tại, token rỗng và giá trị sentinel.</p>
''' + fig('a', 'A4.1_profile.png', 'Coverage trường trong phạm vi audit đã đọc', 'Biểu đồ dùng để nhận biết trường nào có thể dùng và cần điều kiện theo record type. Không dùng tỷ lệ thiếu này để kết luận toàn bộ log AIT lỗi schema.') + '''
<h3>4.3. Thời gian cần lọc theo cửa sổ mô phỏng</h3>
<p>Bảng A6.5 ghi nhận 28.077.729 dòng ngoài cửa sổ mô phỏng và 3.065.577 dòng chưa xác định thời gian, trên mẫu số 225.191.589 dòng được xét. Đây là population của phép kiểm thời gian mở rộng, lớn hơn nhiều so với snapshot auth dùng ở B/C.</p>
''' + fig('a', 'A7.1_daily.png', 'Phân bố dòng theo ngày trong phạm vi kiểm thời gian', 'Các cụm ngày và phần ngoài cửa sổ là lý do cần lọc thời gian theo scenario trước khi xây baseline. Không gộp mọi ngày của tám môi trường thành một lịch sử người dùng duy nhất.') + '''
<h3>4.4. Vì sao vẫn có 31 mục chưa đo?</h3>
<p>Phần A đăng ký đủ 44 mục nhưng chưa có parser/schema cho mọi log family. Các phép đã có bảng trong audit/auth vẫn có thể mang trạng thái <code>not_measured</code> ở phạm vi toàn corpus. Đây là giới hạn phạm vi của kết luận; không có nghĩa cả 31 mục hoàn toàn không có dữ liệu quan sát.</p>
<p><code>not_applicable</code> dùng khi nguồn không có ngữ nghĩa phù hợp cho phép kiểm; <code>deviation</code> chỉ sai lệch đã quan sát, như timestamp đọc không được hoặc dòng ngoài cửa sổ. Không chuyển các trạng thái này thành “đạt” chỉ để đủ số lượng.</p>
''')

    section(5, '''
<p class="lead">EDA B mô tả 51.907 event development để chọn câu hỏi và feature phù hợp với hành vi thực sự quan sát được.</p>
<h3>5.1. Hoạt động phân bố không đều giữa các account</h3>
''' + table(['Chỉ số', 'Kết quả', 'Ý nghĩa'], [
        ['Nhóm account có namespace', volume['accounts'], 'Đơn vị account của snapshot, không phải số người thật'],
        ['Gini của khối lượng', concentration['gini'], 'Khối lượng tập trung, cần kiểm baseline theo nhóm'],
        ['Tỷ lệ account tạo 80% event', f"{100*concentration['account_fraction_for_80pct']:.2f}%", 'Không nên đặt một ngưỡng hoạt động chung cho mọi actor'],
        ['Success / failure / unknown', f"{volume['success']} / {volume['failure']} / {volume['unknown']}", 'Unknown cần được giữ riêng khi tính tỷ lệ kết quả'],
    ]) + fig('b', 'B1.2_b1_2_lorenz.png', 'Mức tập trung hoạt động theo account', 'Khoảng 26,55% account tạo 80% event. Tài khoản hệ thống và tác vụ định kỳ có thể tạo hoạt động lớn hợp lệ; khối lượng cao chưa phải bằng chứng tấn công.') + '''
<h3>5.2. Failed login là tín hiệu hữu ích, nhưng cần mẫu số đúng</h3>
<p>Trong snapshot có 590 event failure. Nhóm login có 838 event; các event session và thao tác khác có ngữ nghĩa outcome khác. Khi trình bày, phải ghi rõ tỷ lệ tính trên login hay trên toàn bộ event và không suy “unknown” là thành công.</p>
''' + fig('b', 'B1.1_b1_1_failure_hist.png', 'Phân phối tỷ lệ failure theo nhóm account', 'Dùng để nhận biết sự khác biệt giữa các account trước khi chọn feature failed-login history. Một account có ít event vẫn có thể có tỷ lệ failure cao; cần đọc cùng số lần thử.') + '''
<h3>5.3. Network novelty chỉ đo trên event có network</h3>
<p>B2 đánh giá 838 quan sát network, trong khi target device có 51.907 quan sát. Với network, tỷ lệ mới là khoảng 21,36% ở cửa sổ 1 ngày và 12,53% ở cửa sổ 7 ngày. Cửa sổ 7 ngày chỉ dùng lịch sử đã có trong các scenario ngắn; không bảo đảm có đủ bảy ngày quan sát cho mọi actor.</p>
''' + fig('b', 'B2_b2_novelty_rates.png', 'Độ mới của network và target device', 'Các cột có population khác nhau. “Mới” có thể đến từ cold start hoặc truy cập hợp lệ, cần thêm lịch sử trước khi diễn giải thành rủi ro.') + '''
<h3>5.4. Phiên là phép dựng lại, cần kiểm độ nhạy</h3>
<p>Ngưỡng inactivity 15/30/60 phút tạo lần lượt 13.285 / 3.433 / 441 phiên. Độ chênh lớn cho thấy phiên suy từ khoảng nghỉ rất nhạy với tác vụ định kỳ; chưa nên coi đây là session nghiệp vụ chuẩn.</p>
''' + fig('b', 'B3.2_b3_2_transition_matrix.png', 'Chuyển tiếp giữa các loại thao tác', 'Hai chuyển tiếp session_create → logout và logout → session_create chiếm phần lớn cặp liền kề. Chuỗi này phản ánh lifecycle phiên và hoạt động lặp lại; bản thân chuyển tiếp hiếm chưa xác nhận tấn công.') + '''
<h3>5.5. Missingness phản ánh loại event</h3>
''' + fig('b', 'B7_b7_missingness.png', 'Missingness theo action trong development', 'Network key có ở login nhưng vắng ở logout/session_create/user_impersonate. Không nên điền một IP giả vào các event không có trường mạng; cần giữ nghĩa thiếu và phạm vi quan sát.') + '''
<p>B có 18 mục đo được và 5 mục không áp dụng. Các phần không áp dụng gồm cửa sổ đột biến dài, chuỗi quyết định gateway, nhóm đồng cấp, ghép đa nguồn và quan hệ hàm bắt buộc không được nguồn quy định. Điều này giúp tránh áp dụng máy móc phép phân tích của RBA/LANL.</p>
''')

    feature_notes = {
        'prior_event_count_1h': ['Số event trước cutoff trong 1 giờ', 'Tần suất hoạt động; tác vụ cron hợp lệ có thể làm tăng'],
        'action_unseen_before': ['Action chưa từng có trong lịch sử trước cutoff', 'Đổi thao tác; dễ chịu ảnh hưởng cold start'],
        'failed_login_count_1h': ['Số failed login trước cutoff trong 1 giờ', 'Ứng viên cho thử sai / brute force; chưa có nhãn ATO để kiểm hiệu quả'],
        'distinct_network_count_24h': ['Số network key khác nhau trước cutoff trong 24 giờ', 'Đa dạng nguồn mạng trong phần có log; không phải GeoIP'],
    }
    section(6, '''
<p class="lead">EDA C kiểm tra bốn feature ứng viên rút từ B: tính được bao nhiêu, phân phối ra sao, có trùng lặp không và có dùng dữ liệu sau cutoff không.</p>
''' + table(['Feature', 'Định nghĩa', 'Cách sử dụng / giới hạn'], [[k, *v] for k, v in feature_notes.items()]) + '''
<h3>6.1. Khả năng tính: 99,43% với điều kiện lịch sử</h3>
''' + table(['Feature', 'Tính được', 'Thiếu lịch sử', 'Mẫu số', 'Tỷ lệ (%)'], [[r['feature'], r['computable'], r['insufficient_history'], r['denominator'], r['computable_pct']] for r in coverage]) + fig('c', 'C1_c1_coverage.png', 'Coverage của bốn feature trên scoring units development', '297 scoring units thiếu lịch sử theo quy tắc hiện tại. Coverage tính toán không đồng nghĩa 99,43% event có network key hoặc feature có sức phân biệt tấn công.') + '''
<h3>6.2. Phân phối cho thấy tín hiệu rất thưa</h3>
''' + table(['Feature', 'p50', 'p90', 'p99', 'Max', 'Tỷ lệ bằng 0 (%)'], [[r['feature'], r['p50'], r['p90'], r['p99'], r['maximum'], 100*r['zero_fraction_observed']] for r in distributions]) + '''
<p>Feature failed login bằng 0 ở khoảng 99,16% quan sát tính được; action mới bằng 0 ở khoảng 99,76%. Chỉ nhìn trung bình hoặc coverage sẽ che khuất tính thưa này. Cần phân tích phần đuôi và theo action thay vì mặc định feature hiếm là vô ích hoặc là tấn công.</p>
''' + fig('c', 'C2_c2_failed_login_count_1h.png', 'Phân phối số failed login trong giờ trước', 'p99 bằng 0 trong population này, nhưng maximum đạt 103. Phân phối có đuôi hiếm; histogram cần được đọc cùng bảng phân vị và mẫu số.') + '''
<p>distinct_network_count_24h hiện chỉ có giá trị 0 hoặc 1 trên các quan sát tính được. Vì vậy feature này chưa thể hiện được hành vi nhiều IP trong snapshot; giá trị 0 chủ yếu nói về lịch sử network quan sát được, chưa chứng minh actor không có hoạt động mạng khác.</p>
<h3>6.3. Tương quan và độ ổn định</h3>
''' + fig('c', 'C3_c3_feature_corr.png', 'Tương quan Spearman giữa các feature', 'Không có cặp nào đạt |rho| ≥ 0,95. Đây là kiểm tra trùng lặp theo tương quan; không chứng minh bốn feature độc lập hoặc đều hữu ích cho mô hình.') + fig('c', 'C4_c4_feature_stability.png', 'Độ ổn định feature giữa hai cửa sổ đã định', 'PSI của prior_event_count_1h khoảng 0,0677, ba feature còn lại ghi 0. Feature rất thưa có thể có histogram giống nhau; không suy PSI bằng 0 là ổn định dài hạn trong production.') + '''
<h3>6.4. Kiểm tra thời gian nguồn</h3>
''' + table(['Đơn vị kiểm', 'So sánh', 'Khớp', 'Sai lệch', 'Giả định'], [[replay['sample_size'], replay['comparisons'], replay['matches'], replay['mismatches'], replay['replay_assumption']]]) + '''
<p>Kiểm replay dùng event có thời gian <code>&lt; cutoff</code>, tránh đưa chính event đang chấm hoặc thông tin tương lai vào lịch sử. Native <code>available_at</code> chưa có, nên kiểm này chưa chứng minh feature tính được đúng thời điểm dữ liệu đến hệ thống online.</p>
''')

    section(7, '''
<p>Mức phù hợp được đánh giá theo câu hỏi nghiên cứu và khả năng quan sát, thay vì chỉ theo việc notebook chạy thành công.</p>
''' + table(['Nhu cầu của HKDN', 'Đánh giá', 'Căn cứ / điều kiện'], [
        ['Tần suất hoạt động actor', 'Phù hợp có điều kiện', 'Có timestamp và actor có namespace; tách account hệ thống và hoạt động định kỳ'],
        ['Lịch sử failed login', 'Phù hợp cho nghiên cứu', '590 failure trong development; feature có thể đếm strict-prior'],
        ['Action mới so với lịch sử', 'Phù hợp có điều kiện', 'Có action chuẩn hóa; cần xử lý cold start và các thay đổi hợp lệ'],
        ['Độ mới / đa dạng IP', 'Phạm vi hẹp', 'Chỉ 838 login event có network; feature đa dạng hiện tối đa bằng 1'],
        ['Phiên và chuỗi thao tác', 'Thăm dò có điều kiện', 'Phiên inactivity nhạy ngưỡng; chuỗi chủ yếu phản ánh lifecycle PAM'],
        ['Liên kết VPN–Web–Auth–Audit', 'Tiềm năng từ nguồn; chưa chứng minh trong B/C', 'Snapshot hiện tại chỉ dùng auth.log; cần mapping và join đa nguồn riêng'],
        ['MFA, recovery, GeoIP / impossible travel', 'Không đủ dữ liệu', 'Không có tín hiệu MFA/địa lý phù hợp; IP testbed không mang nghĩa vị trí thực'],
        ['Đánh giá detector ATO / false positive thực tế', 'Chưa đủ căn cứ', 'Nhãn kịch bản không tương đương ground truth account-compromise độc lập'],
        ['Vận hành online', 'Chưa chứng minh', 'Native available_at chưa biết; C5 chỉ kiểm source-time replay'],
    ]) + '''
<h3>Thông điệp khi báo cáo với team</h3>
<blockquote>“Em đã hoàn thành bộ Survey và EDA A/B/C cho phạm vi công bố của AIT, kèm reader/mapping auth.log và kết quả có truy vết. Dữ liệu dùng được cho khảo sát hành vi xác thực và feature lịch sử offline. Các phép thiếu ngữ nghĩa hoặc chưa có parser được ghi trạng thái rõ; phần tích hợp snapshot vào toàn chuỗi CLI chung và nghiệm thu cuối còn cần team review.”</blockquote>
<p>Đóng góp của bộ hồ sơ là giúp team biết nên dùng resource nào, feature nào có thể tính, phép phân tích nào cần tránh và cần thêm dữ liệu gì trước khi train/đánh giá. Sự hiện diện của report, hình và JSON không tự thay thế các quyết định đó.</p>
''')

    appendix = ''
    statuses = {'pass': 'Đạt trong phạm vi', 'deviation': 'Có sai lệch', 'not_measured': 'Chưa đo đủ phạm vi',
                'not_applicable': 'Không áp dụng', 'measured': 'Đã đo'}
    for s, j in data.items():
        appendix += f'<details><summary>{s.upper()} · {len(j["items"])} mục · {esc(j["run"]["run_id"])}</summary>'
        appendix += table(['Mục', 'Nội dung', 'Trạng thái', 'Giới hạn / bằng chứng'], [
            [key, item['title'], statuses[item['status']],
             item.get('reason') or 'Bảng: ' + ', '.join(t['table_id'] for t in item['tables'])]
            for key, item in j['items'].items()]) + '</details>'
    source_rows = []
    for s in data:
        p = result_dir / f'results_{s}.json'
        source_rows.append([p.name, data[s]['run']['run_id'], hashlib.sha256(p.read_bytes()).hexdigest()])
    section(8, '''
<h3>8.1. Những giới hạn phải đọc cùng kết quả</h3>
<ol><li><strong>Môi trường tổng hợp và thời gian ngắn.</strong> Hành vi Linux thật được tạo trong testbed. Kết quả khó đại diện cho thay đổi người dùng nhiều tháng hoặc tỷ lệ cảnh báo SOC thực tế.</li><li><strong>Nhãn có phạm vi riêng.</strong> Annotation theo dòng và phase tấn công không phải nhãn ATO độc lập. Không có annotation không đồng nghĩa benign.</li><li><strong>Exposure của holdout.</strong> Tám scenario đã từng được xem trong lab cũ. Partition harrison/wheeler phục vụ replay, không được gọi là blind evaluation; B/C hiện không dùng partition đó để chọn feature.</li><li><strong>Phạm vi parser.</strong> Auth snapshot chỉ là một phần của corpus. 31 mục A chưa đo đủ toàn corpus vẫn giữ nguyên trạng thái, dù một số có bảng ở tập con.</li><li><strong>Tích hợp pipeline.</strong> Đã có normalize chung; chưa xác nhận split/curate/freeze qua CLI chung. Kết quả EDA sử dụng adapter có rule chia tập rõ ràng.</li><li><strong>Phân biệt khả năng tính và hiệu quả.</strong> Coverage cao, replay khớp và tương quan thấp không chứng minh detector hoạt động tốt.</li><li><strong>Độ cũ của ghi chú trong JSON.</strong> A3.6 vẫn ghi lý do chưa có rule đăng ký ở thời điểm phép kiểm được xây dựng. Nhánh hiện tại đã có holdout rule, nhưng độ đủ mẫu ATO chưa chứng minh. Giữ nguyên JSON làm bằng chứng, đọc cùng protocol và giới hạn hiện hành.</li></ol>
<h3>8.2. Nguồn và phiên bản của báo cáo</h3>
<p>Bản HTML được biên soạn ngày 02/12/2026, lấy kết quả và biểu đồ từ checkout Team 2, không lấy các run lab cũ trong Practice Project. HTML nhúng toàn bộ hình nên có thể gửi như một file độc lập. Mỗi hình ghi run ID; bảng dưới ghi SHA-256 của JSON đầu vào.</p>
''' + table(['File kết quả', 'Run ID', 'SHA-256'], source_rows) +
        f'<p>Revision tài liệu nguồn: <code>{esc(revision)}</code>. Kết quả được commit trong bản sửa <code>15dac18</code>; metadata run ghi <code>15b51a4</code> và <code>git_dirty=true</code> vì được tạo trước commit sửa. Hash nguồn trong JSON là căn cứ truy vết mã thực thi. Commit <code>4db8d6e</code> chỉ cập nhật tài liệu; hash datasheet ghi ở lần chạy có thể khác bản datasheet sau biên tập.</p>' +
        '<ul class="sources">' + ''.join(f'<li><a href="{base+p}">{esc(label)}</a></li>' for label, p in [
            ['Báo cáo kỹ thuật Team 2', 'reports/eda/ait_lds/report.md'],
            ['Survey / datasheet và phạm vi resource', 'research/datasets/datasheets/ait_lds.md'],
            ['Protocol AIT', 'research/protocols/ait_lds.md'],
            ['Quy tắc holdout', 'research/holdout_rules.md'],
            ['EDA 01', 'notebooks/eda/ait_lds/01_structure_quality.ipynb'],
            ['EDA 02', 'notebooks/eda/ait_lds/02_behavior.ipynb'],
            ['EDA 03', 'notebooks/eda/ait_lds/03_features.ipynb'],
        ]) + '''</ul><h3>8.3. Tra cứu đủ 74 mục A/B/C</h3>
<p>Mở từng nhóm để đối chiếu phạm vi. Nội dung lý do dưới đây giữ nguyên theo JSON nguồn, bao gồm các diễn đạt tiếng Anh và ghi chú theo thời điểm chạy.</p>''' + appendix)

    css = '''
:root{--ink:#182d3b;--muted:#526875;--line:#dae4e6;--teal:#006c67;--paper:#fff;--bg:#eef3f3}*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:24px}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.75 "Segoe UI",Arial,sans-serif}aside{width:260px;position:fixed;inset:0 auto 0 0;background:#142e3b;color:#e3eeee;padding:34px 22px;overflow:auto}aside .brand{font-size:24px;font-weight:750;line-height:1.35;margin-bottom:24px}aside small{color:#9ebbc5}nav a{display:block;color:#d7e6eb;text-decoration:none;font-size:14px;padding:11px 4px;border-bottom:1px solid #36515d}nav a:hover,nav a.active{color:#77e5d4}nav span{color:#7b9da9;margin-right:10px}main{margin-left:260px;padding:40px clamp(22px,5vw,82px);max-width:1600px}header{padding:36px 0 30px;border-bottom:3px solid var(--teal)}h1{font-size:clamp(36px,4vw,60px);line-height:1.16;letter-spacing:-1.5px;margin:20px 0}h2{font-size:32px;line-height:1.3;margin:8px 0 24px}h3{font-size:23px;margin:32px 0 12px}h4{margin:0 0 18px;font-size:18px}p{margin:12px 0 20px}a{color:var(--teal);overflow-wrap:anywhere}.eyebrow{font-size:12px;letter-spacing:2px;font-weight:750;color:var(--teal)}.subtitle{font-size:20px;max-width:850px;color:var(--muted)}.tag{font-size:12px;border:1px solid #87b6af;border-radius:30px;padding:6px 12px;display:inline-block}.lead{font-size:21px;line-height:1.7}.muted,small{color:var(--muted)}section{padding:42px 0;border-bottom:1px solid #cbd7da;scroll-margin-top:18px}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:28px 0}.cards article{background:var(--paper);border:1px solid var(--line);border-top:3px solid var(--teal);padding:20px}.cards b{display:block;font-size:33px;line-height:1.3;color:var(--teal)}.cards span{font-size:13px;color:var(--muted)}.callout{background:#e0f0eb;border-left:4px solid var(--teal);padding:20px 24px;margin:24px 0}.amber{background:#fff2d8;border-color:#b87b17}.table-wrap{overflow-x:auto;margin:24px 0;border:1px solid var(--line);background:#fff}table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.6}th{text-align:left;background:#e0eaea;color:#26444d;font-weight:650}td,th{padding:12px 14px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}tr:last-child td{border-bottom:0}td:first-child{font-weight:600}figure{margin:28px 0;padding:24px;background:white;border:1px solid var(--line);break-inside:avoid}figure img{display:block;width:100%;height:auto;max-height:650px;object-fit:contain}figcaption{font-size:15px;color:#405863;border-top:1px solid var(--line);padding-top:16px;margin-top:16px}figcaption small{display:block;font-size:11px;margin-top:8px;overflow-wrap:anywhere}code{font:0.87em Consolas,monospace;background:#e0e8ea;padding:2px 5px;border-radius:3px;overflow-wrap:anywhere}li{margin:9px 0}.steps{padding-left:28px}.steps>li{padding-left:8px;margin:20px 0}.steps p{margin-top:4px}blockquote{margin:20px 0;background:#fff;border-left:4px solid var(--teal);padding:24px;font-size:19px}details{background:#fff;border:1px solid var(--line);margin:14px 0;padding:15px}summary{cursor:pointer;font-weight:600;font-size:14px;overflow-wrap:anywhere}button{background:var(--teal);color:#fff;border:0;padding:10px 17px;border-radius:5px;cursor:pointer;font:inherit;font-size:14px}footer{font-size:13px;padding:28px 0;color:var(--muted)}.progress{position:fixed;top:0;left:260px;height:4px;background:#159c89;width:0;z-index:2}
@media(max-width:1000px){aside{position:relative;width:auto;padding:22px}aside .brand{margin:0 0 12px}nav{display:flex;flex-wrap:wrap;gap:5px 18px}nav a{padding:5px;font-size:12px}main{margin-left:0;padding:22px}h1{font-size:38px}.cards{grid-template-columns:repeat(2,1fr)}.progress{left:0}aside small{display:none}}
@media(max-width:550px){body{font-size:16px}figure{padding:12px}h2{font-size:27px}.lead{font-size:18px}.cards b{font-size:28px}main{padding:16px}}
@media print{body{background:white;font-size:10.5pt;line-height:1.55}aside,.progress,button{display:none}main{margin:0;padding:0;max-width:none}header{padding:12px 0}h1{font-size:34pt}h2{font-size:22pt}h3{font-size:15pt;break-after:avoid}section{padding:20px 0}figure{max-width:100%;padding:12px}figure img{max-height:145mm}figcaption{font-size:9pt}table{font-size:8.5pt}.table-wrap{overflow:visible}thead{display:table-header-group}tr{break-inside:avoid}.cards{grid-template-columns:repeat(4,1fr)}.cards b{font-size:23pt}details{break-inside:auto}.lead{font-size:13pt}a{color:inherit}@page{size:A4;margin:16mm}}
'''
    document = ('<!doctype html><html lang="vi"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width, initial-scale=1">'
                '<meta name="description" content="Báo cáo Survey và EDA AIT-LDS v2.1: insight, feature và mức phù hợp HKDN.">'
                '<title>AIT-LDS v2.1 — Survey & EDA cho HKDN</title><style>' + css + '</style></head><body>'
                '<div class="progress" aria-hidden="true"></div><aside><div class="brand">AIT-LDS<br>Survey & EDA</div>'
                '<small>HỒ SƠ TRÌNH BÀY · 02/12/2026</small><nav aria-label="Mục lục">' + nav + '</nav></aside><main>'
                '<header><div class="eyebrow">PRACTICE PROJECT / ĐÓNG GÓP TEAM 2</div><h1>AIT-LDS v2.1<br>Dữ liệu nói gì cho HKDN?</h1>'
                '<p class="subtitle">Từ Survey đến hành vi và feature: phạm vi quan sát, kết quả thực đo và giới hạn sử dụng.</p>'
                '<span class="tag">Kết luận: phù hợp có điều kiện</span> <button onclick="window.print()">In / Lưu PDF</button></header>'
                + ''.join(sections) + f'<footer>Báo cáo cá nhân của Linh · {figure_count} biểu đồ từ kết quả A/B/C đã có · '
                'HTML hoạt động offline, không cần cài môi trường Python để xem.</footer></main>'
                '<script>const ds=[...document.querySelectorAll("details")];let opened=[];'
                'addEventListener("beforeprint",()=>{opened=ds.map(d=>d.open);ds.forEach(d=>d.open=true)});'
                'addEventListener("afterprint",()=>ds.forEach((d,i)=>d.open=opened[i]));'
                'const sections=[...document.querySelectorAll("section")];'
                'addEventListener("scroll",()=>{const h=document.documentElement;'
                'document.querySelector(".progress").style.width=(100*h.scrollTop/(h.scrollHeight-h.clientHeight))+"%";'
                'let active=sections[0];sections.forEach(s=>{if(s.getBoundingClientRect().top<160)active=s});'
                'document.querySelectorAll("nav a").forEach(a=>a.classList.toggle("active",a.hash==="#"+active.id))},{passive:true});'
                '</script></body></html>')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(document, encoding='utf-8')
    print(f'Created {args.output} ({args.output.stat().st_size:,} bytes, {figure_count} figures, 8 sections)')


if __name__ == '__main__':
    main()
