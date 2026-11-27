"""Team Project #3 제안서 PPT 생성 스크립트 (python-pptx).

사용법 (docs/ 에서):  python report/build_report.py
- 다이어그램: report/diagrams/*.png        (node report/tools/render_diagrams.js 로 재생성)
- 시뮬레이터 화면: report/screenshots/sim_*.png (node sasd/simulator/server.js 실행 후 node report/tools/capture_sim.js)
- 직접 찍어야 하는 화면: report/screenshots/S1.png, S2.png ... 를 넣고 다시 실행하면 자리표시 상자가 이미지로 바뀐다.
- 토큰 표는 실행할 때마다 ~/.claude/projects/ 와 ~/.codex/sessions/ 의 로그를 다시 합산한다.
출력: report/과제3_제안서.pptx
"""
import datetime as dt
import glob
import json
import os
import pathlib

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = pathlib.Path(__file__).resolve().parent
DOCS = HERE.parent
DIAG = HERE / 'diagrams'
SHOT = HERE / 'screenshots'
OUT = HERE / '과제3_제안서.pptx'
CROP = HERE / 'diagrams' / '_crops'

FONT = '맑은 고딕'
INK = RGBColor(0x1D, 0x24, 0x33)
MUTED = RGBColor(0x5B, 0x64, 0x75)
ACCENT = RGBColor(0x1F, 0x6F, 0xEB)
LINE = RGBColor(0xD6, 0xDB, 0xE4)
HEAD_BG = RGBColor(0xEE, 0xF3, 0xFB)
WARN = RGBColor(0xC9, 0x2A, 0x2A)
C_AI = RGBColor(0x1F, 0x6F, 0xEB)
C_HUMAN = RGBColor(0xE0, 0x7A, 0x1F)
C_BOTH = RGBColor(0x2F, 0x9E, 0x44)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5
MISSING = []  # (slide no, text) of [확인 필요] / [팀 의견 필요]


# ---------------------------------------------------------------- helpers
def set_run(run, size=14, bold=False, color=INK, italic=False):
    f = run.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set('typeface', FONT)


def note_missing(text):
    for key in ('[확인 필요', '[팀 의견 필요'):
        start = 0
        while True:
            i = text.find(key, start)
            if i < 0:
                break
            j = text.find(']', i)
            MISSING.append((len(prs.slides), text[i:j + 1]))
            start = j + 1


def add_par(tf, text, size=14, bold=False, color=INK, level=0, bullet=False, space=4, align=None, first=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.level = level
    p.space_after = Pt(space)
    if align:
        p.alignment = align
    prefix = ('• ' if level == 0 else '– ') if bullet else ''
    # **bold** segments and [확인 필요] highlighting
    segs = []
    buf = prefix + text
    while '**' in buf:
        a = buf.index('**')
        b = buf.index('**', a + 2)
        segs.append((buf[:a], False))
        segs.append((buf[a + 2:b], True))
        buf = buf[b + 2:]
    segs.append((buf, False))
    for s, bb in segs:
        if not s:
            continue
        r = p.add_run()
        r.text = s
        is_warn = '[확인 필요' in s or '[팀 의견 필요' in s
        set_run(r, size, bold or bb, WARN if is_warn else color)
    note_missing(text)
    return p


def textbox(slide, x, y, w, h, lines, size=14, bullet=True, color=INK, anchor=MSO_ANCHOR.TOP, fill=None, border=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.08)
    if fill:
        tb.fill.solid()
        tb.fill.fore_color.rgb = fill
    if border:
        tb.line.color.rgb = border
        tb.line.width = Pt(1)
    first = True
    for item in lines:
        if isinstance(item, tuple):
            text, opts = item
        else:
            text, opts = item, {}
        add_par(tf, text, size=opts.get('size', size), bold=opts.get('bold', False), color=opts.get('color', color),
                level=opts.get('level', 0), bullet=opts.get('bullet', bullet), first=first, space=opts.get('space', 4))
        first = False
    return tb


def new_slide(title, subtitle=None, section=None):
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    tb = s.shapes.add_textbox(Inches(0.5), Inches(0.28), Inches(SW - 1.0), Inches(0.7))
    tf = tb.text_frame
    tf.word_wrap = True
    add_par(tf, title, size=26, bold=True, first=True)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.0), Inches(1.2), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    if subtitle:
        textbox(s, 0.5, 1.08, SW - 1.0, 0.45, [subtitle], size=14, bullet=False, color=MUTED)
    foot = s.shapes.add_textbox(Inches(0.5), Inches(7.05), Inches(SW - 1.0), Inches(0.35))
    ft = foot.text_frame
    add_par(ft, (section + '  ·  ' if section else '') + f'{len(prs.slides)}', size=10, color=MUTED, first=True,
            align=PP_ALIGN.RIGHT)
    return s


def image_fit(slide, path, x, y, w, h, align='center'):
    path = pathlib.Path(path)
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    dx = x + (w - dw) / 2 if align == 'center' else x
    dy = y + (h - dh) / 2 if align == 'center' else y
    slide.shapes.add_picture(str(path), Inches(dx), Inches(dy), Inches(dw), Inches(dh))
    return dx, dy, dw, dh


def screenshot_or_placeholder(slide, name, x, y, w, h, desc):
    p = SHOT / f'{name}.png'
    if p.exists():
        return image_fit(slide, p, x, y, w, h)
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0xF6, 0xF8, 0xFA)
    box.line.color.rgb = MUTED
    box.line.dash_style = 4
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_par(tf, f'[스크린샷 {name}]', size=18, bold=True, color=MUTED, first=True, align=PP_ALIGN.CENTER)
    add_par(tf, desc, size=14, color=MUTED, align=PP_ALIGN.CENTER)
    add_par(tf, f'report/screenshots/{name}.png 를 넣고 다시 빌드', size=12, color=MUTED, align=PP_ALIGN.CENTER)
    return None


def table(slide, x, y, w, rows, col_w, size=13, head_size=None, row_h=0.36):
    nr, nc = len(rows), len(rows[0])
    shp = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    tbl = shp.table
    tot = sum(col_w)
    for i, cw in enumerate(col_w):
        tbl.columns[i].width = Emu(int(Inches(w) * cw / tot))
    for r in range(nr):
        tbl.rows[r].height = Inches(row_h)
        for c in range(nc):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            cell.fill.fore_color.rgb = HEAD_BG if r == 0 else RGBColor(0xFF, 0xFF, 0xFF)
            tf = cell.text_frame
            tf.word_wrap = True
            lines = str(rows[r][c]).split('\n')
            for k, line in enumerate(lines):
                add_par(tf, line, size=(head_size or size) if r == 0 else size, bold=(r == 0), first=(k == 0), space=1)
    return shp


def section_slide(title, lines):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    band = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(2.4), Inches(SW), Inches(2.4))
    band.fill.solid()
    band.fill.fore_color.rgb = HEAD_BG
    band.line.fill.background()
    textbox(s, 0.8, 2.6, SW - 1.6, 0.9, [(title, {'size': 34, 'bold': True})], bullet=False)
    textbox(s, 0.8, 3.5, SW - 1.6, 1.3, lines, size=16, bullet=False, color=MUTED)
    return s


def crop(src, name, box):
    CROP.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        w, h = im.size
        out = CROP / f'{name}.png'
        im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h))).save(out)
    return out


def top_part(src, name, frac):
    return crop(src, name, (0, 0, 1, frac))


# ---------------------------------------------------------------- token logs
SASD_START = '2026-11-17T01:26:14Z'   # 사용자가 "어 일단 할 수 있는 곳까지..." 지시 후 SASD 작업 시작 (sasd/ 생성 시각)
REPORT_START = (HERE / '.phase_report_start').read_text().strip() if (HERE / '.phase_report_start').exists() else '2026-11-17T01:48:31Z'


def claude_usage(path, t0=None, t1=None):
    seen, s, n = set(), dict(i=0, o=0, cr=0, cw=0), 0
    models = set()
    for line in open(path, encoding='utf-8'):
        d = json.loads(line)
        m = d.get('message') or {}
        if d.get('type') != 'assistant' or not m.get('usage'):
            continue
        ts = d.get('timestamp', '')
        if (t0 and ts < t0) or (t1 and ts >= t1):
            continue
        if m.get('id') in seen:
            continue
        seen.add(m.get('id'))
        u = m['usage']
        models.add(m.get('model'))
        s['i'] += u.get('input_tokens', 0)
        s['o'] += u.get('output_tokens', 0)
        s['cr'] += u.get('cache_read_input_tokens', 0)
        s['cw'] += u.get('cache_creation_input_tokens', 0)
        n += 1
    return s, n, models


def codex_usage(paths):
    s = dict(i=0, cached=0, o=0, r=0)
    for p in paths:
        tok = None
        for line in open(p, encoding='utf-8'):
            d = json.loads(line)
            pl = d.get('payload', {})
            if pl.get('type') == 'token_count' and pl.get('info'):
                tok = pl['info']['total_token_usage']
        if tok:
            s['i'] += tok['input_tokens']
            s['cached'] += tok['cached_input_tokens']
            s['o'] += tok['output_tokens']
            s['r'] += tok.get('reasoning_output_tokens', 0)
    return s


def fmt(n):
    return f'{n:,}'


