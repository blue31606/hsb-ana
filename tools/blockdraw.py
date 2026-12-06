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
PORT_GAP = 28                   # distance between wire ends on one side of a box
TURN_GAP, TURN_STEP = 28, 20   # a vertical run sits TURN_GAP + k × TURN_STEP left of its channel's right side
INSET = 8                       # grid boxes are laid out this much shorter at top and bottom than drawn,
                                # so a wire end placed at a laid-out corner is still inside the drawn box
HOP = 4                         # radius of the hop where a horizontal wire crosses a vertical one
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
NODE_ALIAS = {"good": "inst", "note": "inst", "warn": "state"}   # fewer kinds of box in the legend
EDGE_ALIAS = {"warn": "ctrl"}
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
    def __init__(self, nid, kind, title, lines, table, url, group, col, width, align, color=None, height=0,
                 stack=False, mark=False, frame=""):
        self.id, self.kind, self.title, self.lines = nid, kind, title, list(lines)
        self.color, self.min_h, self.stack, self.mark, self.frame = color, height, stack, mark, frame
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
        if self.frame:                  # the condition frame's title must fit over the box
            self.w = max(self.w, text_w(self.frame, FS_SMALL, True) + 4)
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

    def __init__(self, title=None, strict=False, spacing=None, grid=False):
        self.title, self.strict, self.grid = title, strict, grid
        self.widths = {}        # node id -> width forced by the grid pass
        self.legend = None
        self.symbol = None      # (centre node, inputs, outputs): drawn by symbol_layout, not ELK
        self.spacing = spacing or {}
        self.nodes, self.groups, self.edges = {}, {}, []

    def node(self, nid, title="", lines=(), kind="inst", table=None, url=None, group=None, col=None,
             width=0, align="center", color=None, height=0, stack=False, mark=False, frame=""):
        kind = NODE_ALIAS.get(kind, kind)
        self.nodes[nid] = Node(nid, kind, title, lines, table, url, group, col, width, align, color, height,
                               stack, mark, frame)
        return nid

    def group(self, gid, title, parent=None):
        self.groups[gid] = {"title": title, "parent": parent}
        return gid

    def edge(self, a, b, label="", kind="bus", both=False, out="EAST", into="WEST", priority=None, fixed=False):
        kind = EDGE_ALIAS.get(kind, kind)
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
            "elk.spacing.nodeNode": "28", "elk.layered.spacing.nodeNodeBetweenLayers": "72",
            "elk.layered.spacing.edgeNodeBetweenLayers": "24", "elk.layered.spacing.edgeEdgeBetweenLayers": "14",
            "elk.spacing.edgeEdge": "14", "elk.spacing.edgeNode": "20", "elk.spacing.edgeLabel": "4",
            "elk.spacing.portPort": str(PORT_GAP),
            "elk.edgeLabels.placement": "CENTER", "elk.layered.edgeLabels.sideSelection": "ALWAYS_UP",
            "elk.padding": "[top=10,left=10,bottom=10,right=10]",
            "elk.separateConnectedComponents": "false",
            "elk.randomSeed": "1",
        }
        if self.grid:
            opts["elk.spacing.nodeNode"] = str(72 + 2 * INSET)
            opts["elk.layered.spacing.nodeNodeBetweenLayers"] = "160"      # room for the wire labels
            opts["elk.spacing.edgeEdge"] = opts["elk.layered.spacing.edgeEdgeBetweenLayers"] = "22"
            opts["elk.spacing.edgeNode"] = opts["elk.layered.spacing.edgeNodeBetweenLayers"] = "28"
            opts["elk.padding"] = "[top=36,left=10,bottom=10,right=10]"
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
            if e["kind"] == "sig" and not e.get("fixed") and not self.grid:
                continue                                      # thin signals attach anywhere (detail diagrams)
            ports[e["a"]].append({"id": f"{e['id']}.s", "layoutOptions": {"elk.port.side": e["out"]}})
            ports[e["b"]].append({"id": f"{e['id']}.t", "layoutOptions": {"elk.port.side": e["into"]}})
        for nid, n in self.nodes.items():
            lo = {"elk.portConstraints": "FIXED_SIDE", "elk.portAlignment.default": "CENTER",
                  "elk.spacing.portPort": str(PORT_GAP)}
            if n.col is not None:
                lo["elk.partitioning.partition"] = str(n.col)
            if n.kind == "port" and n.col is None:
                ins = any(e["a"] == nid for e in self.edges)
                outs = any(e["b"] == nid for e in self.edges)
                if ins and not outs:
                    lo["elk.layered.layering.layerConstraint"] = "FIRST"
                elif outs and not ins:
                    lo["elk.layered.layering.layerConstraint"] = "LAST"
            if self.grid:
                lo["elk.alignment"] = "LEFT"
                lo["elk.spacing.portsSurrounding"] = "[top=10,left=0,bottom=10,right=0]"   # no wire on a box's edge
            w = self.widths.get(nid, n.w) + (8 if n.stack else 0)
            h = n.h
            if self.grid:                               # many wires on a side make the box (or port) taller
                per_side = {}
                for pt in ports[nid]:
                    side = pt["layoutOptions"]["elk.port.side"]
                    per_side[side] = per_side.get(side, 0) + 1
                most = max([0] + [c for k, c in per_side.items() if k in ("EAST", "WEST")])
                h = max(h, (most + 1) * PORT_GAP if n.kind != "port" else (most - 1) * PORT_GAP + h)
            if self.grid and n.kind != "port":
                h = max(h - 2 * INSET, 8)
            holder[n.group]["children"].append(
                {"id": nid, "width": round(w, 1), "height": round(h + (8 if n.stack else 0), 1), "ports": ports[nid],
                 "layoutOptions": lo})
        for e in self.edges:
            if e["kind"] == "sig" and not e.get("fixed") and not self.grid:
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


