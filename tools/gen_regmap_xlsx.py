import os, sys, re, math
SYS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'blocks', 'system')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parse_regmap_md import tables
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

rm = tables(os.path.join(SYS, 'regmap.md')); rg = tables(os.path.join(SYS, 'registers.md'))
LEVEL = {'00': 'Global', '01': 'Sensor', '02': 'Host', '03': 'Peripheral', '06': 'Bridge'}
def level_of(a):
    m = re.match(r'0x([0-9A-Fa-f]{2})', a.replace('_', ''))
    return LEVEL.get(m.group(1).upper(), '?') if m else '?'
def fmt_addr(a):
    m = re.fullmatch(r'0x([0-9A-Fa-f]{8})', a.strip())
    return f'0x{m.group(1)[:4].upper()}_{m.group(1)[4:].upper()}' if m else a

SANS = 'Microsoft JhengHei'; MONO = 'Consolas'
INK = '1B2430'; MUTE = '5B6675'; ACC = '2B6CB0'; LINE = 'D3D8DE'; BG = 'E9ECEF'; ZEB = 'F5F7FA'
LVCOL = {'Global': '2B6CB0', 'Sensor': '2F855A', 'Host': 'B7791F', 'Peripheral': '805AD5', 'Bridge': 'C53030'}
TYPECOL = {'RW': '2B6CB0', 'RO': '2F855A', 'WO': 'B7791F'}
def font(mono=False, **k): return Font(name=MONO if mono else SANS, size=10, color=k.pop('color', INK), **k)
FB = Font(name=SANS, size=10, bold=True, color='FFFFFF')
FT = Font(name=SANS, size=12, bold=True, color=ACC)
HFILL = PatternFill('solid', fgColor=ACC); ZFILL = PatternFill('solid', fgColor=ZEB); TFILL = PatternFill('solid', fgColor=BG)
hl = Side(style='thin', color=LINE); hg = Side(style='thin', color='9AA5B1')
C0, R0 = 2, 2   # leave column A / row 1 as margin

def nlines(v, w):
    if v in (None, ''): return 1
    return sum(max(1, math.ceil(sum(2 if ord(ch) > 0x2E80 else 1 for ch in part) / max(w - 2, 4))) for part in str(v).split('\n'))

def put_table(ws, r, header, rows, widths, mono=(), group=None, merge=(), bold=(), typecol=None, title=None):
    """rows: list of lists. Returns (header_row, last_row)."""
    ncol = len(header)
    if title:
        for j in range(ncol): ws.cell(r, C0 + j).fill = TFILL
        c = ws.cell(r, C0, title); c.font = FT; c.alignment = Alignment(vertical='center', indent=1)
        ws.row_dimensions[r].height = 26; r += 1
    for j, h in enumerate(header):
        c = ws.cell(r, C0 + j, h); c.font = FB; c.fill = HFILL
        c.alignment = Alignment(vertical='center', indent=1)
    ws.row_dimensions[r].height = 24
    hr = r
    # groups
    groups = []
    for i, row in enumerate(rows):
        if group is not None and groups and row[group] == rows[groups[-1][0]][group]: groups[-1][1] = i
        else: groups.append([i, i])
    for gi, (a, b) in enumerate(groups):
        fill = ZFILL if gi % 2 else None
        for i in range(a, b + 1):
            rr = hr + 1 + i; row = rows[i]
            h = max(nlines(v, widths[j]) for j, v in enumerate(row) if not (j in merge and i > a))
            ws.row_dimensions[rr].height = max(20, 14 * h + 6)
            for j, v in enumerate(row):
                if j in merge and i > a: v = None
                c = ws.cell(rr, C0 + j, v)
                col = TYPECOL.get(v, INK) if j == typecol else INK
                c.font = font(j in mono, bold=(j in bold or j == typecol), color=col)
                c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
                c.border = Border(top=hg if (i == a and gi) else None, bottom=hl if i == b else None)
                if fill: c.fill = fill
        if b > a:
            for j in merge: ws.merge_cells(start_row=hr + 1 + a, start_column=C0 + j, end_row=hr + 1 + b, end_column=C0 + j)
    for j, w in enumerate(widths): ws.column_dimensions[L(C0 + j)].width = max(ws.column_dimensions[L(C0 + j)].width or 0, w)
    return hr, hr + len(rows)

def split_rows(row, multi):
    parts = [row[k].split('\n') for k in multi]
    n = max(len(p) for p in parts)
    if n == 1 or any(len(p) not in (1, n) for p in parts):
        return [[c.replace('\n', '; ') if k in multi else c.replace('\n', ' ') for k, c in enumerate(row)]]
    out = []
    for i in range(n):
        r = [c.replace('\n', ' ') for c in row]
        for k, p in zip(multi, parts): r[k] = p[i] if len(p) == n else p[0]
        out.append(r)
    return out
def filldown(rows, cols):
    last = {}
    for r in rows:
        for k in cols:
            if r[k] in ('', None) and k in last: r[k] = last[k]
            elif r[k]: last[k] = r[k]
    return rows