home = pathlib.Path.home()
CL_DIR = home / '.claude' / 'projects' / 'C--Users-passi-OneDrive-------docs'
CL_OLD = CL_DIR / 'dd844b1c-e3c3-43ee-8eec-e48080f29106.jsonl'
CL_NOW = CL_DIR / '8b841f44-09a2-4f39-a942-5c6a307b2c07.jsonl'
CX = sorted(glob.glob(str(home / '.codex' / 'sessions' / '2026' / '11' / '*' / '*.jsonl')))
CX_IMPL = [p for p in CX if '2026-11-02T09-3' in p or '2026-11-02T09-4' in p or '2026-11-02T09-5' in p]
CX_SA = [p for p in CX if '2026-11-06T09-43' in p]


# ================================================================ slides
# 0. 표지
s = prs.slides.add_slide(BLANK)
s.background.fill.solid()
s.background.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
band = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.35), Inches(SH))
band.fill.solid()
band.fill.fore_color.rgb = ACCENT
band.line.fill.background()
textbox(s, 1.0, 1.6, 11, 0.6, [('Team Project #3 제안서', {'size': 20, 'color': ACCENT, 'bold': True})], bullet=False)
textbox(s, 1.0, 2.2, 11.5, 1.6, [('AI Coding Agent 기반 SASD-Guided SDD와\nHuman-AI 협업 개발 프로세스 제안', {'size': 36, 'bold': True})], bullet=False)
textbox(s, 1.0, 4.1, 11, 1.8, [
    ('대상 시스템: RVC(Robot Vacuum Cleaner) Controller', {'size': 18}),
    ('12팀 · 김재현 · 함형주 · 이하은  [확인 필요: 과제 #3 팀 구성이 HW6·HW7 표지와 같은지]', {'size': 16, 'color': MUTED}),
    ('2026.11.17', {'size': 16, 'color': MUTED}),
], bullet=False)

# 1. 목차
s = new_slide('목차')
textbox(s, 0.8, 1.5, 6, 5.2, [
    ('1. 작업환경', {'bold': True, 'size': 18}), ('코딩 에이전트 · 요금제 · 모델 · effort · 작업 지시 prompt', {'level': 1, 'bullet': True}),
    ('2. PART 1 — AI Coding Agent로 수행한 SASD-Guided SDD', {'bold': True, 'size': 18}),
    ('SA 산출물 · SD(Structure Chart) · TDD 결과', {'level': 1, 'bullet': True}),
    ('시스템 테스트 대표 시나리오 5개 · 이상 결과와 수정 과정', {'level': 1, 'bullet': True}),
    ('총 token 수', {'level': 1, 'bullet': True}),
], bullet=False, size=16)
textbox(s, 7.0, 1.5, 5.8, 5.2, [
    ('3. PART 2 — 기존 SASD(과제 #1, #2) vs PART 1', {'bold': True, 'size': 18}),
    ('과정 비교표 · 장단점(근거 포함)', {'level': 1, 'bullet': True}),
    ('4. PART 3 — Human-AI Collaborative Solution', {'bold': True, 'size': 18}),
    ('개선 프로세스 전체 그림 · 단계별 역할 표', {'level': 1, 'bullet': True}),
    ('5. 과제 요구사항 체크리스트', {'bold': True, 'size': 18}),
    ('부록: 프롬프트 원문', {'bold': True, 'size': 18}),
], bullet=False, size=16)

# ---------------------------------------------------------------- 1. 작업환경
s = new_slide('1. 작업환경', '세션 로그(~/.claude/projects, ~/.codex/sessions)에 기록된 값 기준', '작업환경')
_, _, m_old = claude_usage(CL_OLD)
_, _, m_now = claude_usage(CL_NOW)
table(s, 0.5, 1.6, 7.6, [
    ['항목', '내용'],
    ['코딩 에이전트', 'Claude Code (VS Code 확장) — PART 1 전체 수행\n(이전 단계 일부: OpenAI Codex CLI)'],
    ['구독 요금제', '[확인 필요: Claude 요금제] / [확인 필요: Codex(ChatGPT) 요금제]'],
    ['LLM 모델', f"Claude Code: {', '.join(sorted(m for m in m_now if m))} (11-17)\n"
                f"  · {', '.join(sorted(m for m in m_old if m))} (11-06)\nCodex: gpt-5.6-luna (11-02), gpt-6.1-sol (11-02 검토, 11-06)"],
    ['effort', 'Claude Code: [확인 필요: 세션 로그에 effort 기록 없음]\nCodex: low (11-02 구현) · high (11-02 검토, 11-06 SA)'],
    ['빌드·테스트 도구', 'GCC 15.2.0 (MSYS2) · CMake + Ninja · GoogleTest · CTest\ngcovr 8.8 · Node.js · Chrome(headless) · Mermaid 11.4.1'],
], [1.6, 6.0], size=13, row_h=0.5)
screenshot_or_placeholder(s, 'S1', 8.4, 1.6, 4.4, 2.5, 'Claude Code에서 /status 또는 /model 실행 화면 (모델·effort 확인)')
screenshot_or_placeholder(s, 'S2', 8.4, 4.3, 4.4, 2.5, 'claude.ai 설정 > 요금제(Plan) 화면')

# prompts by stage
s = new_slide('1. 작업 지시에 사용한 prompt (단계별 원문)', '세션 기록에서 사용자가 보낸 메시지를 그대로 인용. 전문은 부록 참고', '작업환경')
table(s, 0.5, 1.6, 12.3, [
    ['단계', '일시 / 에이전트', '사용자 프롬프트 원문'],
    ['SA', '11-06 Codex', '“RVC controller에 대해 SA를 진행하고자 해. Context Diagram까지 만들어줘”'],
    ['SA (요구 확정)', '11-06 Claude Code', '“전방센서는 interrupt, 좌/우/먼지센서는 periodic하게 들어와, 값은 boolean이야. 좌회전, 우회전이 모두 가능하면\n좌회전 우선으로 해줘 회전/먼지감지 모두 3 tick 동안 진행하게 해줘. Cleaner의 mode는 clean_off, clean_on, clean_up이야.\n후진하고 회전할 때만 clean off야. 이제 DFD level 0까지 만들어줘”'],
    ['SA (스킬 정비)', '11-06 Claude Code', '“각 파일에 있는 SKILL.md에 Inputs에 적을 내용들 전부 조사해서 각 파일에 작성해줘 …” / “오타 있으면 수정해줘”'],
    ['SA L1~SD·구현·\n테스트 (일괄)', '11-17 Claude Code', '“어 일단 할 수 있는 곳까지 최대한 해주고 만약 뭘 추가로 해야한다면 그것도 너가 알아서 하고 나는 최종본만 제공해줘”\n→ 단계별 프롬프트 없이 프로젝트 스킬(.agents/skills)과 AGENTS.md 절차대로 진행'],
    ['수정', '11-02 Codex', '“후진할때는좌우가열릴때까지 / 후진한이후에회전을해야해” (→ REQ-19로 요구사항화)'],
    ['테스트', '11-02 Codex', '“code coverage를 측정하고 / 최소90% 이상으로만들어줘”'],
], [1.6, 1.8, 8.9], size=12, row_h=0.62)
textbox(s, 0.5, 6.35, 12.3, 0.6, ['11-02 Codex 작업(“RVC 시스템을 만들어줘”)은 SASD를 거치지 않은 직접 구현으로, 비교 사례로만 사용했다. 그 결과 파일은 현재 저장소에 남아 있지 않다(README만 존재).'], size=13, bullet=False, color=MUTED)

# ---------------------------------------------------------------- PART 1
section_slide('PART 1', ['AI Coding Agent(Claude Code)로 수행한 SASD-Guided SDD',
                         '산출물 위치: sasd/artifacts/ (SA · SD · Implementation · SystemTest), 코드 sasd/src · include · tests · simulator'])

s = new_slide('PART 1 진행 경과와 산출물', '세션 로그·파일 시각 기준', 'PART 1')
table(s, 0.5, 1.6, 12.3, [
    ['일시', '에이전트', '수행 내용', '결과물'],
    ['11-02', 'Codex', 'SASD 없이 직접 구현 → 후진 로직 수정 → 커버리지 90% → 전체 검토', '파일 삭제됨 (README만 남음)'],
    ['11-06', 'Codex', 'SA 문서 + Context Diagram (초기 SA)', 'RVC_controller_SA.md, *_context.svg'],
    ['11-06', 'Claude Code', '요구 확정(REQ-08~18), DFD L0 초안, 스킬 Inputs 정비', 'RVC_controller_dfd0.mmd, preliminary_requirements.md'],
    ['11-17\n10:26~10:48', 'Claude Code', 'Event List → Context → DFD L0~L3 → FSM → DD → P-Spec → Transform → Structure Chart\n→ TDD(RED/GREEN) → 커버리지 → 웹 시뮬레이터 → 20개 시나리오 실행 → 문서', 'sasd/ 전체 (아래 목록)'],
], [1.5, 1.6, 6.4, 2.8], size=13, row_h=0.55)
textbox(s, 0.5, 4.75, 12.3, 2.2, [
    'SA: event_list · context_diagram · DFD/dfd_level_0~3 · dfd_level_4_fsm · data_dictionary · process_specification',
    'SD: transform_analysis · structure_chart     Implementation: module_traceability · test_report · coverage/',
    'SystemTest: test_scenarios(20) · test_results · requirement_traceability · traces/ST-xx.json     Simulator: simulator/',
    '요구사항: 원문 REQ-01~07 + 11-06 확정 REQ-08~18 + 11-02 사용자 지시 REQ-19 (후진은 좌/우가 열릴 때까지)',
], size=14)

