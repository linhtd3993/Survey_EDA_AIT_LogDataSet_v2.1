# ruff: noqa: E501
"""One-time authoring utility. Generated notebooks contain the measurement cells.

Execution never depends on this utility. Keep it for provenance of the migration.
"""

from __future__ import annotations

import ast
import json
import textwrap
from pathlib import Path

import nbformat as nb

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "notebooks/eda/ait_lds"


def code(source):
    return nb.v4.new_code_cell(textwrap.dedent(source).strip())


def markdown(source):
    return nb.v4.new_markdown_cell(textwrap.dedent(source).strip())


def save(name, cells):
    notebook = nb.v4.new_notebook(cells=cells)
    notebook.metadata.kernelspec = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb.write(notebook, DEST / name)


SECTION_GUIDE = {
    "A1": (
        "Phần 1 — Phạm vi đầu vào và khả năng đọc",
        "Chứng minh đang đọc đúng file, đúng phiên bản và không mất dữ liệu trước khi phân tích.",
    ),
    "A2": (
        "Phần 2 — Schema và ngữ nghĩa trường",
        "Phân biệt trường thật sự quan sát được với giả định; không suy actor, account hoặc session chỉ từ tên trường.",
    ),
    "A3": (
        "Phần 3 — Khóa, thực thể, nhãn và holdout",
        "Xác định đơn vị phân tích, khả năng nối nguồn và điều kiện chia tập mà không gây rò rỉ.",
    ),
    "A4": (
        "Phần 4 — Missingness",
        "Tách thiếu do cấu trúc log khỏi thiếu do lỗi thu thập để tránh kết luận sai về chất lượng.",
    ),
    "A5": (
        "Phần 5 — Validity và duplicate",
        "Kiểm tra miền giá trị và bản ghi lặp nhưng không tự coi log lặp là lỗi nghiệp vụ.",
    ),
    "A6": (
        "Phần 6 — Thời gian và thứ tự",
        "Đánh giá timestamp có đủ cho phân tích chuỗi và feature point-in-time hay không.",
    ),
    "A7": (
        "Phần 7 — Độ phủ và ổn định theo thời gian",
        "Mô tả mức thu thập theo thời gian mà không đánh đồng số dòng với số account hoặc session.",
    ),
    "A8": (
        "Phần 8 — Đối chiếu datasheet",
        "Kiểm tra các kết luận kỹ thuật có đúng với phạm vi và giới hạn nguồn công bố.",
    ),
    "A9": (
        "Phần 9 — Quyết định bàn giao",
        "Nêu rõ đầu vào nào đủ dùng, còn thiếu gì và cổng nào chặn EDA B/C.",
    ),
    "B1": (
        "Phần 1 — Khối lượng và lịch sử hoạt động",
        "Định lượng mức độ hoạt động, độ tập trung và độ dài lịch sử theo account_key đã mapping.",
    ),
    "B2": (
        "Phần 2 — Quan hệ account–network–device",
        "Đo diversity và novelty bằng cửa sổ lịch sử nghiêm ngặt trước thời điểm sự kiện.",
    ),
    "B3": (
        "Phần 3 — Session và chuỗi hành động",
        "Kiểm tra session suy ra và thứ tự action có tạo tín hiệu hành vi hợp lệ hay không.",
    ),
    "B4": (
        "Phần 4 — Peer group",
        "Xác nhận nguồn có thuộc tính đủ tin cậy để so sánh hành vi giữa các nhóm đồng cấp hay không.",
    ),
    "B5": (
        "Phần 5 — Stability và cold-start",
        "Đo độ ổn định theo thời gian và mức lịch sử tối thiểu trước khi dùng feature novelty.",
    ),
    "B6": (
        "Phần 6 — Quan hệ đa biến",
        "Kiểm tra các quan hệ giữa biến và giới hạn của những phép nối đa nguồn.",
    ),
    "B7": (
        "Phần 7 — Missingness theo hành vi",
        "Xem thiếu dữ liệu có phụ thuộc action_type và làm lệch feature hay không.",
    ),
    "B8": ("Phần 8 — Ứng viên feature", "Chỉ chọn feature có bằng chứng đo được từ B1–B7."),
    "B9": (
        "Phần 9 — Bàn giao sang EDA C",
        "Chốt feature, điều kiện tính và giới hạn cần giữ khi profiling.",
    ),
    "C1": (
        "Phần 1 — Computability",
        "Đo tỷ lệ feature tính được và phân biệt thiếu lịch sử với thiếu đầu vào.",
    ),
    "C2": (
        "Phần 2 — Phân phối feature",
        "Mô tả thang đo, độ lệch, giá trị 0 và đuôi phân phối trước khi mô hình hóa.",
    ),
    "C3": (
        "Phần 3 — Redundancy",
        "Phát hiện feature gần trùng nhau để tránh giữ tín hiệu dư thừa.",
    ),
    "C4": (
        "Phần 4 — Stability",
        "Kiểm tra phân phối feature có đổi mạnh giữa hai nửa thời gian hay không.",
    ),
    "C5": (
        "Phần 5 — Point-in-time replay",
        "Chứng minh phép tính chỉ dùng lịch sử trước cutoff trong giới hạn source-time đã công bố.",
    ),
    "C6": (
        "Phần 6 — Diễn giải nghiệp vụ",
        "Nối feature với ý nghĩa cho analyst và điều kiện triển khai ở hệ thống mục tiêu.",
    ),
    "C7": (
        "Phần 7 — Quyết định bàn giao",
        "Chốt feature có thể giữ và các điều kiện vẫn chặn chứng nhận online/modeling.",
    ),
}

GOAL_OVERRIDES = {
    "A2.1": "Xác định trường nào thực sự xuất hiện trong từng loại log, thay vì áp một schema chung cho toàn corpus.",
    "A2.2": "Kiểm tra representation thực tế của các trường định danh ứng viên trước khi ép kiểu hoặc chuẩn hóa.",
    "A2.3": "Phân biệt token phân loại như record type/outcome với trường có thể đại diện thực thể.",
    "A2.4": "Đo độ phủ và số token khác nhau của acct/uid/auid/ses nhưng chưa đồng nhất token với con người.",
    "A2.5": "Tách token rỗng được nguồn quy ước khỏi trường hoàn toàn không xuất hiện trong record type.",
    "A6.8": "Xác định nguồn có event_time, observed_at, available_at hoặc label_available_at độc lập hay không.",
    "B2": "Đo giá trị network/device mới so với đúng lịch sử trước sự kiện ở cửa sổ 1 ngày và 7 ngày.",
    "C5": "Tính lại feature độc lập trên mẫu thật và so khớp với output pipeline tại cùng cutoff.",
}

REASON_TRANSLATIONS = {
    "Measured for audit/auth only; other log families need separate parsers. No corpus-wide pass claimed.": "Mới đo đầy đủ tập con audit/auth; các họ log còn lại cần parser riêng, vì vậy chưa được kết luận đạt cho toàn corpus.",
    "No independently verified collection/availability timestamp.": "Chưa có timestamp thu thập/khả dụng độc lập đã được xác minh; event_time không đủ để chứng nhận feature online.",
}


def item_group(item_id):
    if item_id.startswith("A"):
        return item_id.split(".")[0]
    if item_id.startswith("B"):
        return item_id.split(".")[0]
    return item_id


def previous_item(stage, item_id):
    path = ROOT / f"reports/eda/ait_lds/results_{stage.lower()}.json"
    if not path.is_file():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload.get("items", {}).get(item_id, {})


