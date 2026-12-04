"""Block diagrams laid out left to right with right-angle wiring.

A figure is a list of panels stacked top to bottom. Each panel is a `Panel`: boxes (instances,
ports, FSM states, tables, notes), optional dashed groups, and edges. The Eclipse Layout Kernel
(elkjs, run through tools/elk_layout.js) places the boxes in columns that follow the data flow
and routes every edge with horizontal and vertical segments only; this module sizes the boxes
before layout and draws the SVG afterwards.

Used by gen_blocks.py (generated block views) and blocks_detail.py (hand-written details).
"""
import json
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
    def __init__(self, nid, kind, title, lines, table, url, group, col, width, align):
        self.id, self.kind, self.title, self.lines = nid, kind, title, list(lines)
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
        ws += [text_w(l.lstrip("!~"), FS_SMALL if self.kind != "port" else FS) for l in self.lines]
        self.w = max([self.min_w] + [x + 2 * PAD_X for x in ws]) + (16 if self.kind == "logic" else 0)
        n_title = 1 if self.title else 0
        head = FS * LINE + 2 * PAD_Y if (n_title and STYLE[self.kind][2]) else FS * LINE * n_title
        self.head = head
        self.h = head + len(self.lines) * FS_SMALL * LINE + 2 * PAD_Y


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
    return c.lstrip("!~*")


class Panel:
    """One laid-out graph. `strict` keeps the given top-to-bottom order of the boxes."""

    def __init__(self, title=None, strict=False, spacing=None):
        self.title, self.strict = title, strict
        self.spacing = spacing or {}
        self.nodes, self.groups, self.edges = {}, {}, []

    def node(self, nid, title="", lines=(), kind="inst", table=None, url=None, group=None, col=None,
             width=0, align="center"):
        self.nodes[nid] = Node(nid, kind, title, lines, table, url, group, col, width, align)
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
            "elk.layered.nodePlacement.strategy": "BRANDES_KOEPF",
            "elk.layered.nodePlacement.bk.fixedAlignment": "BALANCED",
            "elk.layered.considerModelOrder.strategy": "NODES_AND_EDGES",
            "elk.layered.crossingMinimization.forceNodeModelOrder": "true" if self.strict else "false",
            "elk.spacing.nodeNode": "22", "elk.layered.spacing.nodeNodeBetweenLayers": "46",
            "elk.layered.spacing.edgeNodeBetweenLayers": "16", "elk.layered.spacing.edgeEdgeBetweenLayers": "9",
            "elk.spacing.edgeEdge": "9", "elk.spacing.edgeNode": "14", "elk.spacing.edgeLabel": "2",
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
    if s.startswith("!"):
        return s[1:], "#b03030"
    if s.startswith("~"):
        return s[1:], "#777777"
    return s, "#222222"


def draw_node(n, x, y, out):
    fill, stroke, head = STYLE[n.kind]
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
    nodes, origin = {}, {"root": (ox, oy)}

    def walk(c, ax, ay, depth):
        for ch in c.get("children", []):
            x, y = ax + ch["x"], ay + ch["y"]
            if ch["id"].startswith("g:"):
                origin[ch["id"]] = (x, y)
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
    labels = []
    for je in g.get("edges", []):
        e = emap[je["id"]]
        ox, oy = origin[je.get("container", "root")]
        color, width, dash = EDGE[e["kind"]]
        mk = f"arr_{e['kind']}"
        defs.add((mk, color))
        for s in je.get("sections", []):
            pts = [s["startPoint"]] + s.get("bendPoints", []) + [s["endPoint"]]
            d = "M" + " L".join(f"{ox+q['x']:.1f},{oy+q['y']:.1f}" for q in pts)
            da = f' stroke-dasharray="{dash}"' if dash else ""
            ms = f' marker-start="url(#{mk}_s)"' if e["both"] else ""
            out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da} marker-end="url(#{mk})"{ms}/>')
        for lab in je.get("labels", []):
            labels.append((ox + lab["x"], oy + lab["y"], lab["width"], lab["height"], lab["text"], color))
    for x, y, w, h, text, color in labels:
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#ffffff" fill-opacity="0.85"/>')
        for i, s in enumerate(text.split("\n")):
            out.append(t(x + 3, y + (i + 1) * FS_SMALL * LINE - 3, s, FS_SMALL, color="#333333" if color == "#333333" else color))


def render_all(figs):
    """{name: [Panel, ...]} -> {name: SVG text}, with one layout run for everything."""
    names = sorted(figs)
    graphs = [p.elk() for n in names for p in figs[n]]
    laid = iter(layout(graphs))
    return {n: svg(figs[n], [next(laid) for _ in figs[n]]) for n in names}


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