def draw_node(n, x, y, out, w=None, h=None):
    fill, stroke, head = STYLE[n.kind]
    if n.color:
        fill, stroke = n.color
    w, h = w or n.w, h or n.h
    if n.stack:                         # the layout box includes the copies behind
        y, w, h = y + 8, w - 8, h - 8
    dy = max(0, (h - n.h) / 2)          # text centred when the box grew for its wires
    if n.url:
        out.append(f'<a href="{escape(n.url)}" target="_top">')
    if n.kind == "port":
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(h / 2, 13):.1f}" fill="{fill}" stroke="{stroke}"/>')
    elif n.kind == "logic":
        k = 8
        pts = [(x + k, y), (x + w - k, y), (x + w, y + h / 2), (x + w - k, y + h), (x + k, y + h), (x, y + h / 2)]
        out.append('<polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + f'" fill="{fill}" stroke="{stroke}"/>')
    else:
        if n.stack:                     # several copies (generate for)
            for d in (8, 4):
                out.append(f'<rect x="{x+d:.1f}" y="{y-d:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{fill}" stroke="{stroke}"/>')
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{1.4 if n.kind == "hier" else 1}"/>')
        if n.kind == "hier":
            out.append(f'<rect x="{x+3:.1f}" y="{y+3:.1f}" width="{w-6:.1f}" height="{h-6:.1f}" rx="3" fill="none" stroke="{stroke}" stroke-width="0.8"/>')
    if n.mark:                          # the module has detail diagrams
        out.append(f'<path d="M{x+w-14:.1f},{y+1:.1f} H{x+w-4:.1f} q3,0 3,3 V{y+11:.1f} Z" fill="{stroke}"/>')
    if n.table is not None:
        draw_table(n, x, y, out)
    else:
        cy = y + PAD_Y + (0 if head else dy)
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
                h = ch["height"]
                if p.grid and ch["id"] in p.nodes and p.nodes[ch["id"]].kind != "port":
                    up = INSET + (8 if p.nodes[ch["id"]].stack else 0)    # stacked: copies sit above
                    y, h = y - up, h + up + INSET            # drawn box: back to full height
                nodes[ch["id"]] = (x, y, ch["width"], h)
    walk(g, ox, oy, 0)
    draw_frames(p, nodes, out)
    for nid, (x, y, w, h) in nodes.items():
        draw_node(p.nodes[nid], x, y, out, w, h)
    emap = {e["id"]: e for e in p.edges}
    rects = {nid: (x, y, x + w, y + h) for nid, (x, y, w, h) in nodes.items()}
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
    verticals_by_edge = [(a[0], min(a[1], b[1]), max(a[1], b[1]), eid) for eid, (pts, _, _) in paths.items()
                         for a, b in zip(pts, pts[1:]) if abs(a[0] - b[0]) < .5 and abs(a[1] - b[1]) > .5]
    horizontals = [(min(a[0], b[0]), max(a[0], b[0]), a[1], eid) for eid, (pts, _, _) in paths.items()
                   for a, b in zip(pts, pts[1:]) if abs(a[1] - b[1]) < .5]
    placed = []

    def blocked(lx, ly, lw, lh, eid, loose=False):
        """What a label box at (lx, ly) would cover; returns the right edge of the first obstacle.
        loose: wires may be covered, boxes and other labels may not."""
        x1, y1 = lx + lw, ly + lh
        for x, y0, ya, other in ([] if loose else verticals_by_edge):
            if lx - 3 < x < x1 + 3 and y0 < y1 and ya > ly:
                return x
        for xa, xb, y, other in ([] if loose else horizontals):
            if other != eid and ly - 3 < y < y1 + 3 and xa < x1 and xb > lx:
                return xb
        for r in rects.values():
            if r[0] < x1 + 8 and r[2] > lx - 8 and r[1] < y1 + 4 and r[3] > ly - 4:
                return r[2]
        for r in placed:
            if r[0] < x1 + 6 and r[2] > lx - 6 and r[1] < y1 + 3 and r[3] > ly - 3:
                return r[2]
        return None

    GAP = 6                                         # the wire stops this far before and after an inline label

    def place(pts, lw, lh, eid):
        runs = [(min(a[0], b[0]), max(a[0], b[0]), a[1]) for a, b in zip(pts, pts[1:]) if abs(a[1] - b[1]) < .5]
        order = runs[:1] + sorted(runs[1:], key=lambda r: r[0] - r[1])
        # 1. on the wire itself: the wire breaks around the text (──── name ───▶)
        for r0, r1, y in order:
            ly = y - lh / 2
            lx = r0 + 16
            for _ in range(40):
                if lx + lw + 2 * GAP > r1 - 16:
                    break
                hit = blocked(lx, ly, lw + 2 * GAP, lh, eid)
                if hit is None:
                    return lx, ly, True
                lx = max(hit + 6, lx + 4)
        for loose in (False, True):                 # 2. beside it: first clear of wires, then only of boxes / labels
            for r0, r1, y in order:
                for ly in (y - lh - 3, y + 4):      # above the wire, else below it
                    lx = r0 + 12
                    for _ in range(40):
                        if lx + lw > r1 - 8:
                            break
                        hit = blocked(lx, ly, lw, lh, eid, loose)
                        if hit is None:
                            return lx, ly, False
                        lx = max(hit + 6, lx + 4)
        if runs:                                    # a short last run: end the label at the target
            r0, r1, y = runs[-1]
            for ly in (y - lh - 1, y + 2):
                lx = r1 - lw - 8
                if blocked(lx, ly, lw, lh, eid, True) is None:
                    return lx, ly, False
        return None

    for eid, (pts, labs, moved) in paths.items():
        e = emap[eid]
        color, width, dash = EDGE[e["kind"]]
        mk = f"arr_{e['kind']}"
        defs.add((mk, color))
        d = hop_path(pts, [v for v in verticals_by_edge if v[3] != eid])
        da = f' stroke-dasharray="{dash}"' if dash else ""
        ms = f' marker-start="url(#{mk}_s)"' if e["both"] else ""
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da} marker-end="url(#{mk})"{ms}/>')
        for lx, ly, lw, lh, text in labs:
            spot = place(pts, lw, lh, eid)
            inline = False
            if spot:
                lx, ly, inline = spot
            w = lw + (2 * GAP if inline else 0)
            placed.append((lx, ly, lx + w, ly + lh))
            labels.append((lx, ly, w, lh, text, color, inline))
    for x, y, w, h, text, color, inline in labels:
        tc = "#333333" if color == "#333333" else color
        if inline:                                  # opaque: the wire visibly stops on both sides of the text
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#ffffff"/>')
            lines = text.split("\n")
            top = y + h / 2 - len(lines) * FS_SMALL * LINE / 2
            for i, s in enumerate(lines):
                out.append(t(x + GAP + 3, top + (i + 1) * FS_SMALL * LINE - 3, s, FS_SMALL, color=tc))
        else:
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#ffffff" fill-opacity="0.85"/>')
            for i, s in enumerate(text.split("\n")):
                out.append(t(x + 3, y + (i + 1) * FS_SMALL * LINE - 3, s, FS_SMALL, color=tc))


