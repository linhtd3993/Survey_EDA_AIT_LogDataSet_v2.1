"""One-time authoring utility. Generated notebooks contain the measurement cells.

Execution never depends on this utility. Keep it for provenance of the migration.
"""
from __future__ import annotations

import ast
from pathlib import Path
import textwrap

import nbformat as nb

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "notebooks/eda/ait_lds"


def code(source):
    return nb.v4.new_code_cell(textwrap.dedent(source).strip())


def markdown(source):
    return nb.v4.new_markdown_cell(textwrap.dedent(source).strip())


def save(name, cells):
    notebook = nb.v4.new_notebook(cells=cells)
    notebook.metadata.kernelspec = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.write(notebook, DEST / name)


COMMON = '''
import os, sys, json, hashlib
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import yaml
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'data/sources/ait_lds.yaml').is_file())
team2_env = os.environ.get('ABSG_TEAM2_ROOT')
TEAM2 = Path(team2_env).resolve() if team2_env else ROOT
if not (TEAM2 / 'src/absg_data/eda/results.py').is_file():
    raise FileNotFoundError('Set ABSG_TEAM2_ROOT to the Team 2 checkout, or run inside the Team 2 project')
sys.path.insert(0, str(TEAM2 / 'src'))
sys.path.insert(0, str(ROOT / 'src'))
from absg_data.eda import results as eda
eda.apply_theme()
REPORT = ROOT / 'reports/eda/ait_lds'
'''

HELPERS = '''
def aggregate(table_id, title, rows, numeric=(), population=None, partial=True):
    if not rows:
        raise ValueError('No evidence rows: do not emit a false pass')
    keys = list(rows[0])
    normalized = [{k: str(v) if isinstance(v, bool) else v for k,v in row.items()} for row in rows]
    columns = [eda.column(k,k,kind='number' if any(isinstance(r[k],float) for r in normalized) else 'integer',unit='count') if k in numeric else eda.text(k,k) for k in keys]
    records = [eda.row(**r) for r in normalized]
    if partial:
        scope_row = {k: 0 if k in numeric else 'outside_inspected_audit_auth_scope' for k in keys}
        records.append(eda.row('not_measured', 'Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.', **scope_row))
    run.emit(table_id,title,columns,records,population=population or evidence['scope'])

def chart(table_id, data, x, y, title, role):
    fig, ax = plt.subplots(figsize=(10,4))
    ax.barh([str(r[x]) for r in data], [r[y] for r in data])
    ax.set_xlabel(y + ' (aggregate count)')
    ax.set_title(title)
    fig.tight_layout()
    run.figure('profile',fig,evidence['scope'],role=role,table_ids=[table_id])
'''