# SA requirements & ambiguities
s = new_slide('SA ① 요구사항 정리와 모호점 보고', 'preliminary_requirements.md — 스킬 규칙: “없는 동작은 만들지 말고 TBD/모호점으로 보고”', 'PART 1 · SA')
table(s, 0.5, 1.6, 6.0, [
    ['ID', '요구사항 (요약)'],
    ['REQ-01~05', '자동 청소·물걸레, 직진, 장애물 회피, 3면 막힘 시 후진, 먼지 시 출력 강화'],
    ['REQ-08', '전방 센서 = interrupt, Boolean'],
    ['REQ-09~11', '좌·우·먼지 센서 = 매 tick periodic, Boolean'],
    ['REQ-12·13', '좌회전 우선 · 회전은 3 tick'],
    ['REQ-14·15', 'Direction 4종 · Cleaner clean_off/on/up'],
    ['REQ-16~18', '먼지 시 clean_up 3 tick · 후진/회전 중만 clean_off'],
    ['REQ-19', '후진은 좌/우가 열릴 때까지 → 열린 쪽 회전'],
], [1.4, 4.6], size=13, row_h=0.5)
table(s, 6.8, 1.6, 6.0, [
    ['보고한 모호점', 'Agent의 해석'],
    ['A-01 물걸레 명령', 'Clean 출력에 포함 (별도 이벤트 없음)'],
    ['A-02 Tick 출처', '외부 Clock 터미네이터로 표현'],
    ['A-03 후방 센서 없음', '미해결 — 시스템 테스트 ST-20에서 확인'],
    ['A-04 회전 완료 후 전방', '같은 tick에 전방 재판정'],
    ['A-05 회피 시작 시 강화', 'clean_off 우선, 타이머 0'],
    ['A-06 강화 중 재감지', '타이머 3으로 재시작'],
    ['A-07 후진 중 먼지', '무시 (clean_off 유지)'],
], [2.6, 3.4], size=13, row_h=0.5)

# Event list
s = new_slide('SA ② Event List', 'sa-event-list 스킬 · artifacts/SA/event_list.md', 'PART 1 · SA')
table(s, 0.5, 1.6, 12.3, [
    ['Input/Output Event', '분류', '설명', '근거'],
    ['Front Sensor Input', '입력 · Control (interrupt)', '전방 장애물 Boolean, 값이 바뀔 때 interrupt', 'REQ-03·04·08'],
    ['Left Sensor Input', '입력 · Data (periodic)', '좌측 장애물 Boolean, 매 tick 샘플', 'REQ-09·12·19'],
    ['Right Sensor Input', '입력 · Data (periodic)', '우측 장애물 Boolean, 매 tick 샘플', 'REQ-10·12·19'],
    ['Dust Sensor Input', '입력 · Data (periodic)', '먼지 감지 Boolean, 매 tick 샘플', 'REQ-05·11·16'],
    ['Tick', '입력 · Temporal', '주기 클럭 — 샘플링, 3-tick 회전·강화 계수', 'REQ-09~11·13·16'],
    ['Direction', '출력', 'Forward / Backward / Turn Left / Turn Right', 'REQ-02~04·12~14·19'],
    ['Clean', '출력', 'clean_off / clean_on / clean_up', 'REQ-01·03·05·15~18'],
], [2.4, 2.6, 5.0, 2.3], size=14, row_h=0.55)
textbox(s, 0.5, 6.25, 12.3, 0.7, ['이 7개 이름이 이후 Context Diagram 화살표, Data Dictionary, C enum, 시뮬레이터 JSON까지 그대로 쓰인다.'], size=14, bullet=False, color=MUTED)


def diagram_slide(title, sub, img, notes, section, img_w=8.6):
    s = new_slide(title, sub, section)
    with Image.open(DIAG / img) as im:
        aspect = im.size[0] / im.size[1]
    if aspect >= 1.9:  # wide diagram: full width, notes underneath in two columns
        image_fit(s, DIAG / img, 0.3, 1.5, SW - 0.6, 4.35)
        half = (len(notes) + 1) // 2
        textbox(s, 0.5, 5.95, 6.1, 1.1, notes[:half], size=14)
        textbox(s, 6.8, 5.95, 6.1, 1.1, notes[half:], size=14)
    else:
        image_fit(s, DIAG / img, 0.4, 1.6, img_w, 5.3)
        textbox(s, 0.6 + img_w, 1.7, SW - 1.0 - img_w, 5.2, notes, size=14)
    return s


diagram_slide('SA ③ System Context Diagram', 'sa-context-diagram · artifacts/SA/context_diagram.md', 'context.png', [
    '시스템 전체 = 프로세스 0 하나', '외부 엔터티 7개: 센서 4 · Clock · Motor · Cleaner',
    '화살표 라벨 = Event List 이름과 정확히 일치 (7/7)', '11-06 초기 SA(Codex)는 센서를 2개 계통·물걸레 구동부로 묶었으나, 확정 요구사항(REQ-08~11, 15)에 맞춰 다시 작성'], 'PART 1 · SA', 7.0)
diagram_slide('SA ④ DFD Level 0', 'sa-dfd Step 2 · dfd_level_0.md', 'dfd0.png', [
    'Context와 같은 경계, 프로세스 0', '점선 = control flow: Front Sensor Input(interrupt), Tick',
    '실선 = data flow', 'Context Diagram과 입출력 7개 일치 확인표 포함'], 'PART 1 · SA', 7.0)
diagram_slide('SA ⑤ DFD Level 1', '프로세스 0 → 1 센서 입력 · 2 주행 제어 · 3 청소 제어', 'dfd1.png', [
    '1 Acquire Sensor Inputs → Obstacle Status, Dust Status', '2 Control Driving → Direction, Driving Mode',
    '3 Control Cleaning → Clean', '저장소 D1 센서 상태 · D2 주행 상태 · D3 강화 상태', 'Level 0 흐름 7개 모두 보존 (balancing 표)'], 'PART 1 · SA', 9.0)
diagram_slide('SA ⑥ DFD Level 2 — 프로세스 1', '1.1 전방 interrupt 래치 · 1.2 좌우 샘플 · 1.3 먼지 샘플 · 1.4 장애물 상태 구성', 'dfd2_p1.png', [
    'interrupt(1.1)와 주기 샘플(1.2·1.3)을 분리', '전방 값은 D1에 보관했다가 tick마다 1.4에서 합침',
    'Obstacle Status = Front + Left + Right (분해 매핑 명시)'], 'PART 1 · SA', 9.0)
diagram_slide('SA ⑦ DFD Level 2 — 프로세스 2', '2.1 회피 옵션 평가 · 2.2 주행 모드 제어(control) · 2.3 회전 타이머 · 2.4 방향 명령', 'dfd2_p2.png', [
    '2.2는 control process(점선 테두리)', 'Turn Start / Turn Complete = control flow', 'D2 = Driving Mode + Turn Timer',
    '2.2를 Level 3에서 다시 분해해 FSM으로'], 'PART 1 · SA', 9.0)
diagram_slide('SA ⑧ DFD Level 2 — 프로세스 3', '3.1 강화 타이머 관리 · 3.2 청소 모드 결정', 'dfd2_p3.png', [
    '3.1: 먼지 + 주행 모드 → Power-Up Active', '3.2: 주행 모드 ≠ Forward → clean_off (REQ-17)', 'Forward + 강화 → clean_up, 아니면 clean_on'], 'PART 1 · SA', 8.4)

diagram_slide('SA ⑨ DFD Level 3 — 프로세스 2.2', '분해가 필요한 2.2 · 3.1만 분해 (나머지 Level 2 프로세스는 primitive)', 'dfd3_p22.png', [
    '2.2.1 Detect Driving Event = data 처리', '2.2.2 Driving Controller = control 처리(점선) → Level 4 FSM',
    'Driving Event(control flow)가 새로 생김', '부모 2.2의 입출력 보존(balancing 표)'], 'PART 1 · SA')
diagram_slide('SA ⑩ DFD Level 3 — 프로세스 3.1', '3-tick 강화의 시작과 감소를 분리 (REQ-16)', 'dfd3_p31.png', [
    '3.1.1 Start Power-Up: Forward 중 먼지 → 타이머 3', '3.1.2 Count Down: Forward가 아니면 0, 아니면 1씩 감소',
    'Power-Up Active → 3.2 Determine Cleaner Mode', '부모 3.1의 입출력 보존'], 'PART 1 · SA')

diagram_slide('SA ⑪ DFD Level 4 — Driving Controller FSM', 'stateDiagram-v2 · dfd_level_4_fsm.md', 'fsm.png', [
    '상태 4개: Forward · TurningLeft · TurningRight · Backward', '전이 라벨 형식: Event [Condition] / Action',
    'T2·T3 좌회전 우선(REQ-12), T5~T7 후진은 좌/우가 열릴 때까지(REQ-19)', 'T10 회전 완료 → 같은 tick에 Forward 규칙 적용(A-04)'], 'PART 1 · SA')
