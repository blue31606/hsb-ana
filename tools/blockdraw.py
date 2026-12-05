"""Block diagrams laid out left to right with right-angle wiring.

A figure is a list of panels stacked top to bottom. Each panel is a `Panel`: boxes (instances,
ports, FSM states, tables, notes), optional dashed groups, and edges. The Eclipse Layout Kernel
(elkjs, run through tools/elk_layout.js) places the boxes in columns that follow the data flow
and routes every edge with horizontal and vertical segments only; this module sizes the boxes
before layout and draws the SVG afterwards.

Used by gen_blocks.py (generated block views) and blocks_detail.py (hand-written details).
"""
import json
import math
import os
import shutil
import subprocess
from html import escape
from pathlib import Path

FONT = "'Noto Sans CJK TC','Noto Sans TC','PingFang TC','Microsoft JhengHei',sans-serif"
FS = 12            # body text
FS_SMALL = 10.5    # edge labels, table cells
LINE = 1.4
PAD_X, PAD_Y = 9, 6
GRID_W = 40       # block widths are multiples of this
TURN_GAP, TURN_STEP = 16, 10   # a vertical run sits TURN_GAP + k × TURN_STEP right of its channel's left side
NODE_PATHS = ["/opt/npm-tools/node_modules", "/usr/lib/node_modules", "/usr/local/lib/node_modules"]

STYLE = {   # kind: fill, stroke, title fill
    "inst":  ("#ffffff", "#555555", None),
    "hier":  ("#e8f0fb", "#3d5f8f", None),
    "port":  ("#eeeeee", "#888888", None),
    "logic": ("#fff3d6", "#b07a00", None),
    "state": ("#ffffff", "#9a6a00", "#ffe8b0"),
    "table": ("#ffffff", "#666666", "#dbe6f6"),
    "note":  ("#f7f7f7", "#aaaaaa", None),
    "good":  ("#e6f4ea", "#3b7a3b", None),
    "warn":  ("#fdecec", "#cc4444", "#f6c6c6"),
}
EDGE = {    # kind: color, width, dash
    "bus":  ("#333333", 2.0, None),
    "apb":  ("#2b6cb0", 1.5, None),
    "ctrl": ("#b07a00", 1.4, None),
    "sig":  ("#9a9a9a", 1.0, "4,3"),
    "warn": ("#cc4444", 1.4, "6,3"),
    "loop": ("#888888", 1.1, None),
    "pin":  ("#777777", 1.2, None),
}


def text_w(s, fs=FS, bold=False):
    w = 0.0
    for ch in s:
        o = ord(ch)
        if o >= 0x2E80 or 0xFF00 <= o <= 0xFFEF or ch in "→←↓↑⇒×…—–‧・":
            w += 1.0
        elif ch in " il.,:;|!'`()[]{}":
            w += 0.32
        elif ch in "mwMW@%":
            w += 0.86
        elif ch.isupper():
            w += 0.66
        elif ch.isdigit():
            w += 0.57
        else:
            w += 0.54
    return w * fs * (1.06 if bold else 1.0) * 1.04


class Node:
    def __init__(self, nid, kind, title, lines, table, url, group, col, width, align, color=None, height=0):
        self.id, self.kind, self.title, self.lines = nid, kind, title, list(lines)
        self.color, self.min_h = color, height
        self.table, self.url, self.group, self.col = table, url, group, col
        self.min_w, self.align = width, align
        self.size()

    def size(self):
        if self.table is not None:
            self.cols = table_cols(self.table)
            w = sum(self.cols)
            if self.title:
                w = max(w, text_w(self.title, FS, True) + 2 * PAD_X)
            self.w = max(w, self.min_w)
            n = len(self.table) + (1 if self.title else 0)
            self.h = n * FS_SMALL * LINE + n * 2 * 3 + 1
            return
        ws = [text_w(self.title, FS, True)] if self.title else []
        ws += [text_w(line_color(l)[0], FS_SMALL if self.kind != "port" else FS) for l in self.lines]
        self.w = max([self.min_w] + [x + 2 * PAD_X for x in ws]) + (16 if self.kind == "logic" else 0)
        n_title = 1 if self.title else 0
        head = FS * LINE + 2 * PAD_Y if (n_title and STYLE[self.kind][2]) else FS * LINE * n_title
        self.head = head
        self.h = head + len(self.lines) * FS_SMALL * LINE + 2 * PAD_Y
        if self.kind in ("inst", "hier", "logic", "port"):
            self.w = math.ceil(self.w / GRID_W) * GRID_W        # widths in steps of GRID_W
            self.h = math.ceil(max(self.h, self.min_h) / 8) * 8