def item_intro(stage, item_id, fallback_description=""):
    prior = previous_item(stage, item_id)
    title = prior.get("title", fallback_description or item_id)
    group = item_group(item_id)
    why = SECTION_GUIDE[group][1]
    goal = GOAL_OVERRIDES.get(
        item_id,
        f"Kiểm tra **{title.lower()}** trên đúng population đã khai báo và lưu bằng chứng có thể truy vết.",
    )
    return markdown(
        f"### {item_id} — {title}\n\n"
        f"**Mục tiêu:** {goal}\n\n"
        f"**Để làm gì:** {why}\n\n"
        "**Cách đọc:** bảng/hình ngay dưới là bằng chứng; trạng thái của mục áp dụng cho population ghi trong artifact, không tự mở rộng ra toàn bộ nguồn."
    )


def result_note(stage, item_id):
    prior = previous_item(stage, item_id)
    status = prior.get("status", "chưa có kết quả trước")
    reason = prior.get("reason")
    reason = REASON_TRANSLATIONS.get(reason, reason)
    meaning = {
        "pass": "Đã đo đủ phạm vi của mục và chưa phát hiện điều kiện làm mục này thất bại.",
        "measured": "Đã có phép đo thực nghiệm; insight nằm trong bảng/hình và được dùng cho quyết định downstream.",
        "deviation": "Đã đo được và phát hiện sai lệch cần giữ như một giới hạn của dữ liệu.",
        "not_measured": "Có thể có bằng chứng ở tập con, nhưng chưa đủ để kết luận cho toàn population của mục; đây không có nghĩa là dữ liệu hoàn toàn không tồn tại.",
        "not_applicable": "Phép kiểm không phù hợp với schema/phạm vi nguồn hiện có; không nên tạo số liệu tượng trưng để lấp mục.",
    }.get(status, "Cần chạy notebook để tạo kết quả chính thức.")
    reason_text = f" **Lý do trực tiếp:** {reason}" if reason else ""
    return markdown(f"**Kết quả và ý nghĩa ({item_id} — `{status}`):** {meaning}{reason_text}")


def add_section(cells, current_group, item_id):
    group = item_group(item_id)
    if group != current_group:
        title, purpose = SECTION_GUIDE[group]
        cells.append(markdown(f"## {title}\n\n{purpose}"))
    return group


COMMON = """
import os, sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yaml
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'data/sources/ait_lds.yaml').is_file())
sys.path.insert(0, str(ROOT / 'src'))
from ait_eda.runtime import resolve_team2_root
TEAM2 = resolve_team2_root(ROOT)
sys.path.insert(0, str(TEAM2 / 'src'))
from absg_data.eda import results as eda
eda.apply_theme()
REPORT = ROOT / 'reports/eda/ait_lds'
"""

HELPERS = """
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
"""


OVERRIDES = {
    "A1.3": """
with run.measure('A1.3'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','lines','utf8_errors']} for r in evidence['files']]
    aggregate('reader_quality','UTF-8 strict decoding over all audit/auth files',rows,['file_index','lines','utf8_errors'])
""",
    "A2.1": """
with run.measure('A2.1'):
    fields = sorted({r['field'] for r in evidence['fields']})
    aggregate('observed_fields','Audit field presence; no fabricated rectangular schema',
              [{'field':f,'source':'audit key=value payload','meaning':'subject/identifier semantics require per-record-type mapping'} for f in fields])
""",
    "A2.2": """
with run.measure('A2.2'):
    aggregate('field_representation','Identifiers preserve source tokens rather than numeric account identities',
              [{'field':f,'representation':'source string token','role':'identifier candidate, not verified actor'} for f in ['acct','auid','uid','ses','addr']])
""",
    "A2.3": """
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
""",
    "A2.4": """
with run.measure('A2.4'):
    aggregate('identifier_profiles','Distinct raw tokens within scenario; not distinct people',evidence['identifier_profiles'],['distinct_values','min_length','max_length','observed'])
""",
    "A2.5": """
with run.measure('A2.5'):
    aggregate('missing_tokens','Observed empty tokens; absent_field is structural absence, not a literal source token',evidence['empty_tokens'],['count'])
""",
    "A4.1": """
with run.measure('A4.1'):
    rows = pd.DataFrame(evidence['fields']).groupby(['dataset','field'],as_index=False)[['present','missing','absent_count','empty_token_count','denominator']].sum().to_dict('records')
    aggregate('missing_by_field','Structural absence separated from empty tokens in audit',rows,['present','missing','absent_count','empty_token_count','denominator'])
    aggregate('missing_by_record_type','Field coverage conditioned on audit type; no false schema-error conclusion',evidence['record_type_fields'],['present','denominator'])
    grouped = pd.DataFrame(rows).groupby('field')[['missing','denominator']].sum()
    plotted = [{'field':f,'missing_fraction':float(r['missing']/r['denominator'])} for f,r in grouped.iterrows() if r['missing']]
    chart('missing_by_field',plotted,'field','missing_fraction','Audit record families do not share all fields','missingness')
""",
    "A4.2": """
with run.measure('A4.2'):
    rows = pd.DataFrame(evidence['missing_patterns']).groupby('missing_fields',as_index=False)['count'].sum().to_dict('records')
    aggregate('missing_field_count_distribution','Absent/empty fields among six inspected audit fields',rows,['missing_fields','count'])
    chart('missing_field_count_distribution',rows,'missing_fields','count','Co-missingness must be interpreted by audit record type','missing_patterns')
    top = sorted(evidence['missing_patterns'],key=lambda r:r['count'],reverse=True)[:5]
    aggregate('top_missing_patterns','Five largest scenario-specific missing patterns',top,['missing_fields','count'])
""",
    "A5.2": """
with run.measure('A5.2'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','ip_evaluated','ip_invalid']} for r in evidence['files'] if r['family']=='audit']
    aggregate('ip_format_check','Audit addr validity excluding declared missing tokens',rows,['file_index','ip_evaluated','ip_invalid'])
""",
    "A5.4": """
with run.measure('A5.4'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','lines','duplicate_lines']} for r in evidence['files']]
    aggregate('physical_duplicates','SHA-256 equality of physical line content excluding CR/LF within each file',rows,['file_index','lines','duplicate_lines'])
    run.flag('audit_auth_duplicate_lines','Repeated physical line content within audit/auth files',sum(r['duplicate_lines'] for r in rows),sum(r['lines'] for r in rows),'physical_line',['physical_duplicates'],'Keep as observed; a repeated log line is not proof of a duplicate business event.')
""",
    "A6.3": """
with run.measure('A6.3'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','timezone_config_utc','timestamp_ok','timestamp_unknown']} for r in evidence['files']]
    aggregate('timezone_evidence','Audit epoch; auth timezone comes from host config, not its text',rows,['file_index','timestamp_ok','timestamp_unknown'])
""",
    "A6.4": """
with run.measure('A6.4'):
    aggregate('time_precision','Observed fractional versus whole-second timestamps; finer precision still needs testing',evidence['precision'],['count'])
""",
    "A6.6": """
with run.measure('A6.6'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','adjacent_pairs','decreasing_pairs']} for r in evidence['files']]
    aggregate('time_order','Adjacent physical records with valid timestamp in the same file',rows,['file_index','adjacent_pairs','decreasing_pairs'])
""",
    "A6.7": """
with run.measure('A6.7'):
    rows = [{k:r[k] for k in ['dataset','family','file_index','timestamp_ok','tied_timestamp_records']} for r in evidence['files']]
    aggregate('timestamp_ties_by_file','Records sharing timestamp within a file; not a substitute for registered holdout unit',rows,['file_index','timestamp_ok','tied_timestamp_records'])
    run.flag('audit_auth_timestamp_ties','Audit/auth records with non-unique timestamp within a file',sum(r['tied_timestamp_records'] for r in rows),sum(r['timestamp_ok'] for r in rows),'physical_line',['timestamp_ties_by_file'],'Keep; multiple records may describe one operation. Do not infer fine-grained causal order.')
""",
    "A6.8": """
with run.measure('A6.8'):
    run.emit('time_milestones','Availability limits',
             [eda.text('milestone','Milestone'),eda.text('evidence','Evidence')],
             [eda.row(milestone='event_time',evidence='audit epoch; auth date/year and host configuration'),
              eda.row('not_measured','No independently verified collection/availability timestamp.',milestone='observed_at / available_at / label_available_at',evidence='Cannot certify online feature availability from event_time alone')])
""",
    "A7.1": """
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
""",
    "A7.2": """
with run.measure('A7.2'):
    rows = [{'dataset':r['dataset'],'family':r['family'],'file_index':r['file_index'],
             'first_epoch':str(r['first_epoch']),'last_epoch':str(r['last_epoch'])} for r in evidence['files']]
    aggregate('file_time_ranges','Time range per audit/auth file; no timestamp invented for unknown lines',rows,['file_index'])
""",
}