s = new_slide('SA ⑫ FSM 전이표 (T0~T10)', '조건 상호배타·완전성, 모든 상태 도달 가능, 막힌 상태 없음 검증', 'PART 1 · SA')
table(s, 0.5, 1.55, 12.3, [
    ['#', '현재 상태', '조건 (Tick)', '동작', '다음 상태', 'REQ'],
    ['T0', '[*]', 'Initialize', 'Forward, clean_on', 'Forward', '02'],
    ['T1', 'Forward', 'not Front', 'Forward', 'Forward', '02'],
    ['T2', 'Forward', 'Front and not Left', 'Turn Left, Turn Start(타이머 3)', 'TurningLeft', '03·12·13'],
    ['T3', 'Forward', 'Front and Left and not Right', 'Turn Right, Turn Start', 'TurningRight', '03·13'],
    ['T4', 'Forward', 'Front and Left and Right', 'Backward', 'Backward', '04'],
    ['T5', 'Backward', 'Left and Right', 'Backward', 'Backward', '19'],
    ['T6', 'Backward', 'not Left', 'Turn Left, Turn Start', 'TurningLeft', '04·12·19'],
    ['T7', 'Backward', 'Left and not Right', 'Turn Right, Turn Start', 'TurningRight', '04·19'],
    ['T8·T9', 'Turning', 'not TurnComplete', '같은 방향 회전 유지', 'Turning', '13'],
    ['T10', 'Turning', 'TurnComplete', '같은 tick에 T1~T4 적용', 'Forward 또는 다음', '03·13'],
], [0.8, 1.6, 3.0, 3.4, 1.9, 1.6], size=13, row_h=0.46)

s = new_slide('SA ⑬ Data Dictionary', 'sa-data-dictionary — Event List로 초기화 후 DFD 레벨마다 갱신 (갱신 이력 5단계)', 'PART 1 · SA')
table(s, 0.5, 1.6, 8.0, [
    ['데이터', '형식', '출발 → 도착', 'DFD 레벨'],
    ['Obstacle Status', '{front, left, right}', '1.4 → 2.1', '1-2'],
    ['Avoidance Option', '{Front Blocked, Side Option}', '2.1 → 2.2.1', '2-3'],
    ['Driving Event', 'Enum 5종', '2.2.1 → 2.2.2', '3'],
    ['Driving Mode', 'Enum 4종 (FSM 상태)', '2.2.2 → 2.4, 3.x', '1-3'],
    ['Turn Timer / Power-Up Timer', 'Integer 0..3', 'D2 / D3', '2-3'],
    ['D1 · D2 · D3', '센서 · 주행 · 강화 상태 저장소', '—', '1-3'],
], [2.4, 2.5, 1.8, 1.0], size=13, row_h=0.5)
textbox(s, 8.8, 1.6, 4.1, 5.2, [
    ('SD 단계에서 발견한 SA 결함 (Revision R1)', {'bold': True, 'bullet': False}),
    '처음 정의: Avoidance Option = Enum {Path Clear, Turn Left Possible, …}',
    '문제: 후진 중에는 전방이 비어도 좌·우를 봐야 함(REQ-19). 전방이 비면 Path Clear가 되어 좌우 정보가 사라짐',
    '수정: Record {Front Blocked, Side Option}으로 바꾸고 P-Spec 2.1·2.2.1도 함께 수정',
    '검증: 모든 DFD 흐름·저장소 정의 확인, Event List 이름 보존'], size=14)

s = new_slide('SA ⑭ Process Specification', '레벨 0~3의 18개 프로세스 전부 기술 (Level 4 FSM은 P-Spec 없음)', 'PART 1 · SA')
textbox(s, 0.5, 1.6, 4.6, 5.3, [
    'Level 0: 0', 'Level 1: 1, 2, 3', 'Level 2: 1.1~1.4, 2.1~2.4, 3.1, 3.2', 'Level 3: 2.2.1, 2.2.2, 3.1.1, 3.1.2',
    '항목: Process ID · 부모 · 목적 · 입력 · 출력 · 실행 조건 · 처리 논리(의사코드) · 관련 REQ'], size=14)
textbox(s, 5.3, 1.6, 7.5, 2.5, [
    ('2.1 Evaluate Avoidance Option', {'bold': True, 'bullet': False}),
    ('Front Blocked = front', {'bullet': False, 'size': 13}),
    ('IF not left → Left Open (REQ-12)  ELSE IF not right → Right Open', {'bullet': False, 'size': 13}),
    ('ELSE → Both Blocked (REQ-04)', {'bullet': False, 'size': 13}),
], fill=RGBColor(0xF6, 0xF8, 0xFA), border=LINE)
textbox(s, 5.3, 4.3, 7.5, 2.5, [
    ('3.2 Determine Cleaner Mode', {'bold': True, 'bullet': False}),
    ('IF Driving Mode ≠ Forward → clean_off (REQ-17)', {'bullet': False, 'size': 13}),
    ('ELSE IF Power-Up Active → clean_up (REQ-16·18)', {'bullet': False, 'size': 13}),
    ('ELSE → clean_on (REQ-02·18)', {'bullet': False, 'size': 13}),
], fill=RGBColor(0xF6, 0xF8, 0xFA), border=LINE)

# ---------------------------------------------------------------- SD
s = new_slide('SD ① Transform Analysis', 'sd-structured-chart Step 2 · artifacts/SD/transform_analysis.md', 'PART 1 · SD')
REGIONS = [
    ('Afferent Flow (입력)', ['1.1 Latch Front Interrupt', '1.2 Sample Side Sensors', '1.3 Sample Dust Sensor', '1.4 Compose Obstacle Status'], RGBColor(0xE7, 0xF0, 0xFD)),
    ('Central Transformation', ['2.1 Evaluate Avoidance Option', '2.2.1 Detect Driving Event', '2.2.2 Driving Controller (FSM)', '2.3 Manage Turn Timer', '3.1.1 Start Power-Up', '3.1.2 Count Down Power-Up'], RGBColor(0xFF, 0xF3, 0xE0)),
    ('Efferent Flow (출력)', ['2.4 Generate Direction Command', '3.2 Determine Cleaner Mode'], RGBColor(0xE6, 0xF4, 0xEA)),
]
rx = [0.4, 5.0, 9.6]
RW = 3.3
for k, (rname, procs, col) in enumerate(REGIONS):
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(rx[k]), Inches(1.6), Inches(RW), Inches(3.0))
    box.fill.solid()
    box.fill.fore_color.rgb = col
    box.line.color.rgb = LINE
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    add_par(tf, rname, size=15, bold=True, first=True, align=PP_ALIGN.CENTER)
    for pname in procs:
        add_par(tf, pname, size=13, space=2)
for k, lab in enumerate(['Obstacle Status\nDust Status', 'Driving Mode\nPower-Up Active']):
    x0 = rx[k] + RW
    ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x0 + 0.25), Inches(2.75), Inches(0.8), Inches(0.5))
    ar.fill.solid()
    ar.fill.fore_color.rgb = MUTED
    ar.line.fill.background()
    textbox(s, x0 - 0.35, 3.3, 1.55, 0.8, lab.split('\n'), size=11, bullet=False, color=MUTED)
textbox(s, 0.4, 4.75, 12.5, 0.45, ['출력: Direction → Motor, Clean → Cleaner   ·   Mermaid 원본 그림: transform_analysis.md §4'], size=13, bullet=False, color=MUTED)
textbox(s, 0.4, 5.25, 12.5, 1.7, [
    '입력 영역은 판단 없이 센서 값만 변환', '모든 판단 규칙(REQ-03·04·12·13·16·19)은 중앙 변환에 모임',
    '출력 영역은 결정을 명령 enum으로만 바꿈', 'Front interrupt는 입력 쪽에서 D1에 저장 · Tick이 전체 흐름을 1회 구동'], size=14)

sc = DIAG / 'structure_chart.png'
s = new_slide('SD ② Structure Chart — 전체', 'Main = C main() · 화살표 = 모듈 호출 · ↓ 전달 / ↑ 반환 · ● 제어 · ◇ 조건 호출 · ↻ 반복 호출', 'PART 1 · SD')
image_fit(s, sc, 0.3, 1.55, 12.7, 5.4)
s = new_slide('SD ③ Structure Chart — 확대 1 (Main · 입력 · Controller)', '전체 그림의 왼쪽 절반', 'PART 1 · SD')
image_fit(s, crop(sc, 'sc_left', (0, 0, 0.68, 0.72)), 0.3, 1.55, 8.9, 5.4)
textbox(s, 9.0, 1.7, 3.9, 5.2, ['Main이 tick마다 Controller를 반복 호출(↻)', 'Front interrupt가 오면 Handle Front Interrupt를 조건 호출(◇) → Latch', 'Controller가 입력 → 판단 → 출력 순서로 하위 모듈 호출'], size=14)
s = new_slide('SD ④ Structure Chart — 확대 2 (주행 판단 · 출력)', '전체 그림의 오른쪽 부분', 'PART 1 · SD')
image_fit(s, crop(sc, 'sc_right', (0.36, 0.28, 1.0, 1.0)), 0.4, 1.55, 8.6, 5.4)
textbox(s, 9.2, 1.7, 3.7, 5.2, ['Update Driving Mode가 Detect Event → FSM → Turn Timer(라이브러리) 호출', 'Turn Start일 때만 타이머 시작(◇)', 'Power-Up Active는 제어 couple(●)로 Cleaner 모드 결정에 전달'], size=14)

