# Build docs/HSB_register_map.xlsx from tools/regmap_xlsx_data.py (vendor RTL register / RAM map).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regmap_xlsx_data import REGS, RAMS, OVERVIEW
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'HSB_register_map.xlsx')
def hx(v, n=8):
    s = f'{v:0{n}X}'
    return '0x' + ('_'.join(s[max(0, i - 4):i] for i in range(len(s), 0, -4)[::-1]) if n == 8 else s)
def off(v): return f'0x{v:03X}'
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
def setup(ws, tab):
    ws.sheet_properties.tabColor = tab; ws.sheet_view.showGridLines = False; ws.sheet_view.zoomScale = 110
    ws.column_dimensions['A'].width = 2.5; ws.row_dimensions[1].height = 12
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

wb = Workbook()
ws = wb.active; ws.title = '總覽'; setup(ws, INK)
ALL = {**REGS, **RAMS}
ov = []
for sheet, area, inst, kind, cnt, stride in OVERVIEW:
    d = ALL[sheet]
    n = len(d['rows']) if sheet in REGS else '—'
    ov.append([d['level'], hx(d['base']), area, sheet.split()[0], inst, kind, cnt, stride, n, sheet])
W = [12, 14, 30, 20, 22, 9, 26, 11, 9, 28]
hr, lr = put_table(ws, R0, ['Level', '基底位址', '區塊', '模組', '實例', '類型', '數量', '間距', '項目數', '工作表'], ov, W,
                   mono=(1, 7), bold=(3,), group=0, merge=(0,))
for r in range(hr + 1, lr + 1):
    c = ws.cell(r, C0)
    if c.value: c.font = Font(name=SANS, size=10, bold=True, color=LVCOL[c.value])
    ws.cell(r, C0 + 3).font = Font(name=SANS, size=10, bold=True, color=ACC)
    ws.cell(r, C0 + 8).alignment = Alignment(horizontal='right', vertical='center', indent=1)
    c = ws.cell(r, C0 + 9)
    c.hyperlink = f"#'{c.value}'!A1"; c.font = Font(name=SANS, size=10, color=ACC, underline='single')
ws.freeze_panes = ws.cell(hr + 1, 1)

REGH = ['位址', '偏移', '暫存器', '類型', 'Reset', '位元', '訊號', '說明']
for sheet, *_ in OVERVIEW:
    d = ALL[sheet]
    ws = wb.create_sheet(sheet); setup(ws, LVCOL[d['level']])
    if sheet in REGS:
        rows = []
        for o, name, typ, rst, fields in d['rows']:
            rv = '—' if rst == '' else rst if isinstance(rst, str) else hx(rst)
            for bits, sig, desc in fields:
                rows.append([hx(d['base'] + o), off(o), name, typ, rv, bits or '—', sig or '—', desc])
        hr, lr = put_table(ws, R0, REGH, rows, [15, 8, 24, 7, 16, 14, 30, 50],
                           mono=(0, 1, 4, 5, 6), bold=(2,), typecol=3, group=0, merge=(0, 1, 2, 3, 4))
        ws.freeze_panes = ws.cell(hr + 1, 1)
    else:
        r = R0
        for title, header, trows in d['tables']:
            rows = []
            if header == __import__('regmap_xlsx_data').RAMH:
                for o, name, fields in trows:
                    if isinstance(o, tuple): a, b = f'{hx(d["base"] + o[0])} –\n{hx(d["base"] + o[1])}', f'{off(o[0])} – {off(o[1])}'
                    elif isinstance(o, int): a, b = hx(d['base'] + o), off(o)
                    else: a, b = o, o
                    for bits, desc in fields: rows.append([a, b, name, bits or '—', desc or '—'])
                hr, lr = put_table(ws, r, header, rows, [15, 13, 24, 10, 64], mono=(0, 1, 3), bold=(2,), group=0, merge=(0, 1, 2), title=title)
            else:
                rows = [list(x) for x in trows]
                hr, lr = put_table(ws, r, header, rows, [15, 13, 24, 10, 64], mono=(1, 3), bold=(2,), group=0, merge=(0,), title=title)
            r = lr + 3
wb.save(OUT); print('ok', OUT)