OVERRIDES = {
"A1.3": '''
with run.measure('A1.3'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','lines','utf8_errors']} for r in evidence['files']]
    aggregate('reader_quality','UTF-8 strict decoding over all audit/auth files',rows,['file_index','lines','utf8_errors'])
''',
"A2.1": '''
with run.measure('A2.1'):
    fields = sorted({r['field'] for r in evidence['fields']})
    aggregate('observed_fields','Audit field presence; no fabricated rectangular schema',
              [{'field':f,'source':'audit key=value payload','meaning':'subject/identifier semantics require per-record-type mapping'} for f in fields])
''',
"A2.2": '''
with run.measure('A2.2'):
    aggregate('field_representation','Identifiers preserve source tokens rather than numeric account identities',
              [{'field':f,'representation':'source string token','role':'identifier candidate, not verified actor'} for f in ['acct','auid','uid','ses','addr']])
''',
"A2.3": '''
with run.measure('A2.3'):
    # Categories only: no account/IP values are displayed.
    rows = pd.DataFrame(evidence['categories']).groupby(['family','field','token'],as_index=False)['count'].sum().to_dict('records')
    aggregate('category_tokens','Record types and lexical auth classes',rows,['count'])
    groups = list(pd.DataFrame(rows).groupby(['family','field']))
    fig, axes = plt.subplots(1,len(groups),figsize=(17,9),squeeze=False)
    for ax,((family,field),section) in zip(axes.flat,groups):
        section = section.sort_values('count')
        ax.barh(section['token'],section['count'],color=[eda.MISSING_COLOR if t=='absent' else eda.PALETTE[0] for t in section['token']])
        ax.set_title(family+'.'+field+(' (coarse buckets)' if field=='res' else ''))
        ax.set_xlabel('physical line count')
        ax.locator_params(axis='x',nbins=4)
    fig.suptitle('Audit lifecycle records differ from auth accepted/failure line classes')
    fig.tight_layout()
    run.figure('profile',fig,evidence['scope']+'; each field has its own denominator; res other pools non-whitelisted tokens',role='categorical_frequency',table_ids=['category_tokens'])
''',
"A2.4": '''
with run.measure('A2.4'):
    aggregate('identifier_profiles','Distinct raw tokens within scenario; not distinct people',evidence['identifier_profiles'],['distinct_values','min_length','max_length','observed'])
''',
"A2.5": '''
with run.measure('A2.5'):
    aggregate('missing_tokens','Observed empty tokens; absent_field is structural absence, not a literal source token',evidence['empty_tokens'],['count'])
''',
"A4.1": '''
with run.measure('A4.1'):
    rows = pd.DataFrame(evidence['fields']).groupby(['dataset','field'],as_index=False)[['present','missing','absent_count','empty_token_count','denominator']].sum().to_dict('records')
    aggregate('missing_by_field','Structural absence separated from empty tokens in audit',rows,['present','missing','absent_count','empty_token_count','denominator'])
    aggregate('missing_by_record_type','Field coverage conditioned on audit type; no false schema-error conclusion',evidence['record_type_fields'],['present','denominator'])
    grouped = pd.DataFrame(rows).groupby('field')[['missing','denominator']].sum()
    plotted = [{'field':f,'missing_fraction':float(r['missing']/r['denominator'])} for f,r in grouped.iterrows() if r['missing']]
    chart('missing_by_field',plotted,'field','missing_fraction','Audit record families do not share all fields','missingness')
''',
"A4.2": '''
with run.measure('A4.2'):
    rows = pd.DataFrame(evidence['missing_patterns']).groupby('missing_fields',as_index=False)['count'].sum().to_dict('records')
    aggregate('missing_field_count_distribution','Absent/empty fields among six inspected audit fields',rows,['missing_fields','count'])
    chart('missing_field_count_distribution',rows,'missing_fields','count','Co-missingness must be interpreted by audit record type','missing_patterns')
    top = sorted(evidence['missing_patterns'],key=lambda r:r['count'],reverse=True)[:5]
    aggregate('top_missing_patterns','Five largest scenario-specific missing patterns',top,['missing_fields','count'])
''',
"A5.2": '''
with run.measure('A5.2'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','ip_evaluated','ip_invalid']} for r in evidence['files'] if r['family']=='audit']
    aggregate('ip_format_check','Audit addr validity excluding declared missing tokens',rows,['file_index','ip_evaluated','ip_invalid'])
''',
"A5.4": '''
with run.measure('A5.4'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','lines','duplicate_lines']} for r in evidence['files']]
    aggregate('physical_duplicates','SHA-256 equality of physical line content excluding CR/LF within each file',rows,['file_index','lines','duplicate_lines'])
    run.flag('audit_auth_duplicate_lines','Repeated physical line content within audit/auth files',sum(r['duplicate_lines'] for r in rows),sum(r['lines'] for r in rows),'physical_line',['physical_duplicates'],'Keep as observed; a repeated log line is not proof of a duplicate business event.')
''',
"A6.3": '''
with run.measure('A6.3'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','timezone_config_utc','timestamp_ok','timestamp_unknown']} for r in evidence['files']]
    aggregate('timezone_evidence','Audit epoch; auth timezone comes from host config, not its text',rows,['file_index','timestamp_ok','timestamp_unknown'])
''',
"A6.4": '''
with run.measure('A6.4'):
    aggregate('time_precision','Observed fractional versus whole-second timestamps; finer precision still needs testing',evidence['precision'],['count'])
''',
"A6.6": '''
with run.measure('A6.6'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','adjacent_pairs','decreasing_pairs']} for r in evidence['files']]
    aggregate('time_order','Adjacent physical records with valid timestamp in the same file',rows,['file_index','adjacent_pairs','decreasing_pairs'])
''',
"A6.7": '''
with run.measure('A6.7'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','timestamp_ok','tied_timestamp_records']} for r in evidence['files']]
    aggregate('timestamp_ties_by_file','Records sharing timestamp within a file; not a substitute for registered holdout unit',rows,['file_index','timestamp_ok','tied_timestamp_records'])
    run.flag('audit_auth_timestamp_ties','Audit/auth records with non-unique timestamp within a file',sum(r['tied_timestamp_records'] for r in rows),sum(r['timestamp_ok'] for r in rows),'physical_line',['timestamp_ties_by_file'],'Keep; multiple records may describe one operation. Do not infer fine-grained causal order.')
''',
"A6.8": '''
with run.measure('A6.8'):
    run.emit('time_milestones','Availability limits',
             [eda.text('milestone','Milestone'),eda.text('evidence','Evidence')],
             [eda.row(milestone='event_time',evidence='audit epoch; auth date/year and host configuration'),
              eda.row('not_measured','No independently verified collection/availability timestamp.',milestone='observed_at / available_at / label_available_at',evidence='Cannot certify online feature availability from event_time alone')])
''',
"A7.1": '''
with run.measure('A7.1'):
    rows = evidence['daily']
    aggregate('daily_volume','Daily physical lines for audit/auth; includes setup and out-of-simulation logs',rows,['count'])
    fig, axes = plt.subplots(2,4,figsize=(16,7))
    frame = pd.DataFrame(rows)
    for ax,(dataset,part) in zip(axes.flat,frame.groupby('dataset')):
        for family,section in part.groupby('family'):
            ax.plot(pd.to_datetime(section['day']),section['count'],label=family)
        ax.set_title(dataset); ax.set_ylabel('physical lines'); ax.tick_params(axis='x',rotation=45); ax.legend()
    fig.tight_layout()
    run.figure('daily',fig,evidence['scope']+'; no per-account behavior analysis',role='daily_volume',table_ids=['daily_volume'])
''',
"A7.2": '''
with run.measure('A7.2'):
    rows = [{'dataset':r['dataset'],'family':r['family'],'file_index':r['file_index'],
             'first_epoch':str(r['first_epoch']),'last_epoch':str(r['last_epoch'])} for r in evidence['files']]
    aggregate('file_time_ranges','Time range per audit/auth file; no timestamp invented for unknown lines',rows,['file_index'])
''',
}