def is_span(r):
    return len(r) == 1 or all(c == "" for c in r[1:])


def table_cols(rows):
    ncol = max(len(r) for r in rows)
    rows = [[r[0]] if is_span(r) else r for r in rows]
    cols = [0.0] * ncol
    for r in rows:
        if len(r) == 1 and ncol > 1:
            continue
        for i, c in enumerate(r):
            cols[i] = max(cols[i], text_w(cell_text(c), FS_SMALL) + 12)
    span = max([text_w(cell_text(r[0]), FS_SMALL) + 12 for r in rows if len(r) == 1 and ncol > 1] or [0])
    if span > sum(cols):
        cols[-1] += span - sum(cols)
    return cols


def cell_text(c):
    return line_color(c.lstrip("*"))[0]


class Panel:
    """One laid-out graph. `strict` keeps the given top-to-bottom order of the boxes."""

    def __init__(self, title=None, strict=False, spacing=None):
        self.title, self.strict = title, strict
        self.legend = None
        self.symbol = None      # (centre node, inputs, outputs): drawn by symbol_layout, not ELK
        self.spacing = spacing or {}
        self.nodes, self.groups, self.edges = {}, {}, []

    def node(self, nid, title="", lines=(), kind="inst", table=None, url=None, group=None, col=None,
             width=0, align="center", color=None, height=0):
        self.nodes[nid] = Node(nid, kind, title, lines, table, url, group, col, width, align, color, height)
        return nid

    def group(self, gid, title, parent=None):
        self.groups[gid] = {"title": title, "parent": parent}
        return gid

    def edge(self, a, b, label="", kind="bus", both=False, out="EAST", into="WEST", priority=None, fixed=False):
        self.edges.append({"a": a, "b": b, "label": label, "kind": kind, "both": both,
                           "out": out, "into": into, "priority": priority, "fixed": fixed})

    # --- ELK graph -----------------------------------------------------------------------------
    def elk(self):
        opts = {
            "elk.algorithm": "layered", "elk.direction": "RIGHT", "elk.edgeRouting": "ORTHOGONAL",
            "elk.hierarchyHandling": "INCLUDE_CHILDREN",
            "elk.layered.nodePlacement.strategy": "NETWORK_SIMPLEX",
            "elk.layered.nodePlacement.favorStraightEdges": "true",
            "elk.layered.considerModelOrder.strategy": "NODES_AND_EDGES",
            "elk.layered.crossingMinimization.forceNodeModelOrder": "true" if self.strict else "false",
            "elk.spacing.nodeNode": "24", "elk.layered.spacing.nodeNodeBetweenLayers": "48",
            "elk.layered.spacing.edgeNodeBetweenLayers": "16", "elk.layered.spacing.edgeEdgeBetweenLayers": "10",
            "elk.spacing.edgeEdge": "10", "elk.spacing.edgeNode": "14", "elk.spacing.edgeLabel": "2",
            "elk.edgeLabels.placement": "CENTER", "elk.layered.edgeLabels.sideSelection": "ALWAYS_UP",
            "elk.padding": "[top=10,left=10,bottom=10,right=10]",
            "elk.separateConnectedComponents": "false",
            "elk.randomSeed": "1",
        }
        if any(n.col is not None for n in self.nodes.values()):
            opts["elk.partitioning.activate"] = "true"
        opts.update(self.spacing)
        root = {"id": "root", "layoutOptions": opts, "children": [], "edges": []}
        holder = {None: root}
        for gid, g in self.groups.items():
            tw = round(text_w(g["title"], FS, True) + 24, 1)
            holder[gid] = {"id": "g:" + gid, "children": [], "labels": [{"text": g["title"]}],
                           "layoutOptions": {"elk.padding": "[top=30,left=12,bottom=12,right=12]",
                                             "elk.nodeSize.constraints": "[MINIMUM_SIZE]",
                                             "elk.nodeSize.minimum": f"({tw}, 40)",
                                             "elk.contentAlignment": "[V_CENTER, H_CENTER]"}}
        for gid, g in self.groups.items():
            holder[g["parent"]]["children"].append(holder[gid])
        ports = {nid: [] for nid in self.nodes}
        for i, e in enumerate(self.edges):
            e["id"] = f"e{i}"
            if e["a"] == e["b"] and e["out"] == "EAST" and e["into"] == "WEST":
                e["out"], e["into"] = "SOUTH", "SOUTH"      # self loop drawn under the box
            if e["kind"] == "sig" and not e.get("fixed"):
                continue                                      # thin signals attach anywhere
            ports[e["a"]].append({"id": f"{e['id']}.s", "layoutOptions": {"elk.port.side": e["out"]}})
            ports[e["b"]].append({"id": f"{e['id']}.t", "layoutOptions": {"elk.port.side": e["into"]}})
        for nid, n in self.nodes.items():
            lo = {"elk.portConstraints": "FIXED_SIDE", "elk.portAlignment.default": "DISTRIBUTED"}
            if n.col is not None:
                lo["elk.partitioning.partition"] = str(n.col)
            if n.kind == "port" and n.col is None:
                ins = any(e["a"] == nid for e in self.edges)
                outs = any(e["b"] == nid for e in self.edges)
                if ins and not outs:
                    lo["elk.layered.layering.layerConstraint"] = "FIRST"
                elif outs and not ins:
                    lo["elk.layered.layering.layerConstraint"] = "LAST"
            holder[n.group]["children"].append(
                {"id": nid, "width": round(n.w, 1), "height": round(n.h, 1), "ports": ports[nid], "layoutOptions": lo})
        for e in self.edges:
            if e["kind"] == "sig" and not e.get("fixed"):
                je = {"id": e["id"], "sources": [e["a"]], "targets": [e["b"]]}
            else:
                je = {"id": e["id"], "sources": [f"{e['id']}.s"], "targets": [f"{e['id']}.t"]}
            if e["label"]:
                lw = max(text_w(x, FS_SMALL) for x in e["label"].split("\n")) + 6
                je["labels"] = [{"text": e["label"], "width": round(lw, 1),
                                 "height": round(FS_SMALL * LINE * len(e["label"].split("\n")) + 2, 1)}]
            if e["priority"]:
                je["layoutOptions"] = {"elk.layered.priority.direction": str(e["priority"])}
            root["edges"].append(je)
        return root