s = new_slide('SD ⑤ 모듈별 설명과 SA 추적', 'structure_chart.md §4~6 · module_traceability.md (구현과 1:1)', 'PART 1 · SD')
table(s, 0.5, 1.55, 12.3, [
    ['모듈', 'C 함수 (파일)', '책임', 'SA 프로세스'],
    ['Main', 'main() (main.c)', '초기화, interrupt 전달, tick마다 Controller 호출, 출력', '0'],
    ['Controller', 'rvc_controller_tick()', '한 tick을 입력 → 판단 → 출력 순서로 조율, 상태 스냅샷 기록', '0'],
    ['Latch Front Interrupt', 'sensor_latch_front()', '전방 interrupt 값을 D1에 저장', '1.1'],
    ['Acquire Sensor Inputs', 'sensor_sample()', '좌·우·먼지 샘플, Obstacle Status 구성', '1.2~1.4'],
    ['Evaluate Avoidance Option', 'avoidance_evaluate()', '전방 막힘 + 열린 쪽(좌 우선) 판정', '2.1'],
    ['Update Driving Mode', 'driving_update()', 'D2를 숨기고 한 tick의 주행 제어 수행', '2.2'],
    ['Detect Driving Event / FSM', 'driving_detect_event() / driving_fsm_step()', '이벤트 생성 / FSM 전이 T1~T10', '2.2.1 / 2.2.2'],
    ['Turn Timer (라이브러리)', 'turn_timer_*()', '3-tick 회전 카운터', '2.3'],
    ['Update Power-Up', 'powerup_update()', 'D3를 숨기고 3-tick 강화 시작·감소', '3.1.x'],
    ['Direction / Cleaner Mode', 'output_direction() / output_clean()', '모드 → 명령 enum 변환', '2.4 / 3.2'],
], [2.6, 3.3, 5.1, 1.3], size=12, row_h=0.43)

# TDD
s = new_slide('TDD 결과 — Red → Green → Refactor', 'impl-c-implementation + impl-tdd-development · artifacts/Implementation/', 'PART 1 · 구현')
table(s, 0.5, 1.6, 7.3, [
    ['단계', '한 일', '실행 결과'],
    ['RED', '헤더 + GoogleTest 39개 먼저 작성,\nC 함수는 빈 스텁', '35/39 실패 (SEGFAULT 포함)\nctest_red.log'],
    ['GREEN', 'P-Spec·FSM대로 7개 C 모듈 구현', '39/39 통과\nctest_green.log'],
    ['REFACTOR', '커버리지 측정: 분기 98.8% (79/80)\n미실행 분기 driving_controller.c:97 → 테스트 추가', '40/40 통과\n분기 100%'],
], [1.3, 3.6, 2.4], size=13, row_h=0.8)
table(s, 8.1, 1.6, 4.7, [
    ['지표', '값'],
    ['단위 테스트', '40개 / 10 suite, 전부 통과'],
    ['라인 커버리지', '100% (181/181)'],
    ['분기 커버리지', '100% (80/80)'],
    ['함수 커버리지', '100% (21/21)'],
    ['측정 대상', 'src/ (main.c 제외)'],
], [1.8, 2.9], size=14, row_h=0.5)
textbox(s, 0.5, 5.2, 12.3, 1.7, [
    '테스트 이름에 REQ ID와 FSM 전이 번호를 붙여 추적 (예: REQ04_REQ19_BackwardUntilSideOpensThenTurn, T6_T7_BackwardToTurning)',
    '컴파일: C11 · -Wall -Wextra -Wpedantic 경고 0건 · NULL 포인터 검사(src/AGENTS.md 규칙)',
    'main.c(시뮬레이터 입출력 드라이버)는 단위 커버리지에서 빼고 시스템 테스트 20개 시나리오로 실행'], size=14)

# simulator overview
s = new_slide('시스템 테스트 — 웹 시뮬레이터와 시나리오 20개', 'systemtesting-simulator · sasd/simulator (Node 백엔드가 C 컨트롤러 rvc_main.exe를 실행)', 'PART 1 · 시스템 테스트')
textbox(s, 0.5, 1.6, 5.6, 5.3, [
    '10×10 그리드, 기본 시작 (4,4), 최대 100 tick', '브라우저 = 맵·센서 계산·표시만, 판단은 실제 C 코드',
    '전방 센서 값이 바뀔 때만 interrupt(F 명령) 전달',
    'Start · Pause · Step · Step Back(기록 열람) · Reset · Restart · 속도', 'State Inspector: 상태·이벤트·센서·출력·타이머 전부 표시',
    '맵 편집 · 사용자 시나리오 저장 · PASS/FAIL/INCONCLUSIVE 기록 · trace 내보내기',
    '시나리오마다 필수 기능 3개 이상, REQ 추적'], size=14)
rows = [['ID', '시나리오', 'ID', '시나리오']]
names = json.loads((DOCS / 'sasd' / 'artifacts' / 'SystemTest' / 'scenarios.json').read_text(encoding='utf-8'))['scenarios']
for i in range(10):
    a, b = names[i], names[i + 10]
    rows.append([a['id'], a['name'], b['id'], b['name']])
table(s, 6.3, 1.6, 6.6, rows, [0.8, 2.5, 0.8, 2.5], size=11, row_h=0.47)

# representative scenarios
REP = [
    ('ST-02', '전방 장애물 · 양쪽 열림 → 좌회전 우선', '시작 (4,7) 북향, 장애물 (4,3), 먼지 없음, 15 tick',
     '(4,4)에서 전방 interrupt=1, 좌=0, 우=0', '청소 중단(clean_off) 후 3 tick 좌회전, 이후 서쪽으로 clean_on 전진 (REQ-03·08·12·13·17)',
     'tick 4에 interrupt 수신 → TurningLeft, Turn Left 3 tick(t4~6) 동안 clean_off, t7부터 서쪽 전진 clean_on. 충돌 0', 'tick 5 (회전 2/3)'),
    ('ST-03', '전방·좌측 막힘 → 우회전', '시작 (4,7) 북향, 장애물 (4,3)·(3,4), 15 tick',
     '(4,4)에서 전방=1, 좌=1, 우=0', '3 tick 우회전 후 동쪽 전진 (REQ-03·09·10·13)',
     'Avoidance = Right Open → Turn Right t4~6, t7~11 동쪽 전진. 충돌 0', 'tick 5'),
    ('ST-04', '막다른 길 → 좌측이 열릴 때까지 후진', '시작 (4,8) 북향, (4,2) 앞막힘 + 좌우 벽 (3·5, 3~5), 25 tick',
     '(4,3)에서 전방=1, 좌=1, 우=1', '후진(clean_off) → (4,6)에서 양쪽 열림 → 좌회전 (REQ-04·12·19)',
     'Backward t6~8로 (4,6)까지 이동, 이 동안 전방=0이어도 좌우를 판단. t9~11 좌회전 후 전진. 충돌 0', 'tick 8 (후진 3번째)'),
    ('ST-05', '경로 위 먼지 → 3 tick clean_up', '시작 (4,8) 북향, 먼지 (4,6), 12 tick',
     '(4,6)에서 먼지 센서=1', '전진하면서 정확히 3 tick clean_up 후 clean_on (REQ-05·11·16·18)',
     't3~t5 clean_up(3 tick), t6부터 clean_on. 먼지 1개 제거', 'tick 4 (강화 2/3)'),
    ('ST-11', '장애물 밀집 지역 (수정본 v2)', '시작 (4,4) 북향, 장애물 8개(경로 위), 먼지 3개, 100 tick',
     '좌회전·우회전·먼지가 섞인 입력', '모든 장애물 회피, 먼지 강화, 충돌 없음',
     '(4,2)·(2,2) 좌회전, (2,5)에서 좌측 막혀 우회전, t7·t13 clean_up, 100 tick 동안 충돌 0', 'tick 15 (우회전 직후)'),
]
GRID_BOX = (0, 0.05, 0.445, 0.66)  # 시나리오 선택줄 + Tick + 10x10 그리드
for sid, title, pre, inp, exp, act, when in REP:
    s = new_slide(f'시스템 테스트 {sid} — {title}', f'시뮬레이터 화면: {when} · 판정은 Agent 제안값, 사람 판정은 Pending', 'PART 1 · 시스템 테스트')
    src = SHOT / f'sim_{sid}.png'
    if src.exists():
        image_fit(s, crop(src, f'sim_{sid}_grid', GRID_BOX), 0.3, 1.5, 5.6, 5.45)
    else:
        screenshot_or_placeholder(s, f'sim_{sid}', 0.3, 1.5, 5.6, 5.45, '시뮬레이터 화면')
    textbox(s, 6.2, 1.55, 6.7, 5.4, [
        ('사전조건', {'bold': True, 'bullet': False, 'color': ACCENT}), (pre, {'bullet': False}),
        ('입력', {'bold': True, 'bullet': False, 'color': ACCENT}), (inp, {'bullet': False}),
        ('기대 결과', {'bold': True, 'bullet': False, 'color': ACCENT}), (exp, {'bullet': False}),
        ('실제 결과 (trace)', {'bold': True, 'bullet': False, 'color': ACCENT}), (act, {'bullet': False}),
        ('판정: PASS (Agent 제안) · 사람 판정 [확인 필요: 팀 확인 후 시뮬레이터에서 저장]', {'bullet': False, 'size': 13}),
    ], size=14)

# anomaly slides
s = new_slide('이상 결과 ① ST-11 — 시나리오가 검증하지 못함', '수정 전(v1, tick 60) / 수정 후(v2, tick 15)', 'PART 1 · 수정')
if (SHOT / 'sim_ST-11v1.png').exists():
    image_fit(s, crop(SHOT / 'sim_ST-11v1.png', 'st11v1_grid', GRID_BOX), 0.3, 1.55, 4.0, 4.3)
    image_fit(s, crop(SHOT / 'sim_ST-11.png', 'st11v2_grid', GRID_BOX), 4.4, 1.55, 4.0, 4.3)