INTERPRET = {
 'A1':'Xác nhận đúng đầu vào và kết quả đọc; file nhị phân không có mẫu số dòng văn bản.',
 'A2':'Kiểm trường theo loại log. acct/uid/auid/ses là định danh ứng viên; không suy actor hoặc phiên từ tên trường.',
 'A3':'Khóa file–dòng phục vụ truy vết; annotation không đồng nghĩa ca ATO độc lập.',
 'A4':'Thiếu có thể do record type không có trường đó. Cần tách vắng theo cấu trúc khỏi lỗi thu thập.',
 'A5':'Trùng dòng không tự là log lỗi; cần giữ đơn vị và quyết định xử lý riêng.',
 'A6':'Timestamp đọc được chưa chứng minh available_at; tie và lệch thứ tự giới hạn sequence/feature.',
 'A7':'Độ phủ đo chất lượng thu thập, không chứng minh số phiên/tài khoản. Phần chưa có parser giữ trạng thái chưa đo.',
 'A8':'Mỗi claim cần nối lại với nguồn và phép đo. Không nâng giả thuyết thành kết luận phù hợp.',
 'A9':'Chốt đầu vào còn thiếu cho mapping, split và downstream; cổng A không tự tạo snapshot B/C.',
}


def build_a():
    legacy = (ROOT / 'scripts/build_results_a.py').read_text(encoding='utf-8')
    tree = ast.parse(legacy)
    main = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    first = next(i for i,n in enumerate(main.body) if isinstance(n,ast.With))
    setup = '\n'.join(ast.unparse(n) for n in main.body[:first])
    setup = setup.replace('args = arguments()', "args = argparse.Namespace(run_id=os.environ.get('AIT_RUN_ID','ait-v21-hkdn-a-01'),team2_root=TEAM2)")
    setup = setup.replace('eda._display = lambda *args, **kwargs: None','')
    setup = setup.replace('Path(__file__)', "ROOT / 'scripts/prepare_submission_notebooks.py'")
    setup = setup.replace("'notebook': ROOT / 'notebooks/eda/ait_lds/01_structure_quality.ipynb'", "'notebook': Path(os.environ.get('AIT_NOTEBOOK_INPUT',str(ROOT / 'notebooks/eda/ait_lds/01_structure_quality.ipynb')))")
    setup = setup.replace("'generator': ROOT / 'scripts/prepare_submission_notebooks.py'", "'generator': ROOT / 'scripts/prepare_submission_notebooks.py', 'intake_code': ROOT / 'src/ait_eda/intake.py'")
    imports = '\n'.join(ast.unparse(n) for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom)) and not (isinstance(n,ast.ImportFrom) and n.module=='__future__'))
    helpers = '\n'.join(ast.unparse(n) for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('sha256','read_csv','integer'))
    item_ids = next(ast.unparse(n) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='ITEM_IDS')
    cells = [markdown('''# AIT-LDS — EDA A: cấu trúc, chất lượng và khả năng dùng cho HKDN

    Phạm vi: inventory tám ZIP; phép đo mới đọc **toàn bộ audit/auth của tám scenario**. Các family khác có mức kiểm chứng riêng. `not_measured` toàn nguồn vẫn có thể chứa bảng đo hợp lệ cho tập con: đọc population trước khi diễn giải.

    Mỗi mục có câu hỏi, phép đo/bằng chứng và giới hạn. Mọi bảng và PNG được writer Team 2 ghi ngay tại ô đo; `RUN.finish()` thực sự kết thúc run, không tạo completion marker thủ công.
    ''')]
    cells += [code(COMMON),code(imports+'\n'+helpers+'\n'+item_ids+'\n'+setup), markdown('''## Đọc nguồn audit/auth để kiểm ngữ nghĩa trường

    Quét toàn bộ file đúng pattern, UTF-8 nghiêm ngặt; không đọc annotation/lịch tấn công. Chỉ xuất aggregate an toàn. `res` là token của record; `acct` có thể là subject/target. Chưa chuẩn hóa thành login/account event.
    '''), code('''
from ait_eda.intake import inspect
evidence = inspect(ROOT,args.run_id)
safe_path = REPORT / 'intake_quality.json'
safe_path.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\\n',encoding='utf-8')
assert len({r['dataset'] for r in evidence['files']}) == 8
assert sum(r['lines'] for r in evidence['files']) == sum(int(r['timed_lines']) for r in totals)
selected_counts = pd.DataFrame(evidence['files']).groupby(['dataset','family'],as_index=False)['lines'].sum()
display(selected_counts)
'''),code(HELPERS)]
    blocks = {}
    for node in main.body[first:]:
        if isinstance(node,ast.With):
            key = node.items[0].context_expr.args[0].value
            blocks[key] = ast.unparse(node)
        elif isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='skip':
            blocks[node.value.args[0].value] = ast.unparse(node)
        elif isinstance(node,ast.For) and isinstance(node.iter,ast.Tuple):
            for entry in node.iter.elts:
                key=entry.value
                blocks[key]=f"skip({key!r},'not_measured','Chưa có field profile đầy đủ cho mọi resource. Audit/auth có bằng chứng tập con ở các mục tương ứng.')"
    for key,body in blocks.items():
        explanation = INTERPRET[key.split('.')[0]]
        cells += [markdown(f'## {key}\n\n{explanation}\n\n**Phạm vi và quyết định:** đọc bảng/flag ngay bên dưới. Khi population chỉ là audit/auth, không diễn giải thành kết quả toàn corpus.'), code(OVERRIDES.get(key,body))]
    cells += [markdown('''## Quyết định cho feature và giai đoạn tiếp theo

    Audit/auth có trường ứng viên cho nhịp xác thực và thao tác đặc quyền, nhưng cần mapping theo record type. DNS/HTTP chưa có khóa account đã kiểm; chỉ dùng như context host. `ses` chưa chứng minh là phiên người dùng. Thiếu `available_at` chặn chứng nhận online. Các giới hạn này phải đi cùng kết quả, kể cả khi có nhiều dòng và checksum đúng.
    '''),code('run.finish()')]
    save('01_structure_quality.ipynb',cells)