def layout(graphs):
    node = shutil.which("node")
    if not node:
        raise RuntimeError("node (with elkjs) is needed to draw the diagrams")
    env = dict(os.environ)
    env["NODE_PATH"] = os.pathsep.join([p for p in [env.get("NODE_PATH")] + NODE_PATHS if p])
    script = Path(__file__).with_name("elk_layout.js")
    res = subprocess.run([node, str(script)], input=json.dumps(graphs), capture_output=True, text=True, env=env)
    if res.returncode:
        raise RuntimeError(res.stderr.strip())
    return json.loads(res.stdout)


def available():
    if not shutil.which("node"):
        return False
    try:
        layout([{"id": "root", "children": [{"id": "a", "width": 1, "height": 1}]}])
        return True
    except RuntimeError:
        return False


# --- SVG ---------------------------------------------------------------------------------------
def t(x, y, s, fs=FS, weight="normal", anchor="start", color="#222222", italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" font-weight="{weight}" text-anchor="{anchor}" '
            f'fill="{color}"{st}>{escape(s)}</text>')


def line_color(s):
    """A line or cell starting with "!!" is drawn red (a caution), with "~" grey (secondary)."""
    if s.startswith("!!"):
        return s[2:], "#b03030"
    if s.startswith("~"):
        return s[1:], "#777777"
    return s, "#222222"