textbox(s, 0.3, 5.9, 8.1, 1.0, ['v1: 장애물 8개가 모두 벽 따라가기 경로 밖 → 회피 0회 (빈 방 ST-10과 trace 동일)', 'v2: 장애물을 경로 위로 옮김 → 좌회전 2회·우회전 1회·강화 2회'], size=13)
textbox(s, 8.6, 1.55, 4.3, 5.4, [
    ('수정 지시 (원문)', {'bold': True, 'bullet': False, 'color': ACCENT}),
    ('“만약 뭘 추가로 해야한다면 그것도 너가 알아서 하고” — 개별 수정 지시 없음, Agent가 trace를 대조하다 발견', {'bullet': False, 'size': 13}),
    ('원인', {'bold': True, 'bullet': False, 'color': ACCENT}), ('시나리오 설계 결함 (Agent가 만든 맵)', {'bullet': False}),
    ('변경한 파일', {'bold': True, 'bullet': False, 'color': ACCENT}), ('simulator/public/scenarios.js (ST-11 맵)\ntraces_v1/에 수정 전 trace 보존', {'bullet': False}),
    ('재테스트', {'bold': True, 'bullet': False, 'color': ACCENT}), ('100 tick, 충돌 0, 의도한 기능 3개 이상 실제 발생 확인', {'bullet': False}),
], size=14)

s = new_slide('이상 결과 ② ST-14 — 확인하려던 규칙이 실행되지 않음', '수정 전(v1, tick 7) / 수정 후(v2, tick 6)', 'PART 1 · 수정')
if (SHOT / 'sim_ST-14v1.png').exists():
    image_fit(s, crop(SHOT / 'sim_ST-14v1.png', 'st14v1', GRID_BOX), 0.3, 1.55, 4.1, 4.3)
    image_fit(s, crop(SHOT / 'sim_ST-14.png', 'st14v2', GRID_BOX), 4.45, 1.55, 4.1, 4.3)
textbox(s, 0.3, 5.9, 8.2, 1.0, ['v1: 먼지가 전진할 때 이미 청소됨 → 후진 중 먼지 규칙(A-07)이 실행되지 않음', 'v2: 먼지를 막다른 칸 (4,3)으로 → 후진 중 먼지=1, clean_off 유지, 먼지 남음'], size=13)
textbox(s, 8.6, 1.55, 4.3, 5.4, [
    ('수정 지시 (원문)', {'bold': True, 'bullet': False, 'color': ACCENT}), ('ST-11과 같음 (위임 지시)', {'bullet': False}),
    ('원인', {'bold': True, 'bullet': False, 'color': ACCENT}), ('시나리오 설계 결함', {'bullet': False}),
    ('변경한 파일', {'bold': True, 'bullet': False, 'color': ACCENT}), ('simulator/public/scenarios.js (ST-14 먼지 위치·기대 결과)', {'bullet': False}),
    ('재테스트', {'bold': True, 'bullet': False, 'color': ACCENT}), ('t6: Backward + 먼지 센서 1 → clean_off, 먼지 미제거 확인', {'bullet': False}),
], size=14)

s = new_slide('이상 결과 ③ ST-20 · ST-10 — 고치지 않고 보고한 것', '요구사항에 없는 동작을 만들어야 고칠 수 있어서 Agent가 수정하지 않음', 'PART 1 · 수정')
if (SHOT / 'sim_ST-20.png').exists():
    image_fit(s, crop(SHOT / 'sim_ST-20.png', 'st20', GRID_BOX), 0.3, 1.55, 4.0, 4.0)
if (SHOT / 'sim_ST-10.png').exists():
    image_fit(s, crop(SHOT / 'sim_ST-10.png', 'st10', GRID_BOX), 4.4, 1.55, 4.0, 4.0)
textbox(s, 0.3, 5.65, 8.1, 1.3, ['ST-20 (사방 막힘): 20 tick 내내 Backward + clean_off, 실제로는 움직이지 못함(막힌 이동 20회)', 'ST-10 (빈 방): 벽을 따라 외곽만 반복 → 100 tick 동안 안쪽 칸 청소 안 됨'], size=13)
textbox(s, 8.6, 1.55, 4.3, 5.4, [
    ('원인', {'bold': True, 'bullet': False, 'color': ACCENT}),
    ('ST-20: 후방 센서·후진 한계 규칙 없음 (A-03)', {'bullet': False}),
    ('ST-10: REQ-02·03·12가 결정적인 벽 따라가기 패턴을 만듦', {'bullet': False}),
    ('조치', {'bold': True, 'bullet': False, 'color': ACCENT}),
    ('판정 INCONCLUSIVE(ST-20) 제안, 요구사항 질문으로 보고', {'bullet': False}),
    ('사람 결정 필요', {'bold': True, 'bullet': False, 'color': ACCENT}),
    ('후진 상한·후방 센서 추가 여부, 청소 커버리지 요구 여부 [팀 의견 필요]', {'bullet': False}),
    ('참고: HW7(사람)도 TC-18에서 “후진 100회, 후진 상한 부재”를 같은 한계로 기록', {'bullet': False, 'size': 13}),
], size=14)

s = new_slide('수정 사례 ④ SA ↔ SD 불일치 · ⑤ 사용자 지시 수정(11-02)', 'Agent가 찾아 고친 설계 결함과, 사람이 지시한 동작 수정', 'PART 1 · 수정')
textbox(s, 0.5, 1.6, 6.0, 5.3, [
    ('④ Avoidance Option 정의 결함 (11-17)', {'bold': True, 'bullet': False, 'color': ACCENT}),
    ('지시: 별도 지시 없음 (위임 지시 범위)', {'bullet': False}),
    ('원인: 후진 중에는 전방이 비어도 좌우를 판단해야 하는데(REQ-19), 단일 Enum으로는 그 정보가 사라짐 — SD 인터페이스를 정의하다 발견', {'bullet': False}),
    ('변경 파일: data_dictionary.md(R1 이력), process_specification.md(2.1, 2.2.1)', {'bullet': False}),
    ('재테스트: DetectEvent.REQ19_BackwardUsesSidesEvenIfFrontClear 통과, ST-04·08·13 시스템 테스트에서 후진→회전 확인', {'bullet': False}),
], size=14)
textbox(s, 6.8, 1.6, 6.1, 5.3, [
    ('⑤ 후진 로직 수정 (11-02, Codex, SASD 이전)', {'bold': True, 'bullet': False, 'color': ACCENT}),
    ('지시 원문: “후진할때는좌우가열릴때까지 / 후진한이후에회전을해야해”', {'bullet': False}),
    ('원인(Agent 분석): 3면이 막히면 한 번만 후진하고 바로 회전하던 로직', {'bullet': False}),
    ('변경 파일: include/rvc.h · src/rvc.c (reverse_pending 상태) · tests/test_rvc.cpp · web/app.js', {'bullet': False}),
    ('재테스트: 그 세션에서는 cmake가 없어 빌드 못 함 → 이후 검토 세션에서 웹 테스트 22개 통과, 커버리지 100%라고 보고(로그 기준). 파일은 현재 남아 있지 않음', {'bullet': False}),
    ('이 지시를 PART 1에서는 REQ-19로 요구사항에 반영', {'bullet': False}),
], size=14)

# tokens
s = new_slide('총 token 수', '세션 로그 usage 필드 합산 (빌드 시점 기준, 같은 메시지 id 중복 제거)', 'PART 1 · Token')
rows = [['구분', '세션 / 기간', 'input', 'output', 'cache read', 'cache write']]
tot = dict(i=0, o=0, cr=0, cw=0)


def add_cl(label, period, path, t0=None, t1=None, count=True):
    if not path.exists():
        rows.append([label, period, '[로그 없음]', '', '', ''])
        return
    u, n, _ = claude_usage(path, t0, t1)
    rows.append([label, period, fmt(u['i']), fmt(u['o']), fmt(u['cr']), fmt(u['cw'])])
    if count:
        for k in tot:
            tot[k] += u[k]
    return u


add_cl('SASD 작업 (Claude)', '11-06 dd844b1c (DFD L0·스킬·요구 확정)', CL_OLD)
add_cl('SASD 작업 (Claude)', '11-17 8b841f44 · 10:26~10:48 (SA L1~시스템테스트)', CL_NOW, SASD_START, REPORT_START)
rows.append(['SASD 작업 합계 (Claude)', '', fmt(tot['i']), fmt(tot['o']), fmt(tot['cr']), fmt(tot['cw'])])
add_cl('보고서 작성 (구분)', '11-17 8b841f44 · 조사·계획 (10:20~10:26)', CL_NOW, None, SASD_START, False)
add_cl('보고서 작성 (구분)', f'11-17 8b841f44 · 보고서 ({REPORT_START[11:16]} UTC~빌드 시점)', CL_NOW, REPORT_START, None, False)
table(s, 0.5, 1.6, 12.3, rows, [2.6, 4.5, 1.2, 1.2, 1.5, 1.3], size=12, row_h=0.45)
cx_sa, cx_impl = codex_usage(CX_SA), codex_usage(CX_IMPL)
table(s, 0.5, 4.95, 12.3, [
    ['Codex 세션 (참고)', 'input (cached 포함)', 'cached input', 'output', 'reasoning output'],
    ['11-06 SA·Context Diagram (1개)', fmt(cx_sa['i']), fmt(cx_sa['cached']), fmt(cx_sa['o']), fmt(cx_sa['r'])],
    ['11-02 SASD 없는 직접 구현 (7개)', fmt(cx_impl['i']), fmt(cx_impl['cached']), fmt(cx_impl['o']), fmt(cx_impl['r'])],
], [4.0, 2.2, 2.0, 2.0, 2.1], size=12, row_h=0.42)
textbox(s, 0.5, 6.45, 12.3, 0.5, ['Claude 시간 구분 경계: SASD 시작 2026-11-17T01:26:14Z(sasd/ 생성), 보고서 시작 ' + REPORT_START + ' (report/.phase_report_start). 시각은 UTC, 본문 시각은 KST.'], size=11, bullet=False, color=MUTED)