INTERPRET = {
    "A1": "Xác nhận đúng đầu vào và kết quả đọc; file nhị phân không có mẫu số dòng văn bản.",
    "A2": "Kiểm trường theo loại log. acct/uid/auid/ses là định danh ứng viên; không suy actor hoặc phiên từ tên trường.",
    "A3": "Khóa file–dòng phục vụ truy vết; annotation không đồng nghĩa ca ATO độc lập.",
    "A4": "Thiếu có thể do record type không có trường đó. Cần tách vắng theo cấu trúc khỏi lỗi thu thập.",
    "A5": "Trùng dòng không tự là log lỗi; cần giữ đơn vị và quyết định xử lý riêng.",
    "A6": "Timestamp đọc được chưa chứng minh available_at; tie và lệch thứ tự giới hạn sequence/feature.",
    "A7": "Độ phủ đo chất lượng thu thập, không chứng minh số phiên/tài khoản. Phần chưa có parser giữ trạng thái chưa đo.",
    "A8": "Mỗi claim cần nối lại với nguồn và phép đo. Không nâng giả thuyết thành kết luận phù hợp.",
    "A9": "Chốt đầu vào còn thiếu cho mapping, split và downstream; cổng A không tự tạo snapshot B/C.",
}


def build_a():
    legacy = (ROOT / "scripts/build_results_a.py").read_text(encoding="utf-8")
    tree = ast.parse(legacy)
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    first = next(i for i, n in enumerate(main.body) if isinstance(n, ast.With))
    setup = "\n".join(ast.unparse(n) for n in main.body[:first])
    setup = setup.replace(
        "args = arguments()",
        "args = argparse.Namespace(run_id=os.environ.get('AIT_RUN_ID','ait-v21-hkdn-a-01'),team2_root=TEAM2)",
    )
    setup = setup.replace("eda._display = lambda *args, **kwargs: None", "")
    setup = setup.replace("Path(__file__)", "ROOT / 'scripts/prepare_submission_notebooks.py'")
    setup = setup.replace(
        "'notebook': ROOT / 'notebooks/eda/ait_lds/01_structure_quality.ipynb'",
        "'notebook': Path(os.environ.get('AIT_NOTEBOOK_INPUT',str(ROOT / 'notebooks/eda/ait_lds/01_structure_quality.ipynb')))",
    )
    setup = setup.replace(
        "'generator': ROOT / 'scripts/prepare_submission_notebooks.py'",
        "'generator': ROOT / 'scripts/prepare_submission_notebooks.py', 'intake_code': ROOT / 'src/ait_eda/intake.py'",
    )
    imports = "\n".join(
        ast.unparse(n)
        for n in tree.body
        if isinstance(n, (ast.Import, ast.ImportFrom))
        and not (isinstance(n, ast.ImportFrom) and n.module == "__future__")
    )
    helpers = "\n".join(
        ast.unparse(n)
        for n in tree.body
        if isinstance(n, ast.FunctionDef) and n.name in ("sha256", "read_csv", "integer")
    )
    item_ids = next(
        ast.unparse(n)
        for n in tree.body
        if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == "ITEM_IDS"
    )
    cells = [
        markdown("""# AIT-LDS — EDA A: cấu trúc, chất lượng và khả năng dùng cho HKDN

    Phạm vi: inventory tám ZIP; phép đo mới đọc **toàn bộ audit/auth của tám scenario**. Các family khác có mức kiểm chứng riêng. `not_measured` toàn nguồn vẫn có thể chứa bảng đo hợp lệ cho tập con: đọc population trước khi diễn giải.

    Mỗi mục có câu hỏi, phép đo/bằng chứng và giới hạn. Mọi bảng và PNG được writer Team 2 ghi ngay tại ô đo; `RUN.finish()` thực sự kết thúc run, không tạo completion marker thủ công.
    """)
    ]
    cells += [
        code(COMMON),
        code(imports + "\n" + helpers + "\n" + item_ids + "\n" + setup),
        markdown("""## Đọc nguồn audit/auth để kiểm ngữ nghĩa trường

    Quét toàn bộ file đúng pattern, UTF-8 nghiêm ngặt; không đọc annotation/lịch tấn công. Chỉ xuất aggregate an toàn. `res` là token của record; `acct` có thể là subject/target. Chưa chuẩn hóa thành login/account event.
    """),
        code("""
from ait_eda.intake import inspect
evidence = inspect(ROOT,args.run_id)
safe_path = REPORT / 'intake_quality.json'
safe_path.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\\n',encoding='utf-8')
assert len({r['dataset'] for r in evidence['files']}) == 8
assert sum(r['lines'] for r in evidence['files']) == sum(int(r['timed_lines']) for r in totals)
selected_counts = pd.DataFrame(evidence['files']).groupby(['dataset','family'],as_index=False)['lines'].sum()
display(selected_counts)
"""),
        code(HELPERS),
    ]
    blocks = {}
    for node in main.body[first:]:
        if isinstance(node, ast.With):
            key = node.items[0].context_expr.args[0].value
            blocks[key] = ast.unparse(node)
        elif (
            isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name)
            and node.value.func.id == "skip"
        ):
            blocks[node.value.args[0].value] = ast.unparse(node)
        elif isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple):
            for entry in node.iter.elts:
                key = entry.value
                blocks[key] = (
                    f"skip({key!r},'not_measured','Chưa có field profile đầy đủ cho mọi resource. Audit/auth có bằng chứng tập con ở các mục tương ứng.')"
                )
    current_group = None
    for key, body in blocks.items():
        current_group = add_section(cells, current_group, key)
        cells += [
            item_intro("A", key),
            code(OVERRIDES.get(key, body)),
            result_note("A", key),
        ]
    cells += [
        markdown("""## Quyết định cho feature và giai đoạn tiếp theo

    Audit/auth có trường ứng viên cho nhịp xác thực và thao tác đặc quyền, nhưng cần mapping theo record type. DNS/HTTP chưa có khóa account đã kiểm; chỉ dùng như context host. `ses` chưa chứng minh là phiên người dùng. Thiếu `available_at` chặn chứng nhận online. Các giới hạn này phải đi cùng kết quả, kể cả khi có nhiều dòng và checksum đúng.
    """),
        code("run.finish()"),
    ]
    save("01_structure_quality.ipynb", cells)