def draw_node(n, x, y, out):
    fill, stroke, head = STYLE[n.kind]
    if n.color:
        fill, stroke = n.color
    w, h = n.w, n.h
    if n.url:
        out.append(f'<a href="{escape(n.url)}" target="_top">')
    if n.kind == "port":
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{fill}" stroke="{stroke}"/>')
    elif n.kind == "logic":
        k = 8
        pts = [(x + k, y), (x + w - k, y), (x + w, y + h / 2), (x + w - k, y + h), (x + k, y + h), (x, y + h / 2)]
        out.append('<polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + f'" fill="{fill}" stroke="{stroke}"/>')
    else:
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{1.4 if n.kind == "hier" else 1}"/>')
        if n.kind == "hier":
            out.append(f'<rect x="{x+3:.1f}" y="{y+3:.1f}" width="{w-6:.1f}" height="{h-6:.1f}" rx="3" fill="none" stroke="{stroke}" stroke-width="0.8"/>')
    if n.url and n.kind == "inst":      # leaf module with a page of its own (detail diagrams)
        out.append(f'<path d="M{x+w-14:.1f},{y+1:.1f} H{x+w-4:.1f} q3,0 3,3 V{y+11:.1f} Z" fill="{stroke}"/>')
    if n.table is not None:
        draw_table(n, x, y, out)
    else:
        cy = y + PAD_Y
        if n.title:
            if head:
                hh = n.head
                out.append(f'<path d="M{x:.1f},{y+hh:.1f} V{y+4:.1f} q0,-4 4,-4 H{x+w-4:.1f} q4,0 4,4 V{y+hh:.1f} Z" fill="{head}" stroke="{stroke}"/>')
                out.append(t(x + w / 2, y + hh / 2 + FS * 0.36, n.title, FS, "bold", "middle"))
                cy = y + hh + PAD_Y * 0.6
            else:
                cy += FS * LINE
                out.append(t(x + w / 2, cy - FS * 0.35, n.title, FS if n.kind != "port" else FS, "bold" if n.kind != "port" else "normal", "middle"))
        for l in n.lines:
            s, c = line_color(l)
            cy += FS_SMALL * LINE
            if n.align == "left" or head:
                out.append(t(x + PAD_X, cy - FS_SMALL * 0.35, s, FS_SMALL, color=c))
            else:
                out.append(t(x + w / 2, cy - FS_SMALL * 0.35, s, FS_SMALL, anchor="middle", color=c))
    if n.url:
        out.append("</a>")


def draw_table(n, x, y, out):
    fill, stroke, head = STYLE[n.kind]
    rh = FS_SMALL * LINE + 6
    cy = y
    scale = n.w / sum(n.cols)
    cols = [c * scale for c in n.cols]
    if n.title:
        out.append(f'<path d="M{x:.1f},{y+rh:.1f} V{y+4:.1f} q0,-4 4,-4 H{x+n.w-4:.1f} q4,0 4,4 V{y+rh:.1f} Z" fill="{head}" stroke="{stroke}"/>')
        out.append(t(x + n.w / 2, y + rh / 2 + FS * 0.36, n.title, FS, "bold", "middle"))
        cy += rh
    for r in n.table:
        r = [r[0]] if is_span(r) else r
        hdr = r and r[0].startswith("*")
        if hdr:
            out.append(f'<rect x="{x:.1f}" y="{cy:.1f}" width="{n.w:.1f}" height="{rh:.1f}" fill="#eef1f5"/>')
        out.append(f'<line x1="{x:.1f}" y1="{cy:.1f}" x2="{x+n.w:.1f}" y2="{cy:.1f}" stroke="#bbbbbb" stroke-width="0.8"/>')
        cx = x
        for i, c in enumerate(r):
            cw = n.w if (len(r) == 1 and len(cols) > 1) else cols[i]
            s, color = line_color(c.lstrip("*"))
            out.append(t(cx + 6, cy + rh / 2 + FS_SMALL * 0.36, s, FS_SMALL, "bold" if hdr else "normal", color=color))
            if i and len(r) > 1:
                out.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy+rh:.1f}" stroke="#bbbbbb" stroke-width="0.8"/>')
            cx += cw
        cy += rh
    out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{n.w:.1f}" height="{n.h:.1f}" rx="4" fill="none" stroke="{stroke}"/>')