# ---------------------------------------------------------------- PART 2
section_slide('PART 2', ['기존 SASD(과제 #1 HW6 · 과제 #2 HW7, 사람이 직접 수행) vs PART 1(AI Agent)',
                         '근거: HW6 최종 pptx/pdf, HW7 제출 zip(01_SD_및_시스템테스트.pdf), PART 1 산출물·로그'])
s = new_slide('PART 2 ① 과정 비교표', None, 'PART 2')
table(s, 0.4, 1.3, 12.5, [
    ['비교 항목', '사람 SASD (HW6 · HW7)', 'AI Agent SASD (PART 1)'],
    ['소요 시간', 'HW6 pptx 09-11 → 최종 09-16 (약 6일), HW7 명세 v1.15(10-07) → 시험 10-11 → 문서 10-12\n[팀 의견 필요: 실제 투입 시간]', 'SA L1 ~ 시스템 테스트 문서: 약 22분 (11-17 10:26~10:48 로그)\n+ 11-06 초기 SA·요구 확정 세션'],
    ['산출물 일관성', 'HW6 FSM은 “5 s”·Stop 상태, DD는 “1 Tick = 5 sec” 표기 혼재\nHW7: 원본 구조도의 Backward(Enable/Disable)를 문서에서 Trigger로 보완, 원본 PPT는 그대로', 'Event List 이름이 DD·C enum·시뮬레이터 JSON까지 동일\n단 SD 중 SA 정의 결함(R1) 발견 → Agent가 사람 검토 없이 SA 수정'],
    ['오류 발견·수정', '팀 리뷰 + 재작성: HW6 pptx 여러 버전(09-14), 명세 15차 개정', '실행 기반: RED 로그, 커버리지 미실행 분기, trace 대조로 시나리오 결함 2건 발견 후 재테스트'],
    ['요구사항 추적성', 'HW7: UC-01~26 ↔ 시나리오 26/26, FR·DR 번호 사용', 'REQ-01~19 ↔ 이벤트·DD·P-Spec·FSM 전이·테스트명·시나리오 표'],
    ['테스트', 'Unity 8 + pytest 68, TC-01~24(395 tick), 라인 커버리지 미측정, CSV 하네스, Interrupt 미등록', 'GoogleTest 40, 라인·분기 100%, 웹 시뮬레이터 20 시나리오(실제 C 실행)'],
    ['사람이 개입한 지점', '전 단계 (분석·작도·구현·판정)', '요구 확정(11-06), 후진 규칙(11-02), 전체 위임(11-17)\n단계별 승인 게이트 미실시, 시스템 테스트 판정 Pending'],
], [1.8, 5.5, 5.2], size=12, row_h=0.78)

s = new_slide('PART 2 ② 사람이 한 SASD — 장점 3 / 단점 3', '각 항목 끝 [ ] = 근거 산출물', 'PART 2')
textbox(s, 0.5, 1.5, 6.1, 5.4, [
    ('장점', {'bold': True, 'bullet': False, 'color': C_BOTH, 'size': 18}),
    ('H+1 해석을 팀이 합의해 규칙으로 명시 — “Right Priority로 비결정성 제거”처럼 이유를 남김 [HW6 DD] [팀 의견 필요: 합의 과정 체감]', {}),
    ('H+2 기대값을 구현과 독립적으로 도출 — “C 프로그램 실행 결과를 정답으로 재사용하지 않는다”, 3-tick 입력열 4,096개 검사 [HW7 p.5·8]', {}),
    ('H+3 한계를 스스로 문서화 — 후진 상한 부재·Interrupt 미등록·커버리지 미측정을 명시 [HW7 p.8·9]', {}),
], size=14)
textbox(s, 6.8, 1.5, 6.1, 5.4, [
    ('단점', {'bold': True, 'bullet': False, 'color': WARN, 'size': 18}),
    ('H-1 시간·반복 비용 — 약 6일, pptx 여러 판, 명세 v1.15까지 개정 [HW6·HW7 파일 날짜] [팀 의견 필요: 실제 시간]', {}),
    ('H-2 산출물 간 불일치가 남음 — FSM “5 s” vs P-Spec “1 Tick”, 구조도 원본과 코드의 Backward 신호 불일치 [HW6 slide 2·6, HW7 p.2]', {}),
    ('H-3 요구 대비 구현 차이가 늦게 드러남 — 전방 interrupt를 등록하지 않음, 코드 커버리지 미측정 [HW7 p.8·9]', {}),
], size=14)

s = new_slide('PART 2 ③ AI Agent SASD — 장점 3 / 단점 3', '각 항목 끝 [ ] = 근거 산출물·테스트 결과', 'PART 2')
textbox(s, 0.5, 1.5, 6.1, 5.4, [
    ('장점', {'bold': True, 'bullet': False, 'color': C_BOTH, 'size': 18}),
    ('A+1 속도 — SA L1부터 시스템 테스트 문서까지 약 22분 [세션 로그 01:26~01:48Z]', {}),
    ('A+2 이름·추적의 일관성 — 이벤트 이름이 코드 enum·JSON까지 동일, REQ ↔ 테스트명 ↔ 시나리오 표 자동 생성 [requirement_traceability.md]', {}),
    ('A+3 실행으로 검증 — RED 35건 실패 확인, 미실행 분기 1개를 찾아 테스트 추가(분기 100%), trace 대조로 시나리오 결함 2건 발견 [test_report.md, test_results.md AN-1·2]', {}),
], size=14)
textbox(s, 6.8, 1.5, 6.1, 5.4, [
    ('단점', {'bold': True, 'bullet': False, 'color': WARN, 'size': 18}),
    ('A-1 해석을 스스로 확정 — A-04~A-07을 Agent가 정하고 SA 정의도 직접 수정(R1), 승인 게이트 없이 진행 [data_dictionary.md, sasd/README.md]', {}),
    ('A-2 오라클을 스스로 만듦 — 시나리오·기대값·판정 모두 Agent 작성. ST-11 v1은 “장애물 회피 검증”이라 적고 실제로는 회피 0회 [test_results.md AN-1]', {}),
    ('A-3 결과물·맥락 관리 — 11-02 구현 파일 소실, 11-06 DFD L0 SVG 중단, Codex·Claude로 산출물 분산 [저장소 상태, 세션 로그] [팀 의견 필요: 비용 체감]', {}),
], size=14)

# ---------------------------------------------------------------- PART 3
section_slide('PART 3', ['Human-AI Agent Collaborative Solution 제안', '원칙: 결정과 판정은 사람, 생성·일관성 검사·실행 검증은 AI, 오라클과 해석은 같이'])
s = new_slide('PART 3 ① 개선된 개발 프로세스 전체 그림', '화살표 = 진행 순서, ◆ = 사람 승인 게이트 (AGENTS.md의 “human approval”을 실제 게이트로)', 'PART 3')
STAGES = [
    ('1 요구사항 확정', 'H'), ('2 모호점 목록·해석안', 'AI'), ('3 해석 결정', 'H'), ('4 SA 생성\n(Event~P-Spec)', 'AI'), ('5 FSM 규칙 검토', 'B'),
    ('6 SD 생성·추적 검사', 'AI'), ('7 시험 오라클 설계', 'B'), ('8 TDD 구현·커버리지', 'AI'), ('9 시스템 테스트 실행\n·기능 발생 검사', 'AI'), ('10 PASS/FAIL 판정\n·변경 승인', 'H'),
]
COL = {'H': C_HUMAN, 'AI': C_AI, 'B': C_BOTH}
LBL = {'H': '사람', 'AI': 'AI', 'B': '같이'}
bw, bh = 2.15, 1.25
pos = []
for i, (name, who) in enumerate(STAGES):
    r, c = divmod(i, 5)
    x = 0.55 + c * 2.5 if r == 0 else 0.55 + (4 - c) * 2.5
    y = 2.0 if r == 0 else 4.5
    pos.append((x, y))
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(bw), Inches(bh))
    shp.fill.solid()
    shp.fill.fore_color.rgb = COL[who]
    shp.line.fill.background()
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_par(tf, name, size=14, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), first=True, align=PP_ALIGN.CENTER)
    add_par(tf, LBL[who], size=12, color=RGBColor(0xFF, 0xFF, 0xFF), align=PP_ALIGN.CENTER)
for i in range(len(pos) - 1):
    (x1, y1), (x2, y2) = pos[i], pos[i + 1]
    if y1 == y2:
        if x2 > x1:
            a, b = (x1 + bw, y1 + bh / 2), (x2, y2 + bh / 2)
        else:
            a, b = (x1, y1 + bh / 2), (x2 + bw, y2 + bh / 2)
    else:
        a, b = (x1 + bw / 2, y1 + bh), (x2 + bw / 2, y2)
    ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(a[0]), Inches(a[1]), Inches(b[0]), Inches(b[1]))
    ln.line.color.rgb = MUTED
    ln.line.width = Pt(2)
    ln.line._get_or_add_ln().append(ln.line._get_or_add_ln().makeelement(qn('a:tailEnd'), {'type': 'triangle'}))
for gi in (2, 4, 6, 9):  # approval gates after these stages
    x, y = pos[gi]
    g = s.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(x + bw - 0.32), Inches(y - 0.2), Inches(0.4), Inches(0.4))
    g.fill.solid()
    g.fill.fore_color.rgb = RGBColor(0x1D, 0x24, 0x33)
    g.line.fill.background()