FEATURE_MATRIX = [
 ('prior_event_count_1h','auth/audit timestamps + account','A4.1/A6.1/A6.8','Có tín hiệu thời gian; actor và available_at chưa xác minh','not_measured','Cần mapping account, snapshot và kết quả B1; chưa thể dùng độ phủ raw làm C1'),
 ('action_unseen_before','audit record type + account','A2.3/A2.4','Có record type; có thể là vòng đời daemon/credential thông thường','not_measured','Cần lịch sử trước cutoff, warm-up B5.2 và ánh xạ action_type'),
 ('privilege_action_count','auth su/sudo + audit','A2.3','Thao tác đặc quyền có thể là quản trị hợp lệ; acct chưa mặc nhiên là actor','not_measured','Chứng minh actor/target và event grain trước phép đếm'),
 ('session_novelty','audit ses','A2.4/A6.7','Mã audit session có thể thiếu; chưa chứng minh ranh giới/mã tái sử dụng','not_measured','Kiểm mã và mở/đóng session theo từng loại record'),
 ('dns_http_volume_by_account','DNS/HTTP + identity link','A3.4','Volume là tín hiệu host; không có khóa nối account được kiểm','not_measured','Cần khóa nối có provenance; không nối tùy ý bằng IP'),
 ('geoip_asn_travel','public geo/ASN','Survey 4/8.2','Testbed cục bộ không cung cấp địa lý thật đã kiểm','not_applicable','Không đánh giá impossible travel bằng IP nội bộ; cần nguồn địa lý và traffic thật'),
 ('mfa_risk','MFA/OTP','Survey 4','Không có resource MFA trong phạm vi công bố','not_applicable','Cần log MFA từ hệ thống khác'),
 ('attack_label_or_schedule','annotation/control metadata','Survey 9','Thông tin đáp án/điều phối có sẵn hồi cứu','not_applicable','Loại khỏi predictor; chỉ dùng đánh giá theo protocol'),
]