def draw_frames(p, nodes, out):
    """Dashed frames for ifdef / generate-if conditions, drawn after layout so they do not move
    the boxes: boxes of one column with the same condition and nothing between them share one."""
    cols = {}
    for nid, (x, y, w, h) in nodes.items():
        cols.setdefault(round(x), []).append((y, nid))
    for col in cols.values():
        col.sort()
        run = []
        for y, nid in col + [(None, None)]:
            title = p.nodes[nid].frame if nid else None
            if run and title == p.nodes[run[-1]].frame:
                run.append(nid)
                continue
            if run and p.nodes[run[0]].frame:
                xs = [nodes[i] for i in run]
                x0 = min(b[0] for b in xs) - 8
                x1 = max(b[0] + b[2] for b in xs) + 8
                y0 = min(b[1] for b in xs) - 24
                y1 = max(b[1] + b[3] for b in xs) + 7
                out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1-x0:.1f}" height="{y1-y0:.1f}" rx="6" '
                           f'fill="none" stroke="#888888" stroke-dasharray="6,4"/>')
                out.append(t(x0 + 8, y0 + 13, p.nodes[run[0]].frame, FS_SMALL, "bold", color="#555555"))
            run = [nid] if nid else []


def hop_path(pts, verticals):
    """SVG path of a wire; where a horizontal run crosses another wire's vertical run it hops over
    it with a small half circle."""
    d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for a, b in zip(pts, pts[1:]):
        if abs(a[1] - b[1]) < .5 and abs(a[0] - b[0]) > 2 * HOP + 4:
            y, step = a[1], (1 if b[0] > a[0] else -1)
            lo, hi = min(a[0], b[0]), max(a[0], b[0])
            xs = sorted({round(x, 1) for x, y0, y1, *_ in verticals
                         if lo + HOP + 2 < x < hi - HOP - 2 and y0 + 1 < y < y1 - 1}, reverse=step < 0)
            for x in xs:
                d.append(f"L{x - step * HOP:.1f},{y:.1f}")
                d.append(f"A{HOP},{HOP} 0 0 {1 if step > 0 else 0} {x + step * HOP:.1f},{y:.1f}")
        d.append(f"L{b[0]:.1f},{b[1]:.1f}")
    return " ".join(d)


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
    def near_mid(node, side, y):
        """Wires meet a box near the middle of its side: a lone wire within 10 px of the centre,
        a bundle of n wires within the span they would take centred there."""
        r = rects[node]
        n = len(ends.get((node, side), [])) or 1
        return abs(y - (r[1] + r[3]) / 2) <= max(10, PORT_GAP / 2 * (n - 1)) + .5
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
            if r[1] + 6 <= y <= r[3] - 6 and near_mid(node, side, y) and all(abs(v - y) > 10 for v in others) \
                    and not crosses(pts[0][0], pts[-1][0], y, rects, {e["a"], e["b"]}):
                ends[(node, side)] = others + [y]
                rec[0] = [[pts[0][0], y], [pts[-1][0], y]]
                rec[2] = True
                break
    def free(node, side, y, keep):
        return all(abs(v - y) > 10 for v in ends[(node, side)] if abs(v - keep) > .5)
    # 1a. both ends: when the two boxes share a height range, move both ends to one height in it
    def level_free(y, eid, x0, x1):
        for oid, (op, _, _) in paths.items():
            if oid == eid:
                continue
            for a, b in zip(op, op[1:]):
                if abs(a[1] - b[1]) < .5 and abs(a[1] - y) < 6 and min(a[0], b[0]) < x1 and max(a[0], b[0]) > x0:
                    return False
        return True
    M = 8

    def off_side(y, r):
        return not (r[1] + M <= y <= r[3] - M)
    # 0. an end on a box's corner: slide it inside along its vertical run, if it has one
    for eid, rec in paths.items():
        pts, e = rec[0], emap[eid]
        if e["a"] == e["b"] or len(pts) < 3:
            continue
        for i, j, node, side in ((0, 1, e["a"], "s"), (-1, -2, e["b"], "t")):
            r = rects[node]
            if abs(pts[i][1] - pts[j][1]) < .5 and off_side(pts[i][1], r):
                k = 2 if i == 0 else -3
                if abs(pts[j][0] - pts[k][0]) < .5:          # next run is vertical: it absorbs the move
                    y = min(max(pts[i][1], r[1] + M), r[3] - M)
                    ends[(node, side)] = [v for v in ends[(node, side)] if abs(v - pts[i][1]) > .5] + [y]
                    pts[i][1] = pts[j][1] = y
    for eid, rec in paths.items():
        pts, e = rec[0], emap[eid]
        if e["out"] != "EAST" or e["into"] != "WEST" or e["a"] == e["b"]:
            continue
        if len(pts) < 3 and not (off_side(pts[0][1], rects[e["a"]]) or off_side(pts[-1][1], rects[e["b"]])):
            continue
        ra, rb = rects[e["a"]], rects[e["b"]]
        lo, hi = max(ra[1], rb[1]) + M, min(ra[3], rb[3]) - M
        x0, x1 = pts[0][0], pts[-1][0]
        if lo > hi or x1 <= x0:
            continue
        cands = [pts[0][1], pts[-1][1], (lo + hi) / 2] + [lo + k * 4 for k in range(int((hi - lo) / 4) + 1)]
        for y in cands:
            if not (lo <= y <= hi):
                continue
            if free(e["a"], "s", y, pts[0][1]) and free(e["b"], "t", y, pts[-1][1]) \
                    and near_mid(e["a"], "s", y) and near_mid(e["b"], "t", y) \
                    and not crosses(x0, x1, y, rects, {e["a"], e["b"]}) and level_free(y, eid, x0, x1):
                ends[(e["a"], "s")] = [v for v in ends[(e["a"], "s")] if abs(v - pts[0][1]) > .5] + [y]
                ends[(e["b"], "t")] = [v for v in ends[(e["b"], "t")] if abs(v - pts[-1][1]) > .5] + [y]
                rec[0] = [[x0, y], [x1, y]]
                break
    # 1b. any path: a first (last) bend pair whose run stays level with the source (target) side
    #     is removed by moving the end along the side, when nothing is in the way
    changed = True
    while changed:
        changed = False
        for eid, rec in paths.items():
            pts, e = rec[0], emap[eid]
            if len(pts) >= 4 and e["out"] == "EAST" and abs(pts[0][1] - pts[1][1]) < .5 \
                    and abs(pts[1][0] - pts[2][0]) < .5:
                y, r = pts[2][1], rects[e["a"]]
                if r[1] + M <= y <= r[3] - M and near_mid(e["a"], "s", y) and free(e["a"], "s", y, pts[0][1]) \
                        and not crosses(pts[0][0], pts[3][0], y, rects, {e["a"], e["b"]}):
                    ends[(e["a"], "s")] = [v for v in ends[(e["a"], "s")] if abs(v - pts[0][1]) > .5] + [y]
                    rec[0] = [[pts[0][0], y]] + pts[3:]
                    changed = True
                    continue
            if len(pts) >= 4 and e["into"] == "WEST" and abs(pts[-1][1] - pts[-2][1]) < .5 \
                    and abs(pts[-2][0] - pts[-3][0]) < .5:
                y, r = pts[-3][1], rects[e["b"]]
                if r[1] + M <= y <= r[3] - M and near_mid(e["b"], "t", y) and free(e["b"], "t", y, pts[-1][1]) \
                        and not crosses(pts[-4][0], pts[-1][0], y, rects, {e["a"], e["b"]}):
                    ends[(e["b"], "t")] = [v for v in ends[(e["b"], "t")] if abs(v - pts[-1][1]) > .5] + [y]
                    rec[0] = pts[:-3] + [[pts[-1][0], y]]
                    changed = True
    # 2. vertical runs: one place per channel, next to the target side (go straight first, turn late)
    obst = list(rects.values())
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
        if right - TURN_GAP - (len(xs) - 1) * TURN_STEP < left + 10:
            continue
        for x, eid, i in segs:
            nx = right - TURN_GAP - (len(xs) - 1 - rank[round(x, 1)]) * TURN_STEP
            pts = paths[eid][0]
            pts[i][0] = pts[i + 1][0] = nx
    # 3. staircases: two vertical runs in the same direction joined by a short horizontal step
    #    become one vertical run, when the merged wire passes no box and lies on no other wire
    def clean(pts):
        out = []
        for q in pts:
            if out and abs(out[-1][0] - q[0]) < .5 and abs(out[-1][1] - q[1]) < .5:
                continue
            out.append(q)
            while len(out) >= 3:
                a, b2, c = out[-3], out[-2], out[-1]
                if (abs(a[0] - b2[0]) < .5 and abs(b2[0] - c[0]) < .5) or (abs(a[1] - b2[1]) < .5 and abs(b2[1] - c[1]) < .5):
                    out.pop(-2)
                else:
                    break
        return out

    def seg_ok(a, b2, eid, skip):
        if abs(a[1] - b2[1]) < .5:                              # horizontal
            lo, hi = sorted((a[0], b2[0]))
            if any(r[0] < hi and r[2] > lo and r[1] - 2 < a[1] < r[3] + 2 for k, r in rects.items() if k not in skip):
                return False
        else:
            lo, hi = sorted((a[1], b2[1]))
            if any(r[1] < hi and r[3] > lo and r[0] - 2 < a[0] < r[2] + 2 for k, r in rects.items() if k not in skip):
                return False
        for oid, (op, _, _) in paths.items():
            if oid == eid:
                continue
            for c, d in zip(op, op[1:]):
                if abs(a[1] - b2[1]) < .5 and abs(c[1] - d[1]) < .5 and abs(c[1] - a[1]) < 6:
                    if min(c[0], d[0]) < max(a[0], b2[0]) and max(c[0], d[0]) > min(a[0], b2[0]):
                        return False
                if abs(a[0] - b2[0]) < .5 and abs(c[0] - d[0]) < .5 and abs(c[0] - a[0]) < 6:
                    if min(c[1], d[1]) < max(a[1], b2[1]) and max(c[1], d[1]) > min(a[1], b2[1]):
                        return False
        return True
    for eid, rec in paths.items():
        e = emap[eid]
        skip = {e["a"], e["b"]}
        changed = True
        while changed:
            changed = False
            pts = clean(rec[0])
            rec[0] = pts
            for i in range(1, len(pts) - 3):
                p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
                if not (abs(p0[0] - p1[0]) < .5 and abs(p1[1] - p2[1]) < .5 and abs(p2[0] - p3[0]) < .5):
                    continue
                if (p1[1] - p0[1]) * (p3[1] - p2[1]) <= 0:
                    continue
                # A: first vertical runs all the way, then the horizontal at the lower level
                nxt = pts[i + 4] if i + 4 < len(pts) else None
                if nxt is not None and abs(nxt[1] - p3[1]) < .5:
                    q = [p0[0], p3[1]]
                    if seg_ok(p0, q, eid, skip) and seg_ok(q, nxt, eid, skip):
                        rec[0] = pts[:i + 1] + [q] + pts[i + 4:]
                        changed = True
                        break
                # B: the horizontal before goes on to the second vertical
                prv = pts[i - 1]
                if abs(prv[1] - p0[1]) < .5:
                    q = [p3[0], p0[1]]
                    if seg_ok(prv, q, eid, skip) and seg_ok(q, p3, eid, skip):
                        rec[0] = pts[:i] + [q] + pts[i + 3:]
                        changed = True
                        break
        rec[0] = clean(rec[0])