def draw_panel(p, g, ox, oy, out, defs):
    nodes, origin, groups_abs = {}, {"root": (ox, oy)}, []

    def walk(c, ax, ay, depth):
        for ch in c.get("children", []):
            x, y = ax + ch["x"], ay + ch["y"]
            if ch["id"].startswith("g:"):
                origin[ch["id"]] = (x, y)
                groups_abs.append((x, y, x + ch["width"], y + ch["height"]))
                out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{ch["width"]:.1f}" height="{ch["height"]:.1f}" rx="8" '
                           f'fill="{"#fbfbfb" if depth % 2 == 0 else "#f3f3f3"}" stroke="#888888" stroke-dasharray="6,4"/>')
                lab = ch["labels"][0]
                out.append(t(x + 10, y + 19, lab["text"], FS, "bold", color="#444444"))
                walk(ch, x, y, depth + 1)
            else:
                nodes[ch["id"]] = (x, y)
    walk(g, ox, oy, 0)
    for nid, (x, y) in nodes.items():
        draw_node(p.nodes[nid], x, y, out)
    emap = {e["id"]: e for e in p.edges}
    rects = {nid: (x, y, x + p.nodes[nid].w, y + p.nodes[nid].h) for nid, (x, y) in nodes.items()}
    paths = {}
    for je in g.get("edges", []):
        gx, gy = origin[je.get("container", "root")]
        pts = []
        for sct in je.get("sections", []):
            seq = [sct["startPoint"]] + sct.get("bendPoints", []) + [sct["endPoint"]]
            pts += [[gx + q["x"], gy + q["y"]] for q in seq]
        labs = [(gx + l["x"], gy + l["y"], l["width"], l["height"], l["text"]) for l in je.get("labels", [])]
        paths[je["id"]] = [pts, labs, False]
    tidy(p, paths, rects, groups_abs)
    labels = []
    for eid, (pts, labs, moved) in paths.items():
        e = emap[eid]
        color, width, dash = EDGE[e["kind"]]
        mk = f"arr_{e['kind']}"
        defs.add((mk, color))
        d = "M" + " L".join(f"{q[0]:.1f},{q[1]:.1f}" for q in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        ms = f' marker-start="url(#{mk}_s)"' if e["both"] else ""
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da} marker-end="url(#{mk})"{ms}/>')
        for lx, ly, lw, lh, text in labs:
            if moved:     # the edge was straightened: its label follows the new line
                ly = pts[0][1] - lh - 1
                lx = min(max(lx, pts[0][0] + 6), pts[-1][0] - lw - 6)
            labels.append((lx, ly, lw, lh, text, color))
    for x, y, w, h, text, color in labels:
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#ffffff" fill-opacity="0.85"/>')
        for i, s in enumerate(text.split("\n")):
            out.append(t(x + 3, y + (i + 1) * FS_SMALL * LINE - 3, s, FS_SMALL, color="#333333" if color == "#333333" else color))


def crosses(x0, x1, y, rects, skip):
    lo, hi = min(x0, x1), max(x0, x1)
    return any(r[0] < hi and r[2] > lo and r[1] < y < r[3] for k, r in rects.items() if k not in skip)


def tidy(p, paths, rects, groups):
    """Make the wiring follow one rule: straight where the two ends can line up, otherwise every
    vertical run sits at a fixed place in its channel (TURN_GAP from the channel's left side, then
    one TURN_STEP per run), so all turns in a column of the drawing line up."""
    emap = {e["id"]: e for e in p.edges}
    ends = {}
    for eid, (pts, _, _) in paths.items():
        if pts:
            ends.setdefault((emap[eid]["a"], "s"), []).append(pts[0][1])
            ends.setdefault((emap[eid]["b"], "t"), []).append(pts[-1][1])
    # 1. a short jog between two ends that can meet: move one end along its side
    for eid, rec in paths.items():
        pts = rec[0]
        e = emap[eid]
        if len(pts) != 4 or abs(pts[0][1] - pts[-1][1]) > 28 or e["out"] != "EAST" or e["into"] != "WEST":
            continue
        for node, side, keep, move in ((e["b"], "t", 0, -1), (e["a"], "s", -1, 0)):
            y = pts[keep][1]
            r = rects[node]
            others = [v for v in ends[(node, side)] if abs(v - pts[move][1]) > .5]
            if r[1] + 6 <= y <= r[3] - 6 and all(abs(v - y) > 10 for v in others) \
                    and not crosses(pts[0][0], pts[-1][0], y, rects, {e["a"], e["b"]}):
                ends[(node, side)] = others + [y]
                rec[0] = [[pts[0][0], y], [pts[-1][0], y]]
                rec[2] = True
                break
    # 2. vertical runs: one place per channel (labels are obstacles too, so a run never moves past one)
    obst = list(rects.values()) + [(lx, ly, lx + lw, ly + lh) for _, labs, _ in paths.values()
                                   for lx, ly, lw, lh, _ in labs]
    chans = {}
    for eid, rec in paths.items():
        pts = rec[0]
        for i in range(1, len(pts) - 2):
            a, b = pts[i], pts[i + 1]
            if abs(a[0] - b[0]) < .5 and abs(a[1] - b[1]) > .5:
                x = a[0]
                left = max([r[2] for r in obst if r[2] <= x + .5] +
                           [gr[2] for gr in groups if gr[2] <= x + .5] +
                           [gr[0] for gr in groups if gr[0] < x < gr[2]] + [-1e9])
                right = min([r[0] for r in obst if r[0] >= x - .5] +
                            [gr[0] for gr in groups if gr[0] >= x - .5] +
                            [gr[2] for gr in groups if gr[0] < x < gr[2]] + [1e9])
                chans.setdefault((round(left, 1), round(right, 1)), []).append((x, eid, i))
    for (left, right), segs in chans.items():
        if left < -1e8:
            continue
        xs = sorted({round(x, 1) for x, _, _ in segs})
        rank = {x: k for k, x in enumerate(xs)}
        if left + TURN_GAP + (len(xs) - 1) * TURN_STEP > right - 10:
            continue
        for x, eid, i in segs:
            nx = left + TURN_GAP + rank[round(x, 1)] * TURN_STEP
            pts = paths[eid][0]
            pts[i][0] = pts[i + 1][0] = nx