def setup(ws, tab):
    ws.sheet_properties.tabColor = tab; ws.sheet_view.showGridLines = False; ws.sheet_view.zoomScale = 110
    ws.column_dimensions['A'].width = 2.5; ws.row_dimensions[1].height = 12
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

# ---------- collect module sheets ----------
def sname(mod, inst, isreg):
    i = re.sub(r'（.*）', '', inst)
    return f'{mod} reg_map' if isreg else f'{mod} {i[2:] if i.startswith("u_") else i}'
sheets = {}
for ctx, h, rows in rm[1:]:
    mod, inst, sub = ctx[1], ctx[2], ctx[3]
    isreg = '名稱' in h; n = sname(mod, inst, isreg)
    if isreg:
        rows = filldown([list(r) for r in rows], [0, 1, 2, 3, 4])
        d = sheets.setdefault(n, dict(level=level_of(rows[0][0]), addr=int(rows[0][0], 16), regs=[], rams=[]))
        for r in rows: d['regs'] += split_rows(r, [5, 6, 7])
    else:
        addrs = [r[0] for r in rows if r[0].startswith('0x')]
        out = []
        for r in filldown([list(r) for r in rows], [0]): out += split_rows(r, [3, 4])
        d = sheets[n] if n in sheets else sheets.setdefault(n, dict(level=level_of(addrs[0]), addr=int(addrs[0], 16), regs=[], rams=[]))
        d['rams'].append((sub if sub and sub != '位址對照表' else re.sub(r'（.*）', '', inst), out))

wb = Workbook()
# ---------- 總覽 ----------
ws = wb.active; ws.title = '總覽'; setup(ws, INK)
ov = []
for base, mod, inst, area, _ in rm[0][2]:
    bases = base.split('\n'); areas = area.split('\n'); insts = inst.split('、')
    for k, b in enumerate(bases):
        a = areas[k] if k < len(areas) else areas[-1]
        i = [x for x in insts if ('ram' in x) == ('RAM' in a)] or insts
        src = next((r for r in rg[0][2] if r[2] == mod and r[1] == a), next((r for r in rg[0][2] if r[2] == mod), None))
        kind = ', '.join(sorted({re.search(r'（(.*)）', x).group(1) for x in i}))
        cnt = int(src[4]) if src and src[4].isdigit() else None
        ram = 'RAM' in a
        sh = next((n for n in sheets if n.startswith(mod + ' ') and n.endswith('reg_map') != ram), '')
        ov.append([level_of(b), '0x' + b[2:6] + '_' + b[6:], a, mod, ', '.join(re.sub(r'（.*）', '', x) for x in i), kind,
                   (src[3] if src else '').replace('<br/>', '\n'), cnt, sh])
ov.sort(key=lambda r: r[1])
W = [12, 14, 32, 20, 24, 12, 42, 10, 30]
hr, lr = put_table(ws, R0, ['Level', '基底位址', '區塊', '模組', '實例', '類型', '間距 / 數量', '暫存器數', '工作表'], ov, W,
                   mono=(1, 5), bold=(3,), group=0, merge=(0,))
for r in range(hr + 1, lr + 1):
    c = ws.cell(r, C0)
    if c.value: c.font = Font(name=SANS, size=10, bold=True, color=LVCOL[c.value])
    ws.cell(r, C0 + 3).font = Font(name=SANS, size=10, bold=True, color=ACC)
    ws.cell(r, C0 + 7).alignment = Alignment(horizontal='right', vertical='center', indent=1)
    c = ws.cell(r, C0 + 8)
    if c.value:
        c.hyperlink = f"#'{c.value}'!A1"; c.font = Font(name=SANS, size=10, color=ACC, underline='single')
ws.freeze_panes = ws.cell(hr + 1, 1)

# ---------- module sheets ----------
REGH = ['位址', '偏移', '名稱', '類型', 'Reset', '位元', '欄位 / 訊號', '說明']
RAMH = ['位址', '偏移', '內容', '位元', '說明']
for n, d in sorted(sheets.items(), key=lambda kv: kv[1]['addr']):
    ws = wb.create_sheet(n); setup(ws, LVCOL[d['level']])
    if d['regs']:
        regs = sorted(d['regs'], key=lambda x: int(x[0], 16))
        for x in regs: x[0] = fmt_addr(x[0]); x[4] = fmt_addr(x[4])
        hr, lr = put_table(ws, R0, REGH, regs, [15, 8, 20, 7, 22, 10, 54, 46],
                           mono=(0, 1, 4, 5), bold=(2,), typecol=3, group=0, merge=(0, 1, 2, 3, 4))
        ws.freeze_panes = ws.cell(hr + 1, 1)
    else:
        r = R0
        for title, rows in d['rams']:
            for x in rows: x[0] = fmt_addr(x[0])
            hr, lr = put_table(ws, r, RAMH, rows, [15, 8, 26, 10, 64], mono=(0, 1, 3), bold=(2,), group=0, merge=(0, 1, 2),
                               title=title if len(d['rams']) > 1 else None)
            r = lr + 3
        if len(d['rams']) == 1: ws.freeze_panes = ws.cell(hr + 1, 1)
wb.save(os.path.join(SYS, '..', '..', 'HSB_register_map.xlsx')); print('ok')