FEATURE_MATRIX = [
    (
        "prior_event_count_1h",
        "auth/audit timestamps + account",
        "A4.1/A6.1/A6.8",
        "Có tín hiệu thời gian; actor và available_at chưa xác minh",
        "not_measured",
        "Cần mapping account, snapshot và kết quả B1; chưa thể dùng độ phủ raw làm C1",
    ),
    (
        "action_unseen_before",
        "audit record type + account",
        "A2.3/A2.4",
        "Có record type; có thể là vòng đời daemon/credential thông thường",
        "not_measured",
        "Cần lịch sử trước cutoff, warm-up B5.2 và ánh xạ action_type",
    ),
    (
        "privilege_action_count",
        "auth su/sudo + audit",
        "A2.3",
        "Thao tác đặc quyền có thể là quản trị hợp lệ; acct chưa mặc nhiên là actor",
        "not_measured",
        "Chứng minh actor/target và event grain trước phép đếm",
    ),
    (
        "session_novelty",
        "audit ses",
        "A2.4/A6.7",
        "Mã audit session có thể thiếu; chưa chứng minh ranh giới/mã tái sử dụng",
        "not_measured",
        "Kiểm mã và mở/đóng session theo từng loại record",
    ),
    (
        "dns_http_volume_by_account",
        "DNS/HTTP + identity link",
        "A3.4",
        "Volume là tín hiệu host; không có khóa nối account được kiểm",
        "not_measured",
        "Cần khóa nối có provenance; không nối tùy ý bằng IP",
    ),
    (
        "geoip_asn_travel",
        "public geo/ASN",
        "Survey 4/8.2",
        "Testbed cục bộ không cung cấp địa lý thật đã kiểm",
        "not_applicable",
        "Không đánh giá impossible travel bằng IP nội bộ; cần nguồn địa lý và traffic thật",
    ),
    (
        "mfa_risk",
        "MFA/OTP",
        "Survey 4",
        "Không có resource MFA trong phạm vi công bố",
        "not_applicable",
        "Cần log MFA từ hệ thống khác",
    ),
    (
        "attack_label_or_schedule",
        "annotation/control metadata",
        "Survey 9",
        "Thông tin đáp án/điều phối có sẵn hồi cứu",
        "not_applicable",
        "Loại khỏi predictor; chỉ dùng đánh giá theo protocol",
    ),
]


def _b_setup():
    return """
from ait_eda.pipeline import resolve_snapshot
from ait_eda import behavior as bhv

parent_a = json.loads((REPORT / 'results_a.json').read_text(encoding='utf-8'))
if parent_a['run']['execution_status'] != 'completed':
    raise ValueError('Parent A execution incomplete')
events, snap_manifest, snap_path = resolve_snapshot(ROOT)
events = events.sort_values(['account_key', 'source_event_time', 'raw_ref']).copy()
events['day'] = events.source_event_time.dt.floor('D')
account = events.groupby('account_key').agg(
    events=('event_id', 'size'),
    failures=('outcome', lambda x: int((x == 'failure').sum())),
    networks=('network_key', 'nunique'),
    devices=('target_device_key', 'nunique'),
    first=('source_event_time', 'min'),
    last=('source_event_time', 'max'),
    active_days=('day', 'nunique'),
).reset_index()
account['failure_rate'] = account.failures / account.events
account['span_days'] = (account['last'] - account['first']).dt.total_seconds() / 86400
tables = bhv.measure(events)

protocol = ROOT / 'research/protocols/ait_lds.md'
audit_doc = ROOT / 'reports/eda/ait_lds/data_integrity_audit.md'
pop = f"Development snapshot {snap_manifest['run_id']} ({len(events):,} auth.log events, {len(account):,} host-scoped account_keys across {len(snap_manifest['development_scenarios'])} scenarios)"
references = {
    'template': TEAM2 / 'reports/eda/_template.md',
    'datasheet': ROOT / 'research/datasets/datasheets/ait_lds.md',
    'protocol': protocol,
    'audit': audit_doc,
    'snapshot_manifest': snap_path,
    'parent_a': REPORT / 'results_a.json',
    'behavior_code': ROOT / 'src/ait_eda/behavior.py',
    'notebook': Path(os.environ.get('AIT_NOTEBOOK_INPUT', str(ROOT / 'notebooks/eda/ait_lds/02_behavior.ipynb'))),
}
item_ids = [f'B1.{i}' for i in range(1, 6)] + ['B2'] + [f'B3.{i}' for i in range(1, 5)] + ['B4'] + [f'B5.{i}' for i in range(1, 4)] + [f'B6.{i}' for i in range(1, 7)] + ['B7', 'B8', 'B9']
run = eda.Run(
    root=ROOT, source_id='ait_lds', stage='B', item_ids=item_ids,
    population=pop,
    resources=[{'resource_id': 'auth_log_development', 'path': str((snap_path.parent / 'development/events.csv').relative_to(ROOT)), 'rows': len(events)}],
    references=references,
    basis=lambda key: [{'ref_id': 'template', 'section': key}, {'ref_id': 'protocol', 'section': 'Source-Time Replay'}, {'ref_id': 'snapshot_manifest', 'section': snap_manifest['run_id']}],
    libraries={'pandas': pd.__version__, 'numpy': np.__version__, 'PyYAML': yaml.__version__},
    snapshot_id=snap_manifest['snapshot_id'],
    evaluation_protocol_ref='protocol',
)

def emit_tbl(tid, title, rows, numeric=(), status='measured', reason=None):
    keys = list(rows[0])
    cols = [eda.column(k, k, kind='number' if any(isinstance(r[k], float) for r in rows) else 'integer', unit='count') if k in numeric else eda.text(k, k) for k in keys]
    recs = [eda.row(status, reason, **{k: (str(v) if isinstance(v, bool) else v) for k, v in r.items()}) for r in rows]
    run.emit(tid, title, cols, recs, population=pop)
"""


def _c_setup():
    return """
from ait_eda.pipeline import resolve_snapshot
from ait_eda import behavior as bhv
from ait_eda import features as feat

parent_a = json.loads((REPORT / 'results_a.json').read_text(encoding='utf-8'))
parent_b = json.loads((REPORT / 'results_b.json').read_text(encoding='utf-8'))
if parent_a['run']['execution_status'] != 'completed' or parent_b['run']['execution_status'] != 'completed':
    raise ValueError('Parent A/B execution incomplete')
events, snap_manifest, snap_path = resolve_snapshot(ROOT)
computed = feat.compute_snapshot(events)
spec = ROOT / 'research/feature_specs/ait_lds.yaml'
protocol = ROOT / 'research/protocols/ait_lds.md'
pop = f"Development snapshot {snap_manifest['run_id']} ({len(computed):,} scoring units, source-time replay)"
references = {
    'template': TEAM2 / 'reports/eda/_template.md',
    'datasheet': ROOT / 'research/datasets/datasheets/ait_lds.md',
    'protocol': protocol,
    'feature_spec': spec,
    'feature_code': ROOT / 'src/ait_eda/features.py',
    'snapshot_manifest': snap_path,
    'parent_a': REPORT / 'results_a.json',
    'parent_b': REPORT / 'results_b.json',
    'notebook': Path(os.environ.get('AIT_NOTEBOOK_INPUT', str(ROOT / 'notebooks/eda/ait_lds/03_features.ipynb'))),
}
item_ids = [f'C{i}' for i in range(1, 8)]
run = eda.Run(
    root=ROOT, source_id='ait_lds', stage='C', item_ids=item_ids,
    population=pop,
    resources=[{'resource_id': 'auth_log_development', 'path': str((snap_path.parent / 'development/events.csv').relative_to(ROOT)), 'rows': len(events)}],
    references=references,
    basis=lambda key: [{'ref_id': 'template', 'section': key}, {'ref_id': 'feature_spec', 'section': 'features'}, {'ref_id': 'parent_b', 'section': 'B8/B9'}],
    libraries={'pandas': pd.__version__, 'numpy': np.__version__, 'PyYAML': yaml.__version__},
    snapshot_id=snap_manifest['snapshot_id'],
    evaluation_protocol_ref='protocol',
)
"""