KIND_TEXT = [
    ("state", "狀態或模式（橘色標題列）"), ("table", "表格：欄位、位址、逐拍內容（藍色標題列）"),
    ("hier", "模組（還有子 instance）"), ("inst", "功能方塊"), ("logic", "本層邏輯"),
    ("port", "輸入／輸出"),
]
LINE_KIND_TEXT = [("bus", "資料"), ("ctrl", "控制、設定、查表"), ("loop", "狀態轉移、流程順序"),
                  ("apb", "APB"), ("sig", "其他訊號")]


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
        elif kind == "frame":
            out.append(f'<rect x="{sx}" y="{sy-2}" width="34" height="20" rx="4" fill="none" stroke="#888888" stroke-dasharray="5,3"/>')
        elif kind == "stack":
            for d in (6, 3, 0):
                out.append(f'<rect x="{sx+d}" y="{sy+3-d}" width="28" height="13" rx="2" fill="#ffffff" stroke="#555555"/>')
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


def grid_widths(panels, laid):
    """Second pass for grid panels: every box in a column gets the column's widest width."""
    for p, g in zip(panels, laid):
        cols = {}
        for ch in g.get("children", []):
            if ch["id"] in p.nodes and p.nodes[ch["id"]].kind != "port":
                cols.setdefault(round(ch["x"]), []).append(ch["id"])
        for ids in cols.values():
            w = max(p.nodes[i].w for i in ids)
            for i in ids:
                p.widths[i] = w


def render_all(figs):
    """{name: [Panel, ...]} -> {name: SVG text}, with one layout run for everything (two for grids)."""
    names = sorted(figs)
    elk = [p for n in names for p in figs[n] if not p.symbol]
    grids = [p for p in elk if p.grid]
    if grids:
        grid_widths(grids, layout([p.elk() for p in grids]))
    graphs = [p.elk() for p in elk]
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