KIND_TEXT = [
    ("state", "狀態或模式（橘色標題列）"), ("table", "表格：欄位、位址、逐拍內容（藍色標題列）"),
    ("hier", "模組（還有子 instance）"), ("inst", "功能方塊"), ("logic", "本層邏輯"),
    ("good", "動作的結果"), ("warn", "注意事項、例外"), ("note", "說明、資料來源"), ("port", "輸入／輸出"),
]
LINE_KIND_TEXT = [("bus", "資料"), ("ctrl", "控制、設定、查表"), ("loop", "狀態轉移、流程順序"),
                  ("warn", "例外路徑"), ("apb", "APB"), ("sig", "其他訊號")]


def auto_legend(panels):
    kinds = {n.kind for p in panels for n in p.nodes.values()}
    lines = {e["kind"] for p in panels for e in p.edges}
    items = []
    for k, text in KIND_TEXT:
        if k in kinds:
            f, st, head = STYLE[k]
            if k == "hier":
                items.append(("hier", None, text))
            elif k in ("logic", "port"):
                items.append((k, None, text))
            else:
                items.append(("box", (head or f, st), text))
    return items + [("line", k, text) for k, text in LINE_KIND_TEXT if k in lines]


def draw_legend(items, x0, y0, maxw, out, defs):
    """A row of swatches under the drawing: what each colour, shape and line means."""
    out.append(f'<line x1="{x0}" y1="{y0:.1f}" x2="{x0+maxw:.1f}" y2="{y0:.1f}" stroke="#dddddd"/>')
    out.append(t(x0, y0 + 20, "圖例", FS, "bold", color="#444444"))
    x, y, rowh = x0 + 44, y0 + 8, 22
    for kind, val, text in items:
        w = 34 + 6 + text_w(text, FS_SMALL) + 18
        if x + w > x0 + maxw:
            x, y = x0 + 44, y + rowh
        sx, sy = x, y + 3
        if kind == "box":
            out.append(f'<rect x="{sx}" y="{sy}" width="34" height="16" rx="3" fill="{val[0]}" stroke="{val[1]}"/>')
        elif kind == "hier":
            out.append(f'<rect x="{sx}" y="{sy}" width="34" height="16" rx="3" fill="#ffffff" stroke="#555555" stroke-width="1.4"/>'
                       f'<rect x="{sx+3}" y="{sy+3}" width="28" height="10" rx="2" fill="none" stroke="#555555" stroke-width="0.8"/>')
        elif kind == "logic":
            f, st, _ = STYLE["logic"]
            out.append(f'<polygon points="{sx+5},{sy} {sx+29},{sy} {sx+34},{sy+8} {sx+29},{sy+16} {sx+5},{sy+16} {sx},{sy+8}" fill="{f}" stroke="{st}"/>')
        elif kind == "mark":
            out.append(f'<rect x="{sx}" y="{sy}" width="34" height="16" rx="3" fill="#ffffff" stroke="#555555"/>'
                       f'<path d="M{sx+22},{sy+1} H{sx+30} q3,0 3,3 V{sy+9} Z" fill="#555555"/>')
        elif kind == "port":
            out.append(f'<rect x="{sx}" y="{sy}" width="34" height="16" rx="8" fill="#eeeeee" stroke="#888888"/>')
        elif kind == "line":
            color, width, dash = EDGE[val]
            defs.add((f"arr_{val}", color))
            da = f' stroke-dasharray="{dash}"' if dash else ""
            out.append(f'<path d="M{sx},{sy+8} L{sx+32},{sy+8}" stroke="{color}" stroke-width="{width}"{da} marker-end="url(#arr_{val})"/>')
        out.append(t(sx + 40, sy + 12, text, FS_SMALL, color="#333333"))
        x += w
    return y + rowh + 10