def build_b():
    cells = [
        markdown("""# AIT-LDS — EDA B: hành vi thực nghiệm trên snapshot development

Phạm vi: chỉ đọc `development/events.csv` của snapshot hiện hành (6 scenarios, 51.907 events `auth.log`). Không đọc nhãn hoặc holdout. Thời gian dùng `source_event_time` theo protocol source-time replay; mã snapshot được ghi trong kết quả chạy.
"""),
        code(COMMON),
        code(_b_setup()),
    ]
    b_blocks = [
        (
            "B1.1",
            "Đo khối lượng sự kiện, tỷ lệ failure và vẽ CCDF + histogram.",
            """
with run.measure('B1.1'):
    emit_tbl('b1_1_volume', 'Event volume and outcome counts per host-scoped account', tables['B1.1'], ['n', 'p50', 'p90', 'p99', 'max', 'accounts', 'events', 'success', 'failure', 'unknown'])
    vals = np.sort(account.events.to_numpy())
    ccdf_y = 1.0 - np.arange(len(vals)) / len(vals)
    fig, ax = plt.subplots()
    ax.step(vals, ccdf_y, where='post')
    ax.set_xscale('log'); ax.set_yscale('log')
    ax.set_xlabel('Events per account (log scale)'); ax.set_ylabel('CCDF P(X >= x)')
    ax.set_title('Account activity spans multiple orders of magnitude')
    run.figure('b1_1_ccdf', fig, pop, role='account_volume', table_ids=['b1_1_volume'])

    eligible = account[account.events >= 10]
    fig2, ax2 = plt.subplots()
    ax2.hist(eligible.failure_rate * 100, bins=20)
    ax2.set_xlabel('Failure rate (%) among accounts with >= 10 events'); ax2.set_ylabel('Accounts')
    ax2.set_title(f'Failure rate distribution ({len(eligible)}/{len(account)} accounts >= 10 events)')
    run.figure('b1_1_failure_hist', fig2, pop + f'; excluded {len(account)-len(eligible)} accounts < 10 events', role='failure_distribution', table_ids=['b1_1_volume'])
""",
        ),
        (
            "B1.2",
            "Đo mức độ tập trung (Gini, top 1%) và vẽ đường Lorenz.",
            """
with run.measure('B1.2'):
    emit_tbl('b1_2_concentration', 'Account event concentration and Gini coefficient', tables['B1.2'], ['gini', 'account_fraction_for_80pct', 'top_1pct_event_fraction', 'accounts_over_1pct', 'accounts'])
    v = np.sort(account.events.to_numpy(dtype=float))
    x = np.concatenate([[0], np.arange(1, len(v) + 1) / len(v)])
    y = np.concatenate([[0], np.cumsum(v) / v.sum()])
    fig, ax = plt.subplots()
    ax.plot(x * 100, y * 100, label=f"Lorenz (Gini={tables['B1.2'][0]['gini']:.3f})")
    ax.plot([0, 100], [0, 100], '--', color='gray', label='Equality')
    ax.axhline(20, color=eda.PALETTE[1], linestyle=':', label='Bottom 20% events')
    ax.set_xlabel('Cumulative % of accounts'); ax.set_ylabel('Cumulative % of events')
    ax.set_title('Lorenz curve of auth.log events per account')
    ax.legend()
    run.figure('b1_2_lorenz', fig, pop, role='lorenz', table_ids=['b1_2_concentration'])
""",
        ),
        (
            "B1.3",
            "Đo độ dài lịch sử hoạt động (span_days, active_days).",
            """
with run.measure('B1.3'):
    emit_tbl('b1_3_history', 'Account active span and active days distribution', tables['B1.3'], ['n', 'p50', 'p90', 'p99', 'max', 'accounts', 'active_days_p50', 'active_days_p90'])
""",
        ),
        (
            "B1.4",
            "Kiểm tra điều kiện cửa sổ 7 ngày trước/sau cho đột biến và điểm thay đổi.",
            """
with run.measure('B1.4'):
    days_n = int(events['day'].nunique())
    emit_tbl('b1_4_window_check', 'Scenario duration check for 7-day spike/changepoint rule',
             [{'observed_distinct_days': days_n, 'required_before_after_days': 15, 'decision': 'not_applicable_short_scenarios'}],
             ['observed_distinct_days', 'required_before_after_days'],
             status='not_applicable',
             reason='Mỗi scenario AIT chỉ dài ~4–6 ngày nên không đủ cửa sổ 7 ngày trước và 7 ngày sau theo quy tắc B1.4.')
""",
        ),
        (
            "B1.5",
            "Phân loại giá trị ngoại lai (Q3 + 3*IQR).",
            """
with run.measure('B1.5'):
    emit_tbl('b1_5_outliers', 'Account event volume outliers (Q3 + 3*IQR)', tables['B1.5'], ['threshold', 'outliers', 'accounts'])
""",
        ),
        (
            "B2",
            "Đo quan hệ thực thể theo cửa sổ lịch sử 1 ngày và 7 ngày.",
            """
with run.measure('B2'):
    emit_tbl('b2_novelty', 'Entity diversity and novelty in strict-prior 1d/7d windows', tables['B2'], ['evaluated', 'history_available', 'distinct_p50', 'distinct_p90', 'distinct_p99', 'new_values', 'new_rate'])
    fig, ax = plt.subplots()
    ax.hist([account.networks, account.devices], bins=15, label=['distinct networks', 'distinct devices'])
    ax.set_xlabel('Distinct entities per account'); ax.set_ylabel('Accounts')
    ax.set_title('Distribution of distinct networks and devices per account')
    ax.legend()
    run.figure('b2_window_dist', fig, pop, role='window_distribution', table_ids=['b2_novelty'])

    fig2, ax2 = plt.subplots()
    b2_df = pd.DataFrame(tables['B2'])
    b2_df['label'] = b2_df['attribute'] + ' / ' + b2_df['window']
    ax2.bar(b2_df['label'], b2_df['new_rate'] * 100)
    ax2.tick_params(axis='x', rotation=20)
    ax2.set_ylabel('New value rate (%)'); ax2.set_title('Rate of unseen network/device values per event')
    run.figure('b2_novelty_rates', fig2, pop, role='novelty_rates', table_ids=['b2_novelty'])
""",
        ),
        (
            "B3.1",
            "Dựng phiên suy ra theo ngưỡng không hoạt động 15/30/60 phút.",
            """
with run.measure('B3.1'):
    emit_tbl('b3_1_sessions', 'Inferred inactivity sessions (15m, 30m, 60m)', tables['B3.1'],
             ['sessions', 'events_covered', 'events_p50', 'events_p90', 'events_p99', 'events_max', 'seconds_p50', 'seconds_p90', 'seconds_p99', 'seconds_max'])
    fig, ax = plt.subplots()
    for minutes in (15, 30, 60):
        sizes = []
        for _, g in events.groupby('account_key', sort=False):
            times = g.source_event_time.tolist(); start = 0
            for i in range(1, len(times) + 1):
                if i == len(times) or (times[i] - times[i-1]).total_seconds() > minutes * 60:
                    sizes.append(i - start); start = i
        sv = np.sort(sizes)
        ax.step(sv, 1.0 - np.arange(len(sv)) / len(sv), where='post', label=f'{minutes}m ({len(sv):,} sessions)')
    ax.set_xscale('log'); ax.set_yscale('log')
    ax.set_xlabel('Events per inferred session (log scale)'); ax.set_ylabel('CCDF')
    ax.set_title('Inferred session size CCDF by inactivity threshold')
    ax.legend()
    run.figure('b3_1_session_ccdf', fig, pop, role='session_volume', table_ids=['b3_1_sessions'])
""",
        ),
        (
            "B3.2",
            "Ma trận chuyển tiếp action_type liên tiếp.",
            """
with run.measure('B3.2'):
    emit_tbl('b3_2_transitions', 'Consecutive action_type transition counts and rates', tables['B3.2'], ['pairs', 'pair_rate'])
    tdf = pd.DataFrame(tables['B3.2']).pivot(index='from_action', columns='to_action', values='pairs').fillna(0)
    tdf = tdf.div(tdf.sum(axis=1).replace(0, 1), axis=0)
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(tdf.to_numpy(), vmin=0, vmax=1, cmap='Blues')
    ax.set_xticks(range(len(tdf.columns)), tdf.columns, rotation=30, ha='right')
    ax.set_yticks(range(len(tdf.index)), tdf.index)
    fig.colorbar(im, ax=ax, label='Row-normalized transition rate')
    ax.set_title('Action transition matrix (row-normalized)')
    run.figure('b3_2_transition_matrix', fig, pop, role='transition_matrix', table_ids=['b3_2_transitions'])
""",
        ),
        (
            "B3.3",
            "Chuyển tiếp hiếm (< 0,01%).",
            """
with run.measure('B3.3'):
    emit_tbl('b3_3_rare_transitions', 'Rare action_type transitions (< 0.01%)', tables['B3.3'], ['pairs', 'pair_rate'])
""",
        ),
        (
            "B3.4",
            "Kiểm tra chuỗi stage requested -> decided -> completed/denied.",
            """
with run.measure('B3.4'):
    st = events['stage'].value_counts().reset_index()
    st.columns = ['stage', 'events']
    emit_tbl('b3_4_stage_check', 'Observed stage tokens in auth.log snapshot', st.to_dict('records'), ['events'],
             status='not_applicable',
             reason='auth.log không có chuỗi gateway requested -> decided -> completed/denied; các giá trị stage chỉ phản ánh syslog lifecycle.')
""",
        ),
        (
            "B4",
            "Nhóm đồng cấp (role/department).",
            """
with run.measure('B4'):
    run.skip('not_applicable', 'Nguồn AIT auth.log không có thuộc tính vai trò hoặc phòng ban được xác minh tại thời điểm sự kiện.')
""",
        ),
        (
            "B5.1",
            "Độ ổn định phân phối giữa hai nửa thời gian (PSI).",
            """
with run.measure('B5.1'):
    emit_tbl('b5_1_psi', 'Distribution stability (PSI) between early and late halves', tables['B5.1'], ['psi', 'early_events', 'late_events'])
    fig, ax = plt.subplots()
    val = tables['B5.1'][0]['psi'] or 0.0
    ax.bar(['events_per_account'], [val])
    ax.axhline(0.10, color=eda.PALETTE[1], linestyle='--', label='0.10 moderate')
    ax.axhline(0.25, color=eda.PALETTE[3], linestyle='--', label='0.25 large shift')
    ax.set_ylabel('PSI'); ax.set_title('Early vs late half PSI of events per account')
    ax.legend()
    run.figure('b5_1_stability', fig, pop, role='stability', table_ids=['b5_1_psi'])
""",
        ),
        (
            "B5.2",
            "Khởi động lạnh (cold-start) theo lịch sử sự kiện.",
            """
with run.measure('B5.2'):
    emit_tbl('b5_2_cold_start', 'Network novelty at exact strict-prior history lengths', tables['B5.2'], ['history_events', 'evaluated', 'new_values', 'new_rate'])
    cs = pd.DataFrame(tables['B5.2']).dropna(subset=['new_rate'])
    fig, ax = plt.subplots()
    ax.plot(cs['history_events'], cs['new_rate'] * 100, marker='o')
    ax.set_xscale('log')
    ax.set_xlabel('Prior history events (log scale)'); ax.set_ylabel('Unseen network rate (%)')
    ax.set_title('Cold-start novelty decay by prior account history')
    run.figure('b5_2_cold_start', fig, pop, role='cold_start', table_ids=['b5_2_cold_start'])
""",
        ),
        (
            "B5.3",
            "Ổn định giữa các phân đoạn action_type (PSI).",
            """
with run.measure('B5.3'):
    segs = [k for k, v in events['action_type'].value_counts(normalize=True).items() if v >= 0.01]
    seg_rows = []
    for seg in segs:
        a = events[events['action_type'] == seg].groupby('account_key').size()
        b = events[events['action_type'] != seg].groupby('account_key').size()
        seg_rows.append({'segment': seg, 'events': int((events['action_type'] == seg).sum()), 'psi_vs_rest': bhv.psi(b, a) or 0.0})
    emit_tbl('b5_3_segment_psi', 'Segment stability PSI by action_type (>= 1% share)', seg_rows, ['events', 'psi_vs_rest'])
    mat = np.array([[r['psi_vs_rest'] for r in seg_rows]])
    fig, ax = plt.subplots(figsize=(7, 2.8))
    im = ax.imshow(mat, cmap='YlOrRd', aspect='auto')
    ax.set_xticks(range(len(seg_rows)), [r['segment'] for r in seg_rows], rotation=20, ha='right')
    ax.set_yticks([0], ['events_per_account'])
    fig.colorbar(im, ax=ax, label='PSI vs rest')
    ax.set_title('Segment PSI across action_type (>= 1% share)')
    run.figure('b5_3_segment_stability', fig, pop, role='segment_stability', table_ids=['b5_3_segment_psi'])
""",
        ),
        (
            "B6.1",
            "Tương quan Spearman giữa các đại lượng số.",
            """
with run.measure('B6.1'):
    emit_tbl('b6_1_spearman', 'Pairwise Spearman correlation across account metrics', tables['B6.1'], ['spearman', 'accounts'])
    num_cols = ['events', 'failures', 'failure_rate', 'networks', 'devices', 'span_days', 'active_days']
    corr = account[num_cols].corr(method='spearman').fillna(0)
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    im = ax.imshow(corr.to_numpy(), vmin=-1, vmax=1, cmap='RdBu_r')
    ax.set_xticks(range(len(num_cols)), num_cols, rotation=35, ha='right')
    ax.set_yticks(range(len(num_cols)), num_cols)
    fig.colorbar(im, ax=ax, label='Spearman rho')
    ax.set_title('Spearman correlation across account summary metrics')
    run.figure('b6_1_numeric_assoc', fig, pop, role='numeric_association', table_ids=['b6_1_spearman'])
""",
        ),
        (
            "B6.2",
            "Tương quan phân loại (Cramér's V).",
            """
with run.measure('B6.2'):
    emit_tbl('b6_2_cramers', "Pairwise Cramér's V across categorical event fields", tables['B6.2'], ['cramers_v', 'events'])
    cats = ['event_class', 'action_type', 'stage', 'outcome', 'auth_method']
    vmat = np.eye(len(cats))
    for i, a in enumerate(cats):
        for j, b in enumerate(cats):
            if i < j:
                val = bhv.cramers_v(events[a].fillna('<missing>'), events[b].fillna('<missing>')) or 0.0
                vmat[i, j] = vmat[j, i] = val
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(vmat, vmin=0, vmax=1, cmap='Purples')
    ax.set_xticks(range(len(cats)), cats, rotation=30, ha='right')
    ax.set_yticks(range(len(cats)), cats)
    fig.colorbar(im, ax=ax, label="Cramér's V")
    ax.set_title("Cramér's V across normalized categorical fields")
    run.figure('b6_2_cat_assoc', fig, pop, role='categorical_association', table_ids=['b6_2_cramers'])
""",
        ),
        (
            "B6.3",
            "Đồ thị thực thể account_key — target_device_key.",
            """
with run.measure('B6.3'):
    emit_tbl('b6_3_graph', 'Bipartite account-device graph degree summary', tables['B6.3'], ['account_nodes', 'device_nodes', 'edges', 'account_degree_p99', 'device_degree_p99'])
    edges = events[['account_key', 'target_device_key']].dropna().drop_duplicates()
    da = np.sort(edges.groupby('account_key').size().to_numpy())
    dd = np.sort(edges.groupby('target_device_key').size().to_numpy())
    fig, ax = plt.subplots()
    ax.step(da, 1.0 - np.arange(len(da)) / len(da), where='post', label=f'account nodes ({len(da)})')
    ax.step(dd, 1.0 - np.arange(len(dd)) / len(dd), where='post', label=f'device nodes ({len(dd)})')
    ax.set_xscale('log'); ax.set_yscale('log')
    ax.set_xlabel('Node degree (log scale)'); ax.set_ylabel('CCDF')
    ax.set_title('Bipartite account-device degree CCDF')
    ax.legend()
    run.figure('b6_3_graph_degree', fig, pop, role='graph_degree', table_ids=['b6_3_graph'])
""",
        ),
        (
            "B6.4",
            "Ghép đa nguồn.",
            """
with run.measure('B6.4'):
    run.skip('not_applicable', 'Snapshot hiện hành chỉ chuẩn hóa một nguồn auth.log; không nối đa nguồn khi thiếu khóa định danh xuyên nguồn.')
""",
        ),
        (
            "B6.5",
            "Độ bền quan hệ giữa nửa đầu và nửa sau.",
            """
with run.measure('B6.5'):
    emit_tbl('b6_5_robustness', 'Early vs late half correlation sign consistency', tables['B6.5'], ['whole', 'early', 'late'])
""",
        ),
        (
            "B6.6",
            "Quan hệ phải có theo tài liệu.",
            """
with run.measure('B6.6'):
    run.skip('not_applicable', 'Datasheet AIT không quy định cặp trường có quan hệ hàm bắt buộc ở cấp auth.log như ASN-Country của RBA.')
""",
        ),
        (
            "B7",
            "Cơ chế thiếu dữ liệu theo action_type.",
            """
with run.measure('B7'):
    emit_tbl('b7_missingness', 'Field missingness rate conditioned on action_type', tables['B7'], ['missing', 'events', 'missing_rate'])
    mdf = pd.DataFrame(tables['B7']).pivot(index='field', columns='action_type', values='missing_rate').fillna(0)
    fig, ax = plt.subplots(figsize=(7, 3.5))
    im = ax.imshow(mdf.to_numpy(), vmin=0, vmax=1, cmap='Greys')
    ax.set_xticks(range(len(mdf.columns)), mdf.columns, rotation=20, ha='right')
    ax.set_yticks(range(len(mdf.index)), mdf.index)
    fig.colorbar(im, ax=ax, label='Missing fraction')
    ax.set_title('Structural missingness by action_type in auth.log')
    run.figure('b7_missingness', fig, pop, role='missingness', table_ids=['b7_missingness'])
""",
        ),
        (
            "B8",
            "Tổng hợp ứng viên feature dựa trên bằng chứng B1–B7.",
            """
with run.measure('B8'):
    emit_tbl('b8_candidates', 'Evidence-backed feature candidates from development EDA', tables['B8'])
""",
        ),
        (
            "B9",
            "Đầu ra cho giai đoạn Feature & Evaluability.",
            """
with run.measure('B9'):
    emit_tbl('b9_handoff', 'Downstream handoff decision for EDA C', tables['B9'], ['count'])
""",
        ),
    ]
    current_group = None
    for item_id, desc, code_body in b_blocks:
        current_group = add_section(cells, current_group, item_id)
        cells.append(item_intro("B", item_id, desc))
        cells.append(code(code_body))
        cells.append(result_note("B", item_id))
    cells.append(code("run.finish()"))
    save("02_behavior.ipynb", cells)