loop = textbox(s, 0.55, 6.0, 12.2, 0.9, [
    '되돌림: 8·9에서 SA/SD 결함이 나오면 Agent는 수정안만 만들고(자동 수정 금지) 3·5 게이트로 돌아감   ◆ = 사람 승인 게이트',
], size=14, bullet=False, color=MUTED)
for k, (lab, col) in enumerate([('사람', C_HUMAN), ('AI', C_AI), ('같이', C_BOTH)]):
    b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.2 + k * 1.25), Inches(1.35), Inches(0.3), Inches(0.3))
    b.fill.solid()
    b.fill.fore_color.rgb = col
    b.line.fill.background()
    textbox(s, 9.52 + k * 1.25, 1.28, 0.9, 0.4, [lab], size=14, bullet=False)

s = new_slide('PART 3 ② 단계별 역할 표', '“이유”의 코드 = PART 2 장단점 (H+/H- 사람, A+/A- AI)', 'PART 3')
table(s, 0.4, 1.5, 12.5, [
    ['단계', '담당', '하는 일', '그렇게 나눈 이유 (← PART 2)'],
    ['1 요구사항 확정', '사람', '원문 + 추가 규칙(REQ-08~19) 확정', '해석 합의는 사람이 잘함 (H+1)'],
    ['2 모호점·해석안', 'AI', '요구사항에서 TBD·모호점 A-xx와 선택지를 빠르게 나열', '빠르고 빠짐없음 (A+1), 단 결정은 넘기지 않음 (A-1)'],
    ['3 해석 결정 ◆', '사람', 'A-xx마다 선택·근거 기록', 'Agent가 혼자 확정한 문제 (A-1)'],
    ['4 SA 생성', 'AI', 'Event List~P-Spec, DFD balancing·명칭 검사', '일관성·속도 (A+1·A+2), 사람 작도의 불일치 (H-2)'],
    ['5 FSM 규칙 검토 ◆', '같이', '사람이 우선순위·전이 규칙 확인, AI가 완전성·상호배타 검사', '핵심 동작 규칙 = 해석 (H+1, A-1)'],
    ['6 SD 생성·추적 검사', 'AI', 'Transform·Structure Chart, SA↔SD 추적표; 결함은 수정안으로만 보고', 'R1처럼 SD에서 SA 결함 발견 (A+3), 자동 수정 금지 (A-1)'],
    ['7 시험 오라클 설계 ◆', '같이', '사람이 기대값을 명세에서 독립 작성, AI가 맵·시나리오 생성', '독립 오라클 (H+2), 자기 오라클 위험 (A-2)'],
    ['8 TDD 구현·커버리지', 'AI', 'RED→GREEN, 라인·분기 커버리지, 미실행 분기 보강', '실행 검증 (A+3), 사람은 측정 누락 (H-3)'],
    ['9 시스템 테스트 실행', 'AI', '전 시나리오 실행 + “목표 기능이 실제 발생했는지” 자동 검사', 'ST-11 v1 같은 빈 시나리오 차단 (A-2·A+3)'],
    ['10 판정·변경 승인 ◆', '사람', 'PASS/FAIL 판정, 한계 수용 결정(ST-20), git 커밋', '판정은 사람 (스킬 규칙), 산출물 소실 방지 (A-3, H+3)'],
], [2.2, 0.9, 4.9, 4.5], size=12, row_h=0.47)

# ---------------------------------------------------------------- checklist
s = new_slide('과제 요구사항 체크리스트', '○ 충족 · △ 일부 · 미충족 항목은 사유', '체크리스트')
table(s, 0.5, 1.5, 12.3, [
    ['요구사항', '충족', '근거 / 비고'],
    ['작업환경: 코딩 에이전트 · LLM 모델', '○', '세션 로그 기준 (작업환경 슬라이드)'],
    ['작업환경: 구독 요금제 · effort', '△', 'Codex effort는 로그 값, Claude 요금제·effort는 [확인 필요]'],
    ['작업 지시 prompt (단계별 원문)', '○', 'SA·수정·테스트 원문, SD·구현은 위임 지시 하나로 진행했음을 명시'],
    ['PART 1 SA 산출물 (Context·Event·DFD 0~4·FSM·DD·P-Spec)', '○', 'sasd/artifacts/SA, 슬라이드 SA ①~⑫'],
    ['PART 1 SD (Transform · Structure Chart + 모듈 설명)', '○', 'sasd/artifacts/SD, 전체 1장 + 확대 2장'],
    ['시스템 테스트 시나리오 대표 5개', '○', 'ST-02·03·04·05·11, 사람 판정은 Pending'],
    ['결과 이상 시나리오와 수정 과정', '○', 'ST-11·ST-14 수정, ST-20·ST-10 보고, R1·11-02 수정'],
    ['총 token 수 (input / output / cache, 보고서 세션 구분)', '○', '세션 로그 합산 표'],
    ['PART 2 과정 비교 · 장단점 3/3/3/3 + 근거', '○', '[팀 의견 필요] 항목 포함'],
    ['PART 3 프로세스 그림 · 단계별 역할 표', '○', 'PART 2 코드와 연결'],
], [5.6, 0.9, 5.8], size=13, row_h=0.46)

# ---------------------------------------------------------------- appendix
s = new_slide('부록 ① 프롬프트 원문 — 11-17 보고서·위임 지시', '사용자가 보낸 원문 (요약 없이 발췌)', '부록')
textbox(s, 0.5, 1.5, 12.3, 5.4, [
    ('이 프로젝트에서 진행한 SASD-Guided SDD 작업을 "Team Project #3 제안서" PPT로 정리해줘. 최종 제출은 PDF라서, .pptx로 만들어주면 내가 PDF로 내보낼 거야.', {}),
    ('원칙 1. 이 저장소의 실제 파일, 실제 실행 결과, 세션 기록에 있는 내용만 써. 없는 내용은 지어내지 말고 슬라이드에 "[확인 필요: ...]"로 표시하고, 마지막에 목록으로 알려줘.', {}),
    ('원칙 2. 먼저 저장소와 세션 기록을 훑어서 SA 산출물, SD 산출물, 테스트 관련 파일, 실행 방법을 찾아줘. 그다음 슬라이드 목차와 부족한 자료 목록을 보여주고, 내 확인을 받은 뒤 제작해.', {}),
    ('원칙 3. 생성 스크립트(report/build_report.py, python-pptx)를 남겨서 스크린샷을 넣은 뒤 다시 빌드할 수 있게 해줘. 출력은 report/과제3_제안서.pptx.', {}),
    ('슬라이드 구성 0~5 (작업환경 / PART 1 SA·SD·시나리오 5개·수정·token / PART 2 비교 / PART 3 협업 / 체크리스트), 스크린샷 S1.png…, 형식 16:9 · 맑은 고딕 · 흰 배경 · 본문 14pt 이상', {}),
    ('(목차·부족 자료 보고 후) “어 일단 할 수 있는 곳까지 최대한 해주고 만약 뭘 추가로 해야한다면 그것도 너가 알아서 하고 나는 최종본만 제공해줘”', {'bold': True}),
], size=12, fill=RGBColor(0xF6, 0xF8, 0xFA), border=LINE)

s = new_slide('부록 ② 프롬프트 원문 — 11-02 · 11-06', 'Codex: ~/.codex/history.jsonl · Claude Code: 세션 dd844b1c', '부록')
textbox(s, 0.5, 1.5, 12.3, 5.4, [
    ('[11-02 Codex] “RVC 시스템을 만들어줘”  (AGENTS.md: C · CMake · Google Test · Web-based Simulator · 시나리오 10개 · 30x30 grid)', {}),
    ('[11-02 Codex] “후진할때는좌우가열릴때까지 / 후진한이후에회전을해야해”', {}),
    ('[11-02 Codex] “프로그램 실행해보게 키는법 알려줘”', {}),
    ('[11-02 Codex] “code coverage를 측정하고 / 최소90% 이상으로만들어줘” (3회)', {}),
    ('[11-02 Codex] “RVC 시스템을 만들어줘” “후진할때는좌우가열릴때까지 후진한이후에회전을해야해” “code coverage를 측정하고 / 최소90% 이상으로만들어줘” / 까지 전부 검토해줘', {}),
    ('[11-06 Codex] “RVC controller에 대해 SA를 진행하고자 해. Context Diagram까지 만들어줘”', {}),
    ('[11-06 Claude] “전방센서는 interrupt, 좌/우/먼지센서는 periodic하게 들어와, 값은 boolean이야. 좌회전, 우회전이 모두 가능하면 좌회전 우선으로 해줘 회전/먼지감지 모두 3 tick 동안 진행하게 해줘. Cleaner의 mode는 clean_off, clean_on, clean_up이야. 후진하고 회전할 때만 clean off야. 이제 DFD level 0까지 만들어줘”', {}),
    ('[11-06 Claude] “각 파일에 있는 SKILL.md에 Inputs에 적을 내용들 전부 조사해서 각 파일에 작성해줘 지금 sa-dfd 파일의 inputs 빼고는 전부 점검해야해” / “오타 있으면 수정해줘” / “이 다음에 내가 실행해야 하는게 뭐야 결국 결과물을 제출해야 하는데” / “그러면 작성할 명령어 알려줘 자세하게 … 그리고 이것도 참고하는건지도 알려주고”', {}),
], size=12, fill=RGBColor(0xF6, 0xF8, 0xFA), border=LINE)

prs.save(OUT)
print('saved', OUT, 'slides', len(prs.slides))
seen = set()
for n, t in MISSING:
    if (n, t) not in seen:
        seen.add((n, t))
        print(f'  slide {n + 1 if False else n}: {t}')