def symbol_layout(p):
    """Fixed layout for a module symbol: one row per port, inputs on the left and outputs on the
    right, every wire a straight horizontal line into the module's side."""
    centre, ins, outs = p.symbol
    row, pad = 48, 10
    m = p.nodes[centre]
    win = max([p.nodes[n].w for n in ins] or [0])
    mx = pad + (win + 60 if ins else 0)
    ox = mx + m.w + 60
    children = [{"id": centre, "x": mx, "y": pad, "width": m.w, "height": m.h}]
    edges = []
    for side, ids in (("in", ins), ("out", outs)):
        for i, nid in enumerate(ids):
            n = p.nodes[nid]
            cy = pad + row / 2 + i * row
            x = pad + win - n.w if side == "in" else ox
            children.append({"id": nid, "x": x, "y": cy - n.h / 2, "width": n.w, "height": n.h})
            e = next(e for e in p.edges if nid in (e["a"], e["b"]) and e.get("id") is None or nid in (e["a"], e["b"]))
            e["id"] = f"e{len(edges)}"
            a, b = (x + n.w, mx) if side == "in" else (mx + m.w, ox)
            edges.append({"id": e["id"], "sections": [{"startPoint": {"x": a, "y": cy}, "endPoint": {"x": b, "y": cy}}]})
    width = max(c["x"] + c["width"] for c in children) + pad
    height = max(c["y"] + c["height"] for c in children) + pad
    return {"id": "root", "x": 0, "y": 0, "width": width, "height": height, "children": children, "edges": edges}


def render_all(figs):
    """{name: [Panel, ...]} -> {name: SVG text}, with one layout run for everything."""
    names = sorted(figs)
    graphs = [p.elk() for n in names for p in figs[n] if not p.symbol]
    laid = iter(layout(graphs))
    return {n: svg(figs[n], [symbol_layout(p) if p.symbol else next(laid) for p in figs[n]]) for n in names}


def svg(panels, laid, title=None):
    """Render a figure (list of Panel, with its ELK layout) to SVG text."""
    body, defs = [], set()
    y = 14
    width = max(g["width"] for g in laid) + 20
    if title:
        body.append(t(14, y + 14, title, 16, "bold"))
        y += 30
    for p, g in zip(panels, laid):
        if p.title:
            body.append(t(14, y + 14, p.title, 14, "bold", color="#1f3a60"))
            body.append(f'<line x1="14" y1="{y+21:.1f}" x2="{width-14:.1f}" y2="{y+21:.1f}" stroke="#c9daf2" stroke-width="1.5"/>')
            y += 28
        draw_panel(p, g, 10, y, body, defs)
        y += g["height"] + 18
    legend = panels[-1].legend if panels else None
    if legend is None:
        legend = auto_legend(panels)
    if legend:
        y = draw_legend(legend, 14, y, width - 28, body, defs)
    height = y
    head = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
            f'viewBox="0 0 {width:.0f} {height:.0f}" font-family="{escape(FONT)}">',
            "<defs>"]
    for mk, color in sorted(defs):
        head.append(f'<marker id="{mk}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                    f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>')
        head.append(f'<marker id="{mk}_s" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                    f'<path d="M10,0 L0,5 L10,10 z" fill="{color}"/></marker>')
    head.append("</defs>")
    head.append(f'<rect width="{width:.0f}" height="{height:.0f}" fill="#ffffff"/>')
    return "\n".join(head + body + ["</svg>"]) + "\n"