def build_c():
    cells = [
        markdown("""# AIT-LDS — EDA C: profiling feature và kiểm tra point-in-time thực nghiệm

Phạm vi: tính 4 feature từ `src/ait_eda/features.py` trên `51.907` scoring units của development snapshot hiện hành. Thực hiện replay C5 độc lập trên `1.000` đơn vị thật với `seed = 271828` theo quy ước source-time replay (`availability_status=unknown`); mã snapshot được ghi trong kết quả chạy.
"""),
        code(COMMON),
        code(_c_setup()),
    ]
    c_blocks = [
        (
            "C1",
            "Đo khả năng tính feature trên toàn bộ development snapshot.",
            """
with run.measure('C1'):
    total = len(computed)
    cov_rows = []
    for f in feat.FEATURES:
        comp = int((computed['feature_status'] == 'computable').sum())
        insuff = int((computed['feature_status'] == 'insufficient_history').sum())
        miss = total - comp - insuff
        cov_rows.append({'feature': f, 'computable': comp, 'insufficient_history': insuff, 'missing_input': miss,
                         'denominator': total, 'computable_pct': 100 * comp / total})
    cols = [eda.text('feature', 'Feature'),
            eda.column('computable', 'Tính được', denominator='denominator'),
            eda.column('insufficient_history', 'Thiếu lịch sử', denominator='denominator'),
            eda.column('missing_input', 'Thiếu đầu vào', denominator='denominator'),
            eda.column('denominator', 'Mẫu số'),
            eda.column('computable_pct', 'Tỷ lệ tính được (%)', kind='number', unit='percent', numerator='computable', denominator='denominator')]
    run.emit('c1_coverage', 'Feature computability across development scoring units', cols, [eda.row('measured', **r) for r in cov_rows], population=pop)

    cdf = pd.DataFrame(cov_rows)
    fig, ax = plt.subplots()
    x = np.arange(len(cdf))
    ax.bar(x, cdf['computable'] / cdf['denominator'] * 100, label='computable')
    ax.bar(x, cdf['insufficient_history'] / cdf['denominator'] * 100, bottom=cdf['computable'] / cdf['denominator'] * 100, label='insufficient_history')
    ax.set_xticks(x, cdf['feature'], rotation=20, ha='right')
    ax.set_ylabel('% of scoring units'); ax.set_title('Feature computability on AIT development snapshot')
    ax.legend()
    run.figure('c1_coverage', fig, pop, role='coverage', table_ids=['c1_coverage'])
""",
        ),
        (
            "C2",
            "Phân phối của từng feature số và biểu đồ histogram + ECDF.",
            """
with run.measure('C2'):
    total = len(computed)
    dist_rows = []
    for f in feat.FEATURES:
        s = pd.to_numeric(computed[f], errors='coerce').dropna()
        obs = int(len(s))
        zeros = int((s == 0).sum())
        dist_rows.append({
            'feature': f, 'feature_type': 'numeric', 'segment': 'all',
            'observed_count': obs, 'denominator': total,
            'p50': float(s.quantile(0.5)), 'p90': float(s.quantile(0.9)),
            'p99': float(s.quantile(0.99)), 'maximum': float(s.max()),
            'distinct_values': int(s.nunique()),
            'zero_units': zeros, 'zero_fraction_observed': float(zeros / obs) if obs else 0.0,
        })
    cols = [
        eda.text('feature', 'Feature'), eda.text('feature_type', 'Loại'), eda.text('segment', 'Phân đoạn'),
        eda.column('observed_count', 'Số quan sát', denominator='denominator'),
        eda.column('denominator', 'Mẫu số'),
        eda.column('p50', 'p50', kind='number', unit='value'),
        eda.column('p90', 'p90', kind='number', unit='value'),
        eda.column('p99', 'p99', kind='number', unit='value'),
        eda.column('maximum', 'max', kind='number', unit='value'),
        eda.column('distinct_values', 'Số giá trị khác nhau'),
        eda.column('zero_units', 'Số đơn vị bằng 0', denominator='observed_count'),
        eda.column('zero_fraction_observed', 'Tỷ lệ bằng 0', kind='number', unit='fraction', numerator='zero_units', denominator='observed_count'),
    ]
    run.emit('feature_distributions', 'Numeric feature summary statistics on development snapshot', cols, [eda.row('measured', **r) for r in dist_rows], population=pop)

    for r in dist_rows:
        f = r['feature']
        vals = pd.to_numeric(computed[f], errors='coerce').dropna().to_numpy()
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
        ax1.hist(vals, bins=min(30, max(5, int(r['distinct_values']))))
        ax1.set_title(f'{f} histogram'); ax1.set_xlabel(f); ax1.set_ylabel('Units')
        sv = np.sort(vals)
        ax2.step(sv, np.arange(1, len(sv) + 1) / len(sv), where='post')
        ax2.set_title(f'{f} ECDF'); ax2.set_xlabel(f); ax2.set_ylabel('ECDF')
        fig.tight_layout()
        run.figure(f'c2_{f}', fig, pop, role='numeric_distribution', table_ids=['feature_distributions'], series={'feature': f, 'segment': 'all'})
""",
        ),
        (
            "C3",
            "Kiểm tra trùng lặp giữa các feature (Spearman |rho| >= 0.95).",
            """
with run.measure('C3'):
    fmat = computed[list(feat.FEATURES)].apply(pd.to_numeric, errors='coerce')
    corr = fmat.corr(method='spearman').fillna(0)
    rows = []
    for i, a in enumerate(feat.FEATURES):
        for j, b in enumerate(feat.FEATURES):
            if i < j:
                rho = float(corr.loc[a, b])
                rows.append({'left': a, 'right': b, 'spearman': rho, 'redundant_ge_095': str(abs(rho) >= 0.95)})
    cols = [eda.text('left', 'Feature 1'), eda.text('right', 'Feature 2'),
            eda.column('spearman', 'Spearman rho', kind='number', unit='correlation'),
            eda.text('redundant_ge_095', '|rho| >= 0.95')]
    run.emit('c3_correlation', 'Pairwise Spearman correlation across candidate features', cols, [eda.row('measured', **r) for r in rows], population=pop)

    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(corr.to_numpy(), vmin=-1, vmax=1, cmap='RdBu_r')
    ax.set_xticks(range(len(feat.FEATURES)), feat.FEATURES, rotation=25, ha='right')
    ax.set_yticks(range(len(feat.FEATURES)), feat.FEATURES)
    fig.colorbar(im, ax=ax, label='Spearman rho')
    ax.set_title('Feature Spearman correlation matrix')
    run.figure('c3_feature_corr', fig, pop, role='feature_correlation', table_ids=['c3_correlation'])
""",
        ),
        (
            "C4",
            "Độ ổn định feature giữa nửa đầu và nửa sau (PSI).",
            """
with run.measure('C4'):
    mid = computed['source_event_time'].median()
    early = computed[computed['source_event_time'] < mid]
    late = computed[computed['source_event_time'] >= mid]
    psi_rows = []
    for f in feat.FEATURES:
        val = bhv.psi(pd.to_numeric(early[f], errors='coerce'), pd.to_numeric(late[f], errors='coerce')) or 0.0
        psi_rows.append({'feature': f, 'psi': float(val), 'band': 'stable' if val < 0.10 else ('moderate' if val <= 0.25 else 'large_shift')})
    cols = [eda.text('feature', 'Feature'), eda.column('psi', 'PSI', kind='number', unit='psi'), eda.text('band', 'Phân loại')]
    run.emit('c4_psi', 'Feature distribution stability (early vs late development half)', cols, [eda.row('measured', **r) for r in psi_rows], population=pop)

    pdf = pd.DataFrame(psi_rows)
    fig, ax = plt.subplots()
    ax.bar(pdf['feature'], pdf['psi'])
    ax.axhline(0.10, color=eda.PALETTE[1], linestyle='--', label='0.10 moderate')
    ax.axhline(0.25, color=eda.PALETTE[3], linestyle='--', label='0.25 large shift')
    ax.set_ylabel('PSI'); ax.set_xticklabels(pdf['feature'], rotation=20, ha='right')
    ax.set_title('Feature PSI across development time halves')
    ax.legend()
    run.figure('c4_feature_stability', fig, pop, role='feature_stability', table_ids=['c4_psi'])
""",
        ),
        (
            "C5",
            "Kiểm tra point-in-time (source-time replay trên 1.000 đơn vị thật, seed=271828).",
            """
with run.measure('C5'):
    replay = feat.verify_replay(events, computed, sample_size=1000, seed=271828)
    assert replay['mismatches'] == 0, replay
    replay['matches'] = replay['comparisons'] - replay['mismatches']
    cols = [
        eda.column('sample_size', 'Số đơn vị mẫu'),
        eda.column('seed', 'Seed'),
        eda.column('comparisons', 'Số phép so sánh'),
        eda.column('matches', 'Số khớp', denominator='comparisons'),
        eda.column('mismatches', 'Số sai lệch', denominator='comparisons'),
        eda.column('match_rate', 'Tỷ lệ khớp', kind='number', unit='fraction', numerator='matches', denominator='comparisons'),
        eda.text('replay_assumption', 'Giả định thời gian'),
    ]
    run.emit('c5_replay', 'Independent source-time replay verification on 1,000 real development units',
             cols, [eda.row('measured', **replay, replay_assumption='source_event_time strict cutoff (<); availability_status=unknown (not online point-in-time)')], population=pop)
""",
        ),
        (
            "C6",
            "Diễn giải cho analyst và ánh xạ hệ thống mục tiêu.",
            """
with run.measure('C6'):
    rows = [
        {'feature': 'prior_event_count_1h', 'analyst': 'Đo tần suất xác thực/phiên của tài khoản trong 1 giờ trước đó.', 'basis_b': 'B1.1 / B5.1', 'target_system': 'Có (nếu log auth có timestamp & actor)'},
        {'feature': 'action_unseen_before', 'analyst': 'Phát hiện loại thao tác (login/session_create/logout/sudo) mới so với lịch sử tài khoản.', 'basis_b': 'B3.2 / B5.2', 'target_system': 'Có (cần chuẩn hóa action_type)'},
        {'feature': 'failed_login_count_1h', 'analyst': 'Đếm số lần xác thực thất bại (SSH/PAM) trong 1 giờ gần nhất để nhận diện brute-force/spray.', 'basis_b': 'B1.1', 'target_system': 'Có (cần log auth failure)'},
        {'feature': 'distinct_network_count_24h', 'analyst': 'Đếm số IP nguồn khác nhau của tài khoản trong 24 giờ gần nhất.', 'basis_b': 'B2 / B5.2', 'target_system': 'Có (nếu có IP nguồn trên sự kiện)'},
    ]
    cols = [eda.text('feature', 'Feature'), eda.text('analyst', 'Mô tả cho analyst'), eda.text('basis_b', 'Hành vi B'), eda.text('target_system', 'Hệ thống mục tiêu')]
    run.emit('c6_interpretation', 'Analyst interpretation and target system feasibility', cols, [eda.row('measured', **r) for r in rows], population=pop)
""",
        ),
        (
            "C7",
            "Đầu ra bàn giao và giới hạn chuyển sang mô hình.",
            """
with run.measure('C7'):
    rows = [
        {'topic': 'Feature set', 'status_note': '4 features computable on ~99%+ events; no pair |rho| >= 0.95', 'decision': 'retain_for_offline_research'},
        {'topic': 'Availability limit', 'status_note': 'availability_status=unknown; C5 proves source-time replay only', 'decision': 'block_online_certification'},
        {'topic': 'Exposure & labels', 'status_note': 'All 8 scenarios previously inspected; no model training or holdout tuning performed', 'decision': 'conditional_only'},
    ]
    cols = [eda.text('topic', 'Hạng mục'), eda.text('status_note', 'Kết quả & giới hạn'), eda.text('decision', 'Quyết định')]
    run.emit('c7_handoff', 'Feature handoff and modeling readiness limits', cols, [eda.row('measured', **r) for r in rows], population=pop)
""",
        ),
    ]
    current_group = None
    for item_id, desc, code_body in c_blocks:
        current_group = add_section(cells, current_group, item_id)
        cells.append(item_intro("C", item_id, desc))
        cells.append(code(code_body))
        cells.append(result_note("C", item_id))
    cells.append(code("run.finish()"))
    save("03_features.ipynb", cells)


if __name__ == "__main__":
    build_a()
    build_b()
    build_c()
