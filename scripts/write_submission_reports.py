"""Derive readable progress and submission inventory from the saved A/B/C runs.

Run after run_submission.py; no result JSON is edited by this reporting utility.
"""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'reports/eda/ait_lds'


def write(name, content):
    (REPORT / name).write_text(content.strip()+'\n',encoding='utf-8')


def table(headers, rows):
    def clean(value):
        return str(value).replace('|','/').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(headers)+' |', '| '+' | '.join('---' for _ in headers)+' |',
                      *['| '+' | '.join(clean(v) for v in row)+' |' for row in rows]])


def main():
    results = {s:json.loads((REPORT/f'results_{s.lower()}.json').read_text(encoding='utf-8')) for s in 'ABC'}
    evidence = json.loads((REPORT/'intake_quality.json').read_text(encoding='utf-8'))
    counts = {k:sum(r[k] for r in evidence['files']) for k in ['lines','utf8_errors','duplicate_lines','timestamp_ok','timestamp_unknown','decreasing_pairs','adjacent_pairs','tied_timestamp_records','ip_evaluated','ip_invalid']}
    progress = []
    for stage,result in results.items():
        status = Counter(item['status'] for item in result['items'].values())
        pngs = [a['path'] for a in result['artifacts'] if a['kind']=='figure']
        progress.append([stage,result['run']['run_id'],len(result['items']),dict(status),len(pngs)])
        rows = [[key,item['title'],item['status'],len(item['tables']),item['reason'] or 'Xem population và bảng trong notebook'] for key,item in result['items'].items()]
        purpose = {
            'A':'Kiểm chất lượng input và khả năng quan sát trường theo loại log. Đã đo thêm toàn bộ audit/auth; các family khác còn thiếu parser/schema. Số not_measured không giảm vì không nâng kết quả tập con thành kết quả toàn nguồn.',
            'B':'Đánh giá đủ 23 mục và giải thích khả năng ứng dụng theo AIT. Chưa thực hiện phép đo hành vi trên development: thiếu mapping, holdout, snapshot publish và preregistration. File chạy hoàn tất là hồ sơ đánh giá cổng; phần thực nghiệm B chưa hoàn thành.',
            'C':'Đánh giá đủ 7 mục và từng feature ứng viên. Có feature spec prototype và code point-in-time được kiểm fixture; chưa có feature profiling/C5 trên snapshot thật. Phần thực nghiệm C chưa hoàn thành.',
        }[stage]
        body = f'# Tiến độ EDA {stage}\n\n{purpose}\n\nRun: `{result["run"]["run_id"]}`. Schema: `{result["schema_version"]}`.\n\n'+table(['Mục','Câu hỏi','Trạng thái','Số bảng','Lý do / bằng chứng'],rows)
        if stage=='A':
            body += '\n\n## Số đo mới và cách hiểu\n\n'+table(['Đại lượng','Kết quả'],[['File audit/auth',len(evidence['files'])],*[[k,v] for k,v in counts.items()]])
            body += '\n\nToàn bộ file audit/auth của tám scenario đã được đọc; không lấy first-N sample. 0 lỗi UTF-8 và 0 cặp timestamp giảm chỉ áp dụng cho tập con này. Timestamp tie có thể do nhiều record của cùng một thao tác; không là bằng chứng của nhiều login độc lập. Dòng trùng được giữ để phân tích nguyên nhân, không tự xóa.\n\n'
            body += '\n\n'.join(f'![Hình EDA A]({p.removeprefix("reports/eda/ait_lds/")})' for p in pngs)
        else:
            body += '\n\n## Điều kiện mở phần thực nghiệm\n\nXem [protocol](../../../research/protocols/ait_lds.md). Phải chọn resource/identity có bằng chứng, đăng ký split, mapping và publish snapshot qua pipeline Team 2, cố định preregistration. C cần thêm B hợp lệ và spec đã chốt; prototype hiện chưa tích hợp mã chấm điểm của Team 2.\n'
        write(f'{stage}_PROGRESS.md',body)

    quality_rows = []
    for stage,result in results.items():
        for flag in result['flags']:
            quality_rows.append([flag['flag_id'],flag['item_id'],flag['problem'],flag['count'],flag['denominator'],'giu_nguyen' if 'ties' in flag['flag_id'] or 'duplicate' in flag['flag_id'] else 'danh_dau',flag['reason']])
    write('QUALITY_LOG.md','# Data Quality Log\n\nMỗi flag trong JSON có một dòng. `danh_dau` không xóa input; loại khỏi baseline chỉ thực hiện theo protocol ở pipeline sau này.\n\n'+table(['id','Mục','Vấn đề','Số lượng','Mẫu số','Quyết định','Lý do'],quality_rows))

    auth_tokens = Counter()
    for row in evidence['categories']:
        if row['family']=='auth':
            auth_tokens[row['token']] += row['count']
    feature_rows = [
        ['Tần suất xác thực','Có auth, nhưng Accepted/failure chỉ là các lớp dòng được nhận dạng','Cần login-attempt grain, account namespace và success/failure mapping; không dùng số dòng PAM/session làm số login','Conditional'],
        ['Thao tác su/sudo và audit','Có loại USER_AUTH/USER_CMD, credential và lifecycle','acct có thể chỉ subject/target; cần rule actor theo loại record. Quản trị hợp lệ cũng sinh tín hiệu này','Conditional'],
        ['Action mới trong lịch sử','Có nhiều loại audit record','Cần B hợp lệ, cutoff, warm-up; record hiếm không chứng minh hoạt động độc hại','Conditional'],
        ['Session','Có trường ses ở một phần audit','Chưa kiểm biên session và tái sử dụng. Timestamp tie không tự tạo thứ tự event','Chưa đủ bằng chứng'],
        ['DNS/HTTP volume theo account','Có nguồn DNS/HTTP theo Survey và inventory','Chưa có khóa nối account đã kiểm; có thể dùng context host khi phạm vi phù hợp','Host-only candidate'],
        ['GeoIP/ASN/impossible travel','Survey mô tả testbed nội bộ, không cung cấp nguồn địa lý thật','Không đủ dữ liệu cho đánh giá di chuyển/ASN người dùng thực','Not Evaluable cho câu hỏi này'],
        ['MFA/OTP','Không có resource MFA trong phạm vi Survey/manifest','Không thể suy thất bại MFA từ thất bại PAM/SSH','Not Evaluable cho câu hỏi này'],
        ['Annotation/lịch tấn công','Có dữ liệu hồi cứu làm đối chiếu','Không được dùng predictor vì làm lộ thông tin mục tiêu','Loại khỏi feature'],
    ]
    write('report.md',f'''---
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

{table(['Phần','Run','Số mục','Trạng thái','Số hình'],progress)}

`completed` xác nhận đã xử lý các mục; không chứng nhận mọi phép đo đã thực hiện. Xem [A_PROGRESS](A_PROGRESS.md), [B_PROGRESS](B_PROGRESS.md), [C_PROGRESS](C_PROGRESS.md).

## A. Bằng chứng và quyết định

Inventory toàn nguồn của intake có 5.483 file log: 3.860 text và 1.623 binary, 261.402.985 dòng text. Annotation join: 2.096.892 tham chiếu file/dòng hợp lệ và 6.284.252 lượt gán nhãn. Số này không phải số login hoặc ca ATO độc lập. Năm family được parser thời gian lab xét có 225.191.589 dòng; phần còn lại không được đưa vào timeline như đã parse đủ.

Phép đo mới đọc toàn bộ {len(evidence['files'])} file audit/auth của tám scenario, {counts['lines']:,} dòng; không lấy mẫu và không đọc annotation/lịch tấn công. Đã giải mã UTF-8 nghiêm ngặt, kiểm type/token và độ phủ trường, tách vắng theo cấu trúc khỏi token rỗng, kiểm IP, dòng trùng và thời gian.

{table(['Phép kiểm','Số lượng','Mẫu số / phạm vi','Ý nghĩa'],[
 ['Lỗi UTF-8',counts['utf8_errors'],counts['lines'],'Đầu đọc text đạt trên audit/auth; chưa chứng minh mọi family'],
 ['Dòng trùng nội dung trong file',counts['duplicate_lines'],counts['lines'],'Giữ nguyên; cần phân biệt record lặp với business event trùng'],
 ['Timestamp đọc được',counts['timestamp_ok'],counts['lines'],'Audit epoch; auth cần year và timezone config host'],
 ['Timestamp giảm ở cặp liền kề',counts['decreasing_pairs'],counts['adjacent_pairs'],'Không thấy giảm trong từng file audit/auth; không suy thứ tự liên file'],
 ['Dòng có timestamp trùng dòng khác trong cùng file',counts['tied_timestamp_records'],counts['timestamp_ok'],'Tie có thể là nhiều record của cùng thao tác; không tự xếp chuỗi nhân quả'],
 ['addr không hợp lệ sau loại token thiếu',counts['ip_invalid'],counts['ip_evaluated'],'Không xuất IP; IP đúng cú pháp không chứng minh địa lý hoặc identity'],
 ])}

Phân lớp auth bằng token văn bản quan sát được:

{table(['Lớp dòng','Số dòng'],sorted(auth_tokens.items()))}

`accepted_token`/`failure_token` chỉ là lớp dòng theo parser, chưa phải bộ login attempt chuẩn hóa và khử trùng. Lượng dòng session lớn hơn nhiều cho thấy không thể lấy mọi dòng auth làm mẫu số login. Audit record types và res phụ thuộc loại record: thiếu acct ở SERVICE_START không tự là lỗi account bị mất. Phần A4 còn có bảng độ phủ theo record type để kiểm giả thuyết này, chưa suy nguyên nhân hành vi từ missingness gộp.

### Giới hạn của kết quả A

31 mục vẫn `not_measured` ở mức toàn corpus; nhiều mục nay có bảng đo audit/auth. Không nâng kết quả tập con thành pass toàn nguồn. A1.5 cache, schema/parser các family còn lại, A3.6 holdout và một số phép đo theo file/tháng còn mở. A6.8 cho thấy chưa có bằng chứng độc lập về `available_at`; timestamp parse thành công không đủ chứng nhận feature online.

## B. Hành vi và mức phù hợp feature

Notebook 02 xử lý đủ 23 mục bằng đánh giá đầu vào và nguyên nhân chưa thực hiện. **Chưa có phép đo hành vi trên development** vì chưa có mapping AIT, holdout rule, publish snapshot, audit và preregistration hợp lệ. Không đọc raw để thay thế cổng này.

{table(['Ứng viên/câu hỏi','Bằng chứng','Vì sao chưa phù hợp / điều kiện dùng','Quyết định'],feature_rows)}

Không kết luận toàn dataset không phù hợp chỉ vì một ứng viên bị loại. AIT có giá trị bổ trợ cho audit/auth Linux và kiểm chất lượng log đa nguồn; chưa có cơ sở đánh giá ATO/false-positive thực tế hoặc feature account online. Dòng không nhãn giữ `unannotated`, không mặc định benign.

## C. Khả năng tính feature và point-in-time

Notebook 03 xử lý đủ C1–C7; chưa đo phân phối, coverage, tương quan, PSI hoặc C5 trên snapshot thật. [Feature spec](../../../research/feature_specs/ait_lds.yaml) là prototype hai ứng viên: prior_event_count_1h và action_unseen_before. Mỗi ứng viên có grain, input, window, warm-up và xử lý thiếu; chưa được chọn từ EDA B thật.

[Mã prototype](../../../src/ait_eda/features.py) yêu cầu namespace và available_at, chỉ dùng event_time và available_at nhỏ hơn cutoff; loại mọi tie tại cutoff. Test synthetic kiểm future, late arrival, namespace và replay 1.099 cutoff. Đây là test hợp đồng code, không thay C5 trên ít nhất 1.000 đơn vị thật và không chứng nhận tích hợp pipeline.

## Đối chiếu Survey và quyết định downstream

Archive/checksum và label reference có bằng chứng intake. Actor/target của acct, khóa nối đa nguồn, ranh giới session và thời gian khả dụng chưa được xác minh. Claim toàn bộ timestamp UTC vẫn cần bằng chứng theo resource, không lấy cấu hình audit/auth đại diện tất cả log. Lab cũ đã xem toàn corpus; phải ghi exposure trong protocol trước khi thiết kế đánh giá, không tuyên bố holdout chưa từng xem.

{table(['Bước nhận','Quyết định','Điều kiện'],[
 ['Contract/mapping','conditional-go','Chọn record/resource có account semantics kiểm được, cache và fixture expected output'],
 ['Holdout','no-go hiện tại','Đăng ký đơn vị và rule theo câu hỏi; không suy ca ATO/tập âm từ annotation dòng'],
 ['EDA B thực nghiệm','no-go hiện tại','Publish và audit snapshot development, cố định protocol/preregistration'],
 ['Feature/signal/model','no-go hiện tại','B hợp lệ, spec/code tích hợp, C1–C5 trên snapshot thật'],
 ])}

## Phát hiện và Data Quality Log

Mỗi flag từ JSON có đúng một dòng trong [QUALITY_LOG.md](QUALITY_LOG.md), gồm count/denominator và quyết định giữ/đánh dấu. Các issue mới về dòng trùng và timestamp tie không tự là lỗi của dữ liệu; giữ nguyên và giới hạn cách suy luận sequence.

## Tái lập và bộ hồ sơ

Xem [READINESS.md](READINESS.md) để chạy từ kernel mới. [SUBMISSION_FILES.md](SUBMISSION_FILES.md) phân biệt file cần nộp, artifact local và file pipeline chưa có. [WORK_SUMMARY.md](WORK_SUMMARY.md) ghi công việc hoàn thành, checklist liên quan và việc còn mở. Bộ hồ sơ hiện review được; B/C thực nghiệm chưa đạt điều kiện hoàn thành để nộp như kết quả đo.
''')

    write('WORK_SUMMARY.md',f'''# Tổng công việc hoàn thành và phần còn mở

## Mục tiêu sau yêu cầu

Hoàn thiện EDA theo ngữ nghĩa AIT, giải thích khả năng dùng từng nhóm feature cho HKDN, chuẩn bị các file cần nộp và công bố tiến độ riêng A/B/C. Bảng dưới lấy trực tiếp từ JSON, không tính tỷ lệ hoàn thành dựa trên số cell.

{table(['Phần','Run','Số mục','Trạng thái','Số hình'],progress)}

## Công việc đã hoàn thành

- Thay notebook 01 hai cell bằng notebook từng mục A1.1–A9. Phép đo ghi bảng/hình/JSON ngay tại ô đo và kết thúc bằng Run.finish() thật.
- Đo mới {len(evidence['files'])} file, {counts['lines']:,} dòng audit/auth trên tám scenario: UTF-8, trường, thiếu và vắng theo cấu trúc, dạng record, định danh tổng hợp, IP, dòng trùng, timestamp, tie, thứ tự và daily coverage. Không đọc nhãn để profiling.
- Tạo bốn PNG chất lượng A và nhúng vào notebook. Bảng hình dùng chung số tổng hợp đã lưu.
- Notebook 02 xử lý đủ 23 mục B, giải thích vì sao chưa đo và dữ liệu cần bổ sung; B8 có ma trận ứng viên và giải thích thay thế vô hại.
- Notebook 03 xử lý đủ 7 mục C, đánh giá lý do giữ/chặn/loại ứng viên. Thêm spec prototype, code history với cutoff/available_at nghiêm ngặt và test synthetic cho future/tie/late arrival/namespace.
- Thêm protocol, hướng dẫn chạy ba notebook, progress riêng, inventory bộ nộp, Data Quality Log và báo cáo tổng này.
- CLI build_results_a giờ thực thi notebook gốc, không tạo riêng một JSON ngoài notebook.

## Giới hạn thực chất

**Chưa hoàn thành EDA B/C thực nghiệm theo Team 2.** Cả 23 mục B và 7 mục C chưa có population development đủ điều kiện. Việc có notebook và JSON hợp schema không chứng nhận B/C đã đo. Mapping, holdout, publish snapshot, audit và preregistration AIT còn thiếu. Test feature chỉ là fixture, không là C5 trên dữ liệu thật. Không có model metric.

**EDA A còn 31 mục not_measured ở mức toàn nguồn.** Một số mục này nay có bằng chứng tập con audit/auth. Cần parser theo các resource còn lại; không dùng số tổng hợp audit để thay các loại log khác.

## Công việc tiếp theo theo phụ thuộc

1. Chọn một resource xác thực có thể mapping đúng ngữ nghĩa; audit cần rule actor/target theo record type. Kết quả sơ bộ auth chỉ có ít dòng chứa token Accepted/Failed; không coi toàn bộ session/PAM là login attempt.
2. Hoàn thiện cache và schema của resource được chọn; ghi exposure từ lab cũ đã xem toàn corpus trong thiết kế đánh giá.
3. Đăng ký holdout/protocol phù hợp câu hỏi, kiểm A3.6; không tự tạo tập âm tính/ca ATO từ dòng không nhãn.
4. Viết mapping, fixture expected output, privacy và ingest/split/publish/audit theo Team 2.
5. Đo B từ snapshot development, chốt feature spec từ phát hiện B; tích hợp code feature vào pipeline rồi đo C và replay C5 trên đơn vị thật.

## Checklist liên quan

Đã bổ sung bằng chứng cho F4–F9, A5/A7/A8, D1–D7, T1–T4 và R2–R3 trong phạm vi nêu trên. G2/P1–P6/B1/C1–C3 chưa đạt. F10/R4 mới có draft để reviewer đọc; chưa mở PR.

Đọc [A_PROGRESS.md](A_PROGRESS.md), [B_PROGRESS.md](B_PROGRESS.md), [C_PROGRESS.md](C_PROGRESS.md), [SUBMISSION_FILES.md](SUBMISSION_FILES.md) và [QUALITY_LOG.md](QUALITY_LOG.md).
''')
    files = [
      ['data/sources/ait_lds.yaml','Khai báo release, tám ZIP, checksum và assessment','Nguồn công bố + fingerprint','Có; cần kiểm schema trong nhánh Team 2'],
      ['research/datasets/datasheets/ait_lds.md','Survey ngữ nghĩa, nhãn, giới hạn, mức phù hợp','Nguồn tham khảo + đối chiếu A','Có; giữ claim/source tách số đo'],
      ['notebooks/eda/ait_lds/01_structure_quality.ipynb','EDA A từng mục, bảng/hình/diễn giải','ZIP + full intake local','Đã chạy; còn 31 mục chưa đo toàn nguồn'],
      ['notebooks/eda/ait_lds/02_behavior.ipynb','Đánh giá từng trục hành vi và lý do chặn','A + Survey + protocol draft','Đã chạy đánh giá cổng; B thực nghiệm chưa đạt'],
      ['notebooks/eda/ait_lds/03_features.ipynb','Đánh giá khả năng tạo/chuyển feature','A + Survey + spec prototype','Đã chạy đánh giá cổng; C thực nghiệm chưa đạt'],
      ['reports/eda/ait_lds/results_a.json, results_b.json, results_c.json','Kết quả schema Team 2','Notebook cùng run','Commit aggregate; không gọi B/C là measured'],
      ['reports/eda/ait_lds/intake_quality.json','Bằng chứng audit/auth chi tiết và an toàn','Toàn bộ file audit/auth','Commit aggregate; không có account/IP/raw line'],
      ['reports/eda/ait_lds/figures/<A_run>/*.png','Hình từ các bảng A','Kết quả đo trong notebook','Commit bốn PNG; không có biểu đồ B/C giả'],
      ['reports/eda/ait_lds/report.md, QUALITY_LOG.md','Kết luận khoa học và quyết định xử lý','JSON A/B/C','Đã cập nhật cùng run'],
      ['reports/eda/ait_lds/A_PROGRESS.md, B_PROGRESS.md, C_PROGRESS.md','Tiến độ riêng từng phần','JSON A/B/C','Tài liệu hỗ trợ reviewer'],
      ['reports/eda/ait_lds/WORK_SUMMARY.md, SUBMISSION_FILES.md','Tổng hành động và inventory mục tiêu/input/output','Checklist + trạng thái thật','Có'],
      ['research/protocols/ait_lds.md','Câu hỏi, cổng, exposure, giới hạn','Survey + workflow','Draft chưa có split/snapshot để thực nghiệm'],
      ['research/feature_specs/ait_lds.yaml','Công thức, grain, cutoff, missing và ứng viên bị loại','Giả thuyết từ A; chưa có B thật','Prototype; không phải spec model cuối'],
      ['src/ait_eda/intake.py, features.py','Reader tổng hợp và prototype feature','ZIP / mapped fixture','Code cần đi cùng notebook'],
      ['scripts/run_submission.py, build_results_a.py','Chạy sạch và validate','Checkout Team 2 + data local','Hướng dẫn tại READINESS.md'],
      ['tests/test_ait_analysis.py, test_results_a.py, test_submission_artifacts.py','Parser/time/feature contract và lineage/artifact','Fixture tổng hợp + aggregate đã lưu','Chạy unittest; không thay test integration Team 2'],
      ['mappings/ait_lds/*, snapshot, preregistration','Đầu vào thực nghiệm B/C','Cần resource/semantics/split được kiểm','Chưa có; không nộp placeholder mapping'],
    ]
    write('SUBMISSION_FILES.md','# Danh mục bộ file chuẩn bị nộp\n\nBộ hồ sơ hiện review được; chưa đủ điều kiện tuyên bố B/C hoàn tất. Chỉ chuyển các file AIT cần thiết sang nhánh từ dev khi được nộp, không merge toàn lab.\n\n'+table(['File/nhóm file','Mục tiêu','Đầu vào','Trạng thái / đầu ra'],files)+'\n\nKhông nộp ZIP, raw log, cache, HMAC key, outputs/runs local hoặc reference lab khác. Báo cáo DOCX và notebook toan cũ là tài liệu tham khảo, không thay notebook canonical mới.\n')


if __name__=='__main__':
    main()