def build_bc(stage):
    path = '02_behavior.ipynb' if stage=='B' else '03_features.ipynb'
    keys = ([f'B1.{i}' for i in range(1,6)]+['B2']+[f'B3.{i}' for i in range(1,5)]+['B4']+[f'B5.{i}' for i in range(1,4)]+[f'B6.{i}' for i in range(1,7)]+['B7','B8','B9']) if stage=='B' else [f'C{i}' for i in range(1,8)]
    cells = [markdown(f'''# AIT-LDS — EDA {stage}: {'hành vi' if stage=='B' else 'khả năng tạo feature'}

    **Kết luận hiện tại: cổng thực nghiệm chưa mở.** File hoàn thành việc đánh giá khả năng thực hiện từng mục theo dữ liệu AIT. Metric thực nghiệm cần development snapshot/protocol như workflow Team 2. Notebook không dùng lại raw/cache để tính thay.

    Bảng ứng viên dưới đây giải thích dữ liệu hỗ trợ điều gì và còn thiếu gì; nguồn bằng chứng là EDA A và Survey. Trạng thái `completed` cuối file chỉ xác nhận đã xử lý mọi mục, không chứng nhận đã đo hành vi/feature.
    '''),code(COMMON)]
    cells.append(code(f'''
from ait_eda.features import compute
parent_a = json.loads((REPORT / 'results_a.json').read_text(encoding='utf-8'))
if parent_a['run']['execution_status'] != 'completed':
    raise ValueError('Parent A execution incomplete')
protocol = ROOT / 'research/protocols/ait_lds.md'
spec = ROOT / 'research/feature_specs/ait_lds.yaml'
feature_spec = yaml.safe_load(spec.read_text(encoding='utf-8'))
blocked = 'Không có mapping AIT đã kiểm, development snapshot đã publish và preregistration hợp lệ; protocol/spec hiện là bản dự thảo.'
references = {{'template':TEAM2/'reports/eda/_template.md','datasheet':ROOT/'research/datasets/datasheets/ait_lds.md',
              'protocol':protocol,'parent_a':REPORT/'results_a.json','feature_spec':spec,
              'feature_code':ROOT/'src/ait_eda/features.py','notebook':Path(os.environ.get('AIT_NOTEBOOK_INPUT',str(ROOT/'notebooks/eda/ait_lds/{path}')))}}
run = eda.Run(root=ROOT,source_id='ait_lds',stage={stage!r},item_ids={keys!r},
              population='Đánh giá khả năng thực hiện theo EDA A và Survey; chưa có population development để đo',
              resources=[],references=references,
              basis=lambda key:[{{'ref_id':'template','section':key}},{{'ref_id':'protocol','section':'Cổng trước B/C'}},{{'ref_id':'parent_a','section':'A2/A3/A6/A9'}}],
              libraries={{'PyYAML':yaml.__version__}})
feature_matrix = {FEATURE_MATRIX!r}
display(pd.DataFrame(feature_matrix,columns=['candidate','inputs','basis','interpretation','status','needed_evidence']))
'''))
    reasons = {
    'B1.1':'Số dòng auth/audit không phải số event của account. Cần event grain, account và outcome đã mapping.',
    'B1.2':'Không tính concentration/Gini trên tên acct thô khi namespace/actor chưa xác minh.',
    'B1.3':'Lịch sử tài khoản cần identity nhất quán và snapshot development; tám scenario tách biệt.',
    'B1.4':'Chuỗi thời gian thu thập ở A7 khác chuỗi hành vi account. Testbed 4–6 ngày không đủ lịch sử 7 ngày trước/sau theo template.',
    'B1.5':'Phân loại ngoại lai cần B1 và miền giá trị theo resource; hiếm không đồng nghĩa tấn công.',
    'B2':'Chưa có quan hệ account-device/network có provenance; IP nội bộ không thay thiết bị/người.',
    'B3.1':'ses chưa có bằng chứng biên phiên, mở/đóng hoặc quy tắc inactivity phù hợp.',
    'B3.2':'Audit type chưa ánh xạ action_type; tie giữa record cùng một thao tác không tạo thứ tự nhân quả.',
    'B3.3':'Cần tập chuyển tiếp đúng grain B3.2; không dùng nhãn để chọn cặp hiếm.',
    'B3.4':'Cần mapping stage requested/decided/completed theo record; res của audit chưa phải quyết định gateway.',
    'B4':'Chưa có thuộc tính role/phòng ban ở thời điểm event đã được xác minh; context.yml không tự là peer group.',
    'B5.1':'Cần B1/B2 trên hai cửa sổ development; không lấy PSI của toàn log dị thể.',
    'B5.2':'Cần lịch sử account theo snapshot; ngưỡng warm-up không được chọn theo nhãn.',
    'B5.3':'Chưa có phân đoạn account được xác minh; scenario là ranh giới dữ liệu, không là role.',
    'B6.1':'Cần các đại lượng B1/B2 đã đo đúng grain; không tương quan số dòng giữa family khác nhau.',
    'B6.2':'Token audit res/type có thể phụ thuộc cấu trúc record; cần event mapping trước khi diễn giải là hành vi.',
    'B6.3':'Chưa có event nối hai thực thể với identity được xác minh để dựng đồ thị.',
    'B6.4':'Không nối log đa nguồn theo tên account hoặc IP thiếu namespace/provenance.',
    'B6.5':'Cần B6.1/B6.2 và các cửa sổ/phân đoạn hợp lệ trước kiểm độ bền.',
    'B6.6':'Cần quan hệ trường được tài liệu xác định rõ; không áp phụ thuộc Country–ASN của RBA.',
    'B7':'A4 có thiếu theo record type ở audit; cơ chế thiếu hành vi cần snapshot và nhóm account hợp lệ.',
    'B8':'Các ứng viên vẫn là giả thuyết; thiếu tần suất và ổn định B1–B7 trên development.',
    'B9':'Downstream chưa được mở: mapping, holdout, snapshot, audit và B1–B7 còn thiếu.',
    'C1':'Không có population đơn vị chấm từ development; tỷ lệ có acct trên raw không thay tỷ lệ tính feature.',
    'C2':'Chưa có feature thực đo; không vẽ phân phối giả từ fixture.',
    'C3':'Chưa có bảng feature cùng đơn vị chấm; không suy trùng lặp từ tên/công thức.',
    'C4':'Cần feature thật trên hai cửa sổ development; testbed ngắn không chứng minh ổn định dài hạn.',
    'C5':'Thiếu available_at và snapshot. Test fixture của prototype không thay replay ít nhất 1.000 đơn vị chấm thật.',
    'C6':'Mỗi ứng viên có mô tả analyst; khả năng chuyển sang hệ thống mục tiêu cần signal inventory và mapping được kiểm.',
    'C7':'Chưa có feature được chứng nhận để chuyển signal/model/dashboard; giữ nguyên cổng Evaluability.',
    }
    for key in keys:
        cells.append(markdown(f'## {key}\n\n{reasons[key]}\n\n**Bằng chứng và ý nghĩa cho HKDN:** đối chiếu ma trận ứng viên, EDA A và protocol. Điều kiện mở phải gắn đúng resource/snapshot; nhiều log hoặc nhiều annotation không đủ chứng minh khả năng sử dụng feature.'))
        if key in ('B8','C6'):
            cells.append(code(f'''
with run.measure({key!r}):
    run.emit('candidate_evaluability','AIT candidate decisions with evidence and alternatives',
             [eda.text('candidate','Ứng viên'),eda.text('inputs','Đầu vào'),eda.text('basis','Bằng chứng'),eda.text('interpretation','Giải thích'),eda.text('needed_evidence','Còn cần')],
             [eda.row(status,reason,candidate=name,inputs=inputs,basis=basis,interpretation=meaning,needed_evidence=reason)
              for name,inputs,basis,meaning,status,reason in feature_matrix])
'''))
        else:
            cells.append(code(f"with run.measure({key!r}):\n    run.skip('not_measured',blocked+' '+{reasons[key]!r})"))
    cells += [markdown('''## Quyết định và đường mở tiếp

    Bộ notebook/JSON đã công bố kết quả đánh giá khả năng thực hiện. Phần đo thực nghiệm vẫn bị chặn; không được báo cáo feature đạt C1/C5 hoặc model-ready. Hoàn thành mapping một resource quan sát được, audit và publish development, cố định protocol/spec rồi triển khai các metric tương ứng ngay tại từng ô.
    '''),code('run.finish()')]
    save(path,cells)


if __name__=='__main__':
    build_a()
    build_bc('B')
    build_bc('C')
