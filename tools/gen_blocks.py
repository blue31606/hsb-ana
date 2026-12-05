#!/usr/bin/env python3
"""Instance-level block diagrams (docs/blocks/) generated from the RTL.

Walks the instance tree from HOLOLINK_top at the pinned commit. Every module that
instantiates something gets one Markdown page with a Graphviz diagram whose nodes are
its instances (instance name + module) and whose edges are inferred from the port
connections:

  - a net driven by an output port of one instance and read by an input port of another
    is an edge; continuous assigns in the parent (assign a = f(b, ...)) are followed up
    to 3 steps, logic inside always blocks is not, so a path through a register of the
    parent itself does not show up as an edge;
  - nets that reach more than FANOUT instances (times, enables, init_done) are listed
    under the diagram instead of drawn, unless they are axis or APB; clocks and resets are left out;
  - the signals of one edge are named by kind: axis (AXI-Stream: *axis*, *_t{valid,data,
    last,keep,user,ready}), APB (*apb*), otherwise the net names; tready, which runs the
    other way, is folded into the axis edge it belongs to;
  - ports of the module itself become the input / output nodes of the page.

Instances inside a generate for loop, a generate if / else or an `ifdef are marked, and the
table under each diagram gives the block, the condition and a permalink to the line.
Assertion checkers (axis_checker, assert_*) are listed but not drawn.

Pages: docs/blocks/README.md is HOLOLINK_top (the top view); each child of HOLOLINK_top
that has instances of its own gets a directory docs/blocks/<module>/ whose README.md is
that module, with one more page per module below it; modules under lib_axis/, lib_apb/
and misc/ go to docs/blocks/lib/. A module used in several places has one page, in the
directory where it is first reached, and the other places link to it.

Each diagram is an SVG next to its page, laid out left to right with right-angle wiring by
tools/blockdraw.py (Eclipse Layout Kernel through node + elkjs). Detail diagrams drawn by hand
in tools/blocks_detail.py (listed under "details" in tools/blocks_notes.py) are drawn the same
way. The check compares the Markdown, and the SVGs too when node and elkjs are installed
(otherwise only that every SVG exists).

Usage:  python3 tools/gen_blocks.py <path-to-holoscan-sensor-bridge> [--write]
  --write  rewrite docs/blocks/ and render the SVGs (files that are no longer generated are
           removed); without it, only check that docs/blocks/ is current (exit 1 if not)
"""
import json
import re
import sys
from collections import defaultdict, OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scan_ports import balanced, split_top, strip  # noqa: E402
from blocks_notes import NOTES, CATEGORIES  # noqa: E402
from blockdraw import Panel, render_all, available  # noqa: E402
from blocks_detail import DETAILS  # noqa: E402

SHA = "41cecaa81ab906a55e7ec22e5e6989f7e602a4c8"
URL = f"https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/{SHA}/"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "blocks"
TOP = "HOLOLINK_top"
LIB_DIRS = ("lib_axis", "lib_apb", "misc")
FANOUT = 4          # nets reaching more instances than this are listed, not drawn
ASSIGN_DEPTH = 3
LOGIC = ("LOGIC", "本層邏輯")

AXIS = re.compile(r"axis|_?t(valid|data|last|keep|user|ready|strb|id|dest)\b|_t(valid|data|last|keep|user|ready)_", re.I)
APB = re.compile(r"apb_?(m2s|s2m)|_m2s|_s2m|\bp(addr|wdata|rdata|sel|enable|ready|write|slverr|serr)\b", re.I)
CLKRST = re.compile(r"(^|_)(clk|clock|rst|rstn|reset|resetn|rst_n|aresetn|srst)(_|$)|clk$|rst$", re.I)
KEYWORDS = set("""assign begin end if else for case endcase default logic wire reg input output inout
    signed unsigned int integer genvar localparam parameter generate endgenerate module endmodule
    always always_ff always_comb posedge negedge or and not typedef struct packed enum function
    endfunction return automatic var bit byte""".split())


# ---------------------------------------------------------------------------------------
# parsing
# ---------------------------------------------------------------------------------------

def mask_strings(text):
    return re.sub(r'"[^"\n]*"', lambda m: '"' + " " * (len(m.group(0)) - 2) + '"', text)


class Module:
    def __init__(self, name, path, text, start, end, ports, line0):
        self.name, self.path, self.text = name, path, text
        self.start, self.end = start, end          # body span in text
        self.ports = ports                         # name -> dir
        self.line0 = line0
        self.insts = []


class Inst:
    def __init__(self, parent, mod, name, conns, line, ctx, pos):
        self.parent, self.mod, self.name = parent, mod, name
        self.conns, self.line, self.ctx, self.pos = conns, line, ctx, pos


def parse(files):
    mods = OrderedDict()
    texts = {}
    for f in files:
        raw = f.read_text(errors="replace")
        # comments are blanked (not removed) so that line numbers stay exact
        text = mask_strings(blank_comments(raw))
        texts[f] = text
        for m in re.finditer(r"\bmodule\s+(\w+)\s*", text):
            name = m.group(1)
            i = m.end()
            while True:
                im = re.match(r"\s*import\s+[^;]*;\s*", text[i:])
                if not im:
                    break
                i += im.end()
            if text[i:i + 1] == "#":
                i = balanced(text, text.index("(", i))
                while text[i].isspace():
                    i += 1
            if text[i:i + 1] != "(":
                continue
            pend = balanced(text, i)
            ports, cur = {}, None
            for tok in split_top(text[i + 1:pend - 1]):
                d = re.search(r"\b(input|output|inout)\b", tok)
                if d:
                    cur = d.group(1)
                names = re.findall(r"([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)*$", tok.strip())
                if names and cur:
                    ports[names[0]] = cur
            em = re.search(r"\bendmodule\b", text[pend:])
            end = pend + em.start() if em else len(text)
            if name not in mods:
                mods[name] = Module(name, f, text, pend, end, ports, text[:m.start()].count("\n") + 1)
    return mods


def blank_comments(text):
    def keep_nl(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"/\*.*?\*/", keep_nl, text, flags=re.S)
    return re.sub(r"//[^\n]*", keep_nl, text)


def context_at(text, start, pos):
    """Generate / ifdef blocks that are open at text[pos] (module body starts at start)."""
    stack = []
    tok = re.compile(r"`(ifdef|ifndef)\s+(\w+)|`(else|elsif)\b\s*(\w*)|`endif\b|"
                     r"\bbegin\b(?:\s*:\s*(\w+))?|\bend\b")
    for m in tok.finditer(text, start, pos):
        g = m.group(0)
        if m.group(1):
            stack.append({"kind": "ifdef", "label": ("" if m.group(1) == "ifdef" else "!") + m.group(2)})
        elif m.group(3):
            for k in range(len(stack) - 1, -1, -1):
                if stack[k]["kind"] == "ifdef":
                    lab = stack[k]["label"]
                    stack[k]["label"] = (lab[1:] if lab.startswith("!") else "!" + lab) if m.group(3) == "else" \
                        else m.group(4)
                    break
        elif g.startswith("`endif"):
            for k in range(len(stack) - 1, -1, -1):
                if stack[k]["kind"] == "ifdef":
                    del stack[k]
                    break
        elif g.startswith("begin"):
            before = text[max(start, m.start() - 400):m.start()]
            item = {"kind": "block", "label": m.group(5) or ""}
            fm = re.search(r"\bfor\s*\(([^;]*);([^;]*);[^)]*\)\s*$", before)
            if fm:
                item["kind"] = "for"
                item["cond"] = " ".join(fm.group(2).split()).replace("`", "")
            else:
                im = None
                for im in re.finditer(r"\bif\s*\(", before):
                    pass
                if im is not None:
                    close = balanced(before, im.end() - 1)
                    if not before[close:].strip():
                        item["kind"] = "if"
                        item["cond"] = " ".join(before[im.end():close - 1].split()).replace("`", "")
                if item["kind"] == "block" and re.search(r"\belse\s*$", before):
                    item["kind"] = "else"
            stack.append(item)
        else:  # end
            for k in range(len(stack) - 1, -1, -1):
                if stack[k]["kind"] != "ifdef":
                    del stack[k]
                    break
    return [s for s in stack if s["kind"] in ("for", "if", "else", "ifdef")]


def find_instances(mods):
    names = "|".join(sorted(mods, key=len, reverse=True))
    rx = re.compile(r"(?<![\w.`])(" + names + r")\b\s*(#\s*\()?")
    for mod in mods.values():
        text = mod.text
        for m in rx.finditer(text, mod.start, mod.end):
            cname = m.group(1)
            i = m.end()
            if m.group(2):
                i = balanced(text, i - 1)
            im = re.match(r"\s*([A-Za-z_]\w*)\s*(\[[^\]]*\])?\s*\(", text[i:])
            if not im:
                continue
            iname = im.group(1)
            if iname in KEYWORDS:
                continue
            p0 = i + im.end() - 1
            p1 = balanced(text, p0)
            body = text[p0 + 1:p1 - 1]
            if not re.search(r"\.\w+\s*\(", body) and not body.strip() == "":
                continue
            conns = {}
            for t in split_top(body):
                cm = re.match(r"\s*\.(\w+)\s*\((.*)\)\s*$", t, flags=re.S)
                if cm:
                    conns[cm.group(1)] = " ".join(cm.group(2).split())
            line = text[:i + im.start(1)].count("\n") + 1
            inst = Inst(mod, mods[cname], iname, conns, line, context_at(text, mod.start, m.start()), m.start())
            inst.mline = text[:m.start()].count("\n") + 1
            mod.insts.append(inst)


# ---------------------------------------------------------------------------------------
# connectivity
# ---------------------------------------------------------------------------------------

def params_of(mod):
    seg = mod.text[text_module_start(mod):mod.end]
    names = set()
    for st in re.finditer(r"\b(?:parameter|localparam)\b([^;]*?)(?:;|\)\s*\()", seg, re.S):
        names |= set(re.findall(r"([A-Za-z_]\w*)\s*=", st.group(1)))
    for g in re.finditer(r"\bgenvar\s+([^;]+);", seg):
        names |= set(re.findall(r"[A-Za-z_]\w*", g.group(1)))
    names |= set(re.findall(r"\bfor\s*\(\s*(?:genvar\s+|int\s+|integer\s+)?([A-Za-z_]\w*)\s*=", seg))
    return names


def text_module_start(mod):
    m = re.search(r"\bmodule\s+" + re.escape(mod.name) + r"\b", mod.text)
    return m.start() if m else 0


def nets_in(expr, params):
    e = re.sub(r"\d*'[sS]?[bBdDhHoO][0-9a-fA-F_xXzZ]+|'[01xXzZ]", " ", expr)
    e = re.sub(r"\$\w+\s*\(", "(", e)
    e = re.sub(r"\b\w+::\w+", " ", e)
    while True:                                   # drop indexes, innermost first
        e2 = re.sub(r"\[[^\[\]]*\]", "", e)
        if e2 == e:
            break
        e = e2
    e = re.sub(r"\.\w+", "", e)                   # struct fields
    out = []
    for m in re.finditer(r"[A-Za-z_]\w*", e):
        n = m.group(0)
        after = e[m.end():m.end() + 2].lstrip()
        if n in KEYWORDS or n in params or after.startswith("("):
            continue
        if CLKRST.search(n):
            continue
        out.append(n)
    return out


def assigns(mod, params):
    """lhs net -> set of rhs nets, for continuous assigns in the module body."""
    seg = mod.text[mod.start:mod.end]
    der = defaultdict(set)
    for m in re.finditer(r"\bassign\s+(.+?)\s*=(?!=)\s*(.+?);", seg, re.S):
        lhs = nets_in(m.group(1), params)
        rhs = nets_in(m.group(2), params)
        for r in rhs:
            for l in lhs:
                if r != l:
                    der[r].add(l)
    return der


def kind_of(port, net):
    s = port + " " + net
    if APB.search(s):
        return "APB"
    if AXIS.search(port) or AXIS.search(net):
        return "axis"
    return "sig"


def edge_kind(p, n, q, m):
    ks, kd = kind_of(p, n), kind_of(q, m)
    if "APB" in (ks, kd):
        return "APB"
    return ks if ks == kd else "sig"


def logic_text(mod):
    """Module body with instance port lists removed: what its own always / assign logic uses."""
    seg = mod.text[mod.start:mod.end]
    for inst in sorted(mod.insts, key=lambda i: -i.pos):
        a = inst.pos - mod.start
        i = seg.find("(", seg.find(inst.name, a))
        if i < 0:
            continue
        seg = seg[:a] + seg[balanced(seg, i):]
    return set(re.findall(r"[A-Za-z_]\w*", seg))


def connectivity(mod):
    params = params_of(mod)
    der = assigns(mod, params)
    drawn = [i for i in mod.insts if not is_assert(i)]
    src = defaultdict(list)       # net -> [(node, port)]
    dst = defaultdict(list)
    for inst in drawn:
        for p, expr in inst.conns.items():
            d = inst.mod.ports.get(p)
            if d is None:
                continue
            for n in nets_in(expr, params):
                if d == "output":
                    src[n].append((inst, p))
                elif d == "input":
                    dst[n].append((inst, p))
    for p, d in mod.ports.items():
        if CLKRST.search(p):
            continue
        if d == "input":
            src[p].append((("IN", group_port(p)), p))
        elif d == "output":
            dst[p].append((("OUT", group_port(p)), p))

    edges = defaultdict(list)     # (a, b) -> [(kind, a_port, b_port, net)]
    wide = {}
    used = logic_text(mod)
    driven = set()
    for n, outs in sorted(src.items(), key=lambda x: x[0]):
        reach, frontier = {n}, {n}
        for _ in range(ASSIGN_DEPTH):
            frontier = {y for x in frontier for y in der.get(x, ())} - reach
            reach |= frontier
        driven |= reach
        loads = [(b, q, m) for m in sorted(reach) for b, q in dst.get(m, [])]
        targets = {key(b) for b, q, m in loads}
        for a, p in outs:
            ts = targets - {key(a)}
            if len(ts) > FANOUT and kind_of(p, n) == "sig":
                wide[n] = (a, len(ts))
                continue
            for b, q, m in loads:
                if key(b) == key(a):
                    continue
                edges[(key(a), key(b))].append((edge_kind(p, n, q, m), p, q, m))
            if not ts and n in used:
                # read only by this module's own logic
                edges[(key(a), LOGIC)].append((kind_of(p, n), p, "", n))
    for m, ins in sorted(dst.items()):
        if m in driven or m not in used:
            continue
        for b, q in ins:
            edges[(LOGIC, key(b))].append((kind_of(q, m), "", q, m))
    # tready (axis) and *_s2m (APB) run against the bundle: drop them where the forward
    # edge of the same bundle is drawn, or where one end is a port of this module
    folded = defaultdict(list)
    def rev(p, q, m):
        return re.search(r"tready|s2m", p + " " + q + " " + m, re.I)
    for (a, b), lst in edges.items():
        for k, p, q, m in lst:
            if not rev(p, q, m):
                folded[(a, b)].append((k, p, q, m))
    for (a, b), lst in edges.items():
        for k, p, q, m in lst:
            if not rev(p, q, m):
                continue
            if any(not rev(*x[1:]) for x in edges.get((b, a), [])):
                continue
            if isinstance(a, tuple) or isinstance(b, tuple):
                continue
            folded[(a, b)].append(("sig", p, q, m))       # a lone tready / response
    # an APB fan-out from one node (the interconnect) is listed, not drawn
    apb_out = defaultdict(list)
    for (a, b), lst in folded.items():
        if all(k == "APB" for k, *_ in lst):
            apb_out[a].append(b)
    fan = {}
    for a, bs in apb_out.items():
        if len(bs) > FANOUT:
            fan[a] = bs
            for b in bs:
                del folded[(a, b)]
    return drawn, folded, wide, fan


def key(node):
    return node if isinstance(node, tuple) else id(node)


def group_port(p):
    g = re.sub(r"(_t(valid|data|last|keep|user|ready|strb|id|dest)|_(tvalid|tdata|tlast|tkeep|tuser|tready))$", "", p)
    if g != p:
        return g + "_*"
    if APB.search(p):
        return "APB"
    return "其他"


def is_assert(inst):
    return inst.mod.name == "axis_checker" or inst.name.startswith("assert")


# ---------------------------------------------------------------------------------------
# pages
# ---------------------------------------------------------------------------------------

def is_lib(mod):
    return any(part in LIB_DIRS for part in mod.path.parts)


def rel_src(mod):
    return "fpga/" + str(mod.path).split("/fpga/", 1)[1]


def plan_pages(mods):
    """module name -> page path (relative to docs/blocks), in DFS order from TOP.

    Each child of TOP that has instances gets a directory. Below that, a module reached
    from one directory only gets a page there; a module under lib_axis/, lib_apb/ or misc/,
    or one reached from several directories, gets a page in lib/."""
    top = mods[TOP]
    owners = defaultdict(set)

    def mark(m, owner, seen):
        for inst in m.insts:
            c = inst.mod
            if c.insts and (c.name, owner) not in seen:
                seen.add((c.name, owner))
                owners[c.name].add(owner)
                mark(c, owner, seen)

    heads = []
    for inst in top.insts:
        if inst.mod.insts and inst.mod.name not in heads and not is_lib(inst.mod):
            heads.append(inst.mod.name)
    for h in heads:
        mark(mods[h], h, set())
    pages = OrderedDict()
    pages[TOP] = Path("README.md")
    for h in heads:
        pages[h] = Path(h) / "README.md"

    def visit(m, owner):
        for inst in m.insts:
            c = inst.mod
            if not c.insts or c.name in pages:
                continue
            if is_lib(c) or len(owners[c.name]) > 1:
                pages[c.name] = Path("lib") / f"{c.name}.md"
            else:
                pages[c.name] = Path(owner) / f"{c.name}.md"
            visit(c, owner)

    for h in heads:
        visit(mods[h], h)
    # a module without instances still gets a page when it has detail diagrams
    used = {i.mod.name for n in pages for i in mods[n].insts}
    for name, note in NOTES.items():
        if note.get("details") and name in mods and name not in pages and name in used:
            pages[name] = Path("lib") / f"{name}.md"
    return pages


def link(from_page, to_page):
    a = Path("docs/blocks") / from_page
    b = Path("docs/blocks") / to_page
    up = len(a.parent.parts)
    common = 0
    for x, y in zip(a.parent.parts, b.parent.parts):
        if x != y:
            break
        common += 1
    return "/".join([".."] * (up - common) + list(b.parts[common:]))


def module_doc(name, docs):
    if name == TOP:
        return ROOT / "docs" / "architecture" / "overview.md"
    for p in docs:
        if p.stem == name:
            return p
    for p, text in docs.items():
        head = "\n".join(text.split("\n")[:3])
        if re.search(r"`" + re.escape(name) + r"`", head):
            return p
    best, n = None, 2
    for p, text in docs.items():
        c = len(re.findall(r"`" + re.escape(name) + r"`", text))
        if c > n:
            best, n = p, c
    return best


def ctx_text(ctx):
    out = []
    for c in ctx:
        if c["kind"] == "for":
            out.append((f"for `{c['label']}`" if c['label'] else "for") + f"（{c['cond']}）")
        elif c["kind"] == "if":
            out.append((f"if `{c['label']}`" if c['label'] else "if") + f"（{c['cond']}）")
        elif c["kind"] == "else":
            out.append(f"else `{c['label']}`" if c['label'] else "else")
        else:
            out.append(f"`ifdef {c['label']}`".replace("`ifdef !", "`ifndef "))
    return "；".join(out)


def esc(s):
    return s.replace('"', "#quot;").replace("|", "#124;").replace("<", "#lt;").replace(">", "#gt;")


AXIS_FIELD = re.compile(r"_?t(data|keep|last|valid|user|ready|dest|id|strb)$")
APB_FIELD = re.compile(r"_?(m2s|s2m|p(addr|wdata|rdata|sel|enable|write|ready|slverr|prot|strb))$")


def bus_names(nets, field):
    names = sorted({field.sub("", m) or m for m in nets})
    return "、".join(n + "_*" for n in names[:2]) + (f" 等 {len(names)} 組" if len(names) > 2 else "")


def extras(nets):
    nets = sorted(nets)
    if not nets:
        return ""
    return "＋" + ("、".join(nets) if len(nets) <= 2 else f"{nets[0]} 等 {len(nets)} 條")


def label_of(lst, sep="<br/>"):
    """Edge label: the bus by name (the common part of its nets), then other signals by name."""
    for kind, field in (("axis", AXIS_FIELD), ("APB", APB_FIELD)):
        bus = {m for k, p, q, m in lst if k == kind}
        if bus:
            other = {m for k, p, q, m in lst if k != kind}
            name = bus_names(bus, field) if kind == "axis" else "APB"
            return name + (sep + extras(other) if other else "")
    nets = sorted({m for k, p, q, m in lst})
    if len(nets) <= 2:
        return "、".join(nets)
    return f"{nets[0]} 等 {len(nets)} 條"


def loop_bound(cond):
    m = re.search(r"<=?\s*(.+)$", cond)
    return m.group(1).strip() if m else cond


def ctx_title(c, note, names):
    modes = note.get("modes", {})
    for k in [c["label"]] + names:
        if k and k in modes:
            return modes[k]
    if c["kind"] == "for":
        return (f"{c['label']} " if c["label"] else "") + f"× {loop_bound(c['cond'])}"
    if c["kind"] == "if":
        return f"if {c['cond']}"
    if c["kind"] == "else":
        return f"else {c['label']}".strip()
    return ("ifndef " + c["label"][1:]) if c["label"].startswith("!") else "ifdef " + c["label"]


def split_logic(edges, note):
    """Route the parent-logic end of each edge to a named logic block of the notes."""
    blocks = note.get("logic", [])
    default = note.get("default", "本層邏輯")

    def block(net):
        for b in blocks:
            if b.get("nets") and re.search(b["nets"], net):
                return ("LOGIC", b["id"])
        return LOGIC
    out = defaultdict(list)
    for (a, b), lst in edges.items():
        for item in lst:
            a2 = block(item[3]) if a == LOGIC else a
            b2 = block(item[3]) if b == LOGIC else b
            if a2 != b2:
                out[(a2, b2)].append(item)
    labels = {("LOGIC", b["id"]): b for b in blocks}
    labels[LOGIC] = {"id": "logic", "label": default}
    return out, labels


REPO = "https://github.com/blue31606/hsb-ana/blob/main/docs/blocks/"


def block_panel(mod, drawn, edges, note, labels, pages):
    """The module's block view: one left-to-right panel with the axis / APB / control edges,
    and under it the instances that have none of those (their signals are in the table)."""
    titles = {}
    for inst in drawn:
        for d in range(len(inst.ctx)):
            pk = tuple((c["kind"], c["label"], c.get("cond", "")) for c in inst.ctx[:d + 1])
            if pk not in titles:
                inside = [i.name for i in drawn
                          if tuple((c["kind"], c["label"], c.get("cond", "")) for c in i.ctx[:d + 1]) == pk]
                titles[pk] = ctx_title(inst.ctx[d], note, inside)
    nid = {}
    io = sorted({k for e in edges for k in e if isinstance(k, tuple) and k[0] in ("IN", "OUT")})
    for n, k in enumerate(io):
        nid[k] = f"p{n}"
    used = [k for k in labels if any(k in e for e in edges) or
            any(l[0] == labels[k]["id"] or l[1] == labels[k]["id"] for l in note.get("links", []))]
    for k in used:
        nid[k] = "lg_" + labels[k]["id"]
    for n, inst in enumerate(drawn):
        nid[id(inst)] = f"n{n}"
    wires, sigs = [], []
    for (a, b), lst in sorted(edges.items(), key=lambda e: (str(nid.get(e[0][0])), str(nid.get(e[0][1])))):
        kinds = {k for k, *_ in lst}
        if a not in nid or b not in nid:
            continue
        if kinds == {"sig"}:
            if not any(isinstance(x, tuple) and x[0] in ("IN", "OUT") and x[1] == "其他" for x in (a, b)):
                sigs.append((-len({m for *_, m in lst}), nid[a], nid[b], label_of(lst, "\n")))
            continue
        kind = "bus" if "axis" in kinds else "apb"
        wires.append((nid[a], nid[b], label_of(lst).replace("<br/>", "\n"), kind, False))
    # Other signals are listed in the table. One is drawn only where it is what joins two parts of
    # the drawing that the axis / APB edges leave apart (a spanning forest, widest nets first).
    root = {}

    def find(x):
        while root.get(x, x) != x:
            x = root[x]
        return x
    for a, b, *_ in wires:
        root[find(a)] = find(b)
    for _, a, b, lab in sorted(sigs):
        if find(a) != find(b):
            root[find(a)] = find(b)
            wires.append((a, b, lab, "sig", False))
    by_name = {i.name: nid[id(i)] for i in drawn}
    for x, y, lab, *arrow in note.get("links", []):
        ex = nid.get(("LOGIC", x)) or by_name.get(x)
        ey = nid.get(("LOGIC", y)) or by_name.get(y)
        if ex and ey:
            wires.append((ex, ey, lab, "ctrl", bool(arrow and arrow[0] == "<-->")))
    wired = {w[0] for w in wires} | {w[1] for w in wires}
    main = Panel()
    rest = Panel("沒有 axis / APB 連線的 instance 與本層邏輯（訊號見下方「連線明細」）",
                 spacing={"elk.algorithm": "rectpacking", "elk.hierarchyHandling": "SEPARATE_CHILDREN",
                          "elk.aspectRatio": "6", "elk.spacing.nodeNode": "16"})
    groups, cats_used = {}, set()

    def group_for(p, path):
        parent = None
        for d in range(len(path)):
            key = (id(p),) + path[:d + 1]
            if key not in groups:
                last = path[d]
                title = last[1] if last[0] == "note" else titles.get(path[:d + 1], "")
                groups[key] = p.group(f"g{len(groups)}", title, parent)
            parent = groups[key]
        return parent
    for k in io:
        if k[0] == "IN" and nid[k] in wired:
            main.node(nid[k], k[1], kind="port")
    for k in used:
        b = labels[k]
        p = main if nid[k] in wired else rest
        path = (("note", b["group"]),) if b.get("group") else ()
        lines = b["label"].split("<br/>")
        p.node(nid[k], lines[0], lines[1:], kind="logic", group=group_for(p, path))
    for inst in drawn:
        k = nid[id(inst)]
        p = main if k in wired else rest
        path = tuple((c["kind"], c["label"], c.get("cond", "")) for c in inst.ctx)
        hier = bool(inst.mod.insts)
        url = REPO + str(pages[inst.mod.name]) if inst.mod.name in pages else None
        cat = category(inst.mod.name)
        cats_used.add(cat)
        p.node(k, inst.name, ["~" + inst.mod.name], kind="hier" if hier else "inst", url=url, group=group_for(p, path),
               color=CAT_COLOR[cat])
    for k in io:
        if k[0] == "OUT" and nid[k] in wired:
            main.node(nid[k], k[1], kind="port")
    for a, b, lab, kind, both in wires:
        main.edge(a, b, lab, kind, both=both, priority=10 if kind == "bus" else None)
    panels = [p for p in (main, rest) if p.nodes]
    kinds_used = {w[3] for w in wires}
    marks = any(n.url and n.kind == "inst" for p in panels for n in p.nodes.values())
    panels[-1].legend = (
        [("box", CAT_COLOR[c], c) for c, *_ in CATEGORIES if c in cats_used] +
        [("hier", None, "雙框：還有子 instance（可點）")] +
        ([("mark", None, "右上角三角：有細節頁（可點）")] if marks else []) +
        ([("logic", None, "本層 always / assign 邏輯")] if used else []) +
        [("port", None, "本模組的埠")] +
        [("line", k, LINE_TEXT[k]) for k in ("bus", "apb", "ctrl", "sig") if k in kinds_used])
    return panels


CAT_COLOR = {c: (fill, stroke) for c, fill, stroke, _ in CATEGORIES}
LINE_TEXT = {"bus": "axis（標籤是 bus 名稱，＋後面是同一對方塊間的其他訊號）", "apb": "APB",
             "ctrl": "人工註解的控制關係", "sig": "其他訊號（只在它是兩部分間唯一的連接時畫）"}


def category(module):
    for c, _f, _s, rx in CATEGORIES:
        if re.match(rx, module):
            return c


def figure(stem, alt):
    return [f"[![{alt}]({stem}.svg)]({stem}.svg)", "",
            "點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。", ""]


def render(mod, mods, pages, docs):
    page = pages[mod.name]
    drawn, edges, wide, fan = connectivity(mod)
    note = NOTES.get(mod.name, {})
    edges, labels = split_logic(edges, note)
    src = rel_src(mod)
    nlines = mod.text.count("\n") + 1
    out = [f"# `{mod.name}`", ""]
    parents = []
    for m in mods.values():
        for inst in m.insts:
            if inst.mod is mod and m.name in pages:
                parents.append((m.name, inst.name))
    head = [f"原始碼：[`{src}`]({URL}{src})（{nlines} 行）。"]
    if parents:
        seen = OrderedDict()
        for pm, iname in parents:
            seen.setdefault(pm, []).append(iname)
        head.append("上層：" + "、".join(f"[`{pm}`]({link(page, pages[pm])})（{'、'.join('`' + x + '`' for x in xs)}）"
                                       for pm, xs in seen.items()) + "。")
    d = module_doc(mod.name, docs)
    if d:
        head.append(f"行為說明見 [{Path(d).stem}]({link(page, Path('..') / d.relative_to(ROOT / 'docs'))})。")
    out += ["".join(head), ""]
    if note.get("intro"):
        out += [note["intro"], ""]
    dot = None
    if drawn:
        dot = block_panel(mod, drawn, edges, note, labels, pages)
        out += figure(page.stem, f"{mod.name} block view")
    for d in note.get("details", []):
        out += [f"## 細節：{d['title']}", "", d["text"], ""] + figure(d["file"], d["title"])
    if note.get("details"):
        out += ["## Instance 與連線", ""]
    if wide:
        items = []
        for n, (a, cnt) in sorted(wide.items()):
            who = a[1] if isinstance(a, tuple) else a.name
            items.append(f"`{n}`（{who} → {cnt} 個）")
        out += ["連到多個 instance、沒有畫出的訊號：" + "、".join(items) + "。", ""]
    name_of = {id(i): i.name for i in drawn}
    for a, bs in fan.items():
        who = a[1] if isinstance(a, tuple) else name_of.get(a, "?")
        tg = [b[1] + "（埠）" if isinstance(b, tuple) else name_of.get(b, "?") for b in bs]
        out += [f"APB 由 `{who}` 接到 {len(tg)} 個 instance（不畫）：" + "、".join(f"`{t}`" for t in tg) + "。", ""]
    out += ["| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |", "|---|---|---|---|---|"]
    for inst in mod.insts:
        sub = f"[{inst.mod.name}]({link(page, pages[inst.mod.name])})" if inst.mod.name in pages else ""
        tag = "assertion，不畫" if is_assert(inst) else ""
        where = ctx_text(inst.ctx)
        if tag:
            where = (where + "；" if where else "") + tag
        out.append(f"| `{inst.name}` | `{inst.mod.name}` | {where} | [L{inst.mline}]({URL}{src}#L{inst.mline}{'' if inst.mline == inst.line else f'-L{inst.line}'}) | {sub} |")
    out.append("")
    if edges:
        out += ["<details><summary>連線明細</summary>", "", "| 從 | 到 | 種類 | 訊號 |", "|---|---|---|---|"]
        name = {id(i): i.name for i in drawn}
        for (a, b), lst in edges.items():
            def nm(x, io):
                if isinstance(x, tuple) and x[0] == "LOGIC":
                    return labels[x]["label"].split("<br/>")[0]
                return x[1] + io if isinstance(x, tuple) else name.get(x, "?")
            na, nb = nm(a, "（輸入）"), nm(b, "（輸出）")
            nets = sorted({m for k, p, q, m in lst})
            more = f" …（共 {len(nets)}）" if len(nets) > 8 else ""
            out.append(f"| `{na}` | `{nb}` | {label_of(lst)} | " + "、".join(f"`{x}`" for x in nets[:8]) + more + " |")
        out += ["", "</details>", ""]
    return "\n".join(out), dot


def legend(page):
    tools = "/".join([".."] * (len(page.parent.parts) + 2)) + "/tools/blocks_notes.py"
    view = "/".join([".."] * len(page.parent.parts) + ["viewer.html"])
    top = "/".join([".."] * len(page.parent.parts) + ["README.md"])
    out = [f"要自由拖曳、縮放、在模組之間點來點去：下載 [`viewer.html`]({view})（單一檔案，含全部的圖），用瀏覽器開啟。", ""]
    if page != Path("README.md"):
        return out + [f"顏色、擺放與連線的規則見 [圖的讀法]({top}#圖的讀法)；每張圖下方也有色票圖例。", ""]
    return out + [
        "## 圖的讀法", "",
        "**擺放**：資料由左往右流。本模組的輸入埠固定在最左欄、輸出埠在最右欄（灰色圓角框）；其餘方塊依資料流分欄，"
        "讓每條線跨過的欄數最少，同一欄由上往下排，盡量和上游方塊對齊。方塊寬度以 40 px 為單位。"
        "沒有 axis / APB 連線的 instance 集中在圖下方另一區。虛線外框是 generate for / if / else 或 `ifdef 區塊，"
        "標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）。",
        "",
        "**連線**：只有水平與垂直兩種走向。兩端能對齊時畫成直線；要轉折時，垂直段固定放在兩欄之間通道的左側 16 px 處，"
        "同一通道再有別的線就每條往右 10 px，所以同一欄的轉折都排在一起。",
        "",
        "| 線 | 意思 |",
        "|---|---|",
        "| 黑色粗線 | axis。標籤是 bus 名稱（net 名稱去掉 `tdata`、`tvalid` 等欄位，例如 `tx_axis_*`）；"
        "下一行「＋」後面是同一對方塊之間的其他訊號，兩條以內寫名字，更多寫「某訊號 等 N 條」 |",
        "| 藍線 | APB |",
        f"| 棕線 | 人工註解補上的控制關係（[`tools/blocks_notes.py`]({tools})），例如 FSM 讀寫哪個 RAM |",
        "| 灰色細虛線 | 其他訊號。全部列在每頁的「連線明細」，圖上只在它是兩部分之間唯一的連接時畫一條 |",
        "",
        "**顏色**：方塊的顏色代表模組的功能，和層級無關；本身還有子 instance 的模組用雙框表示（點了會到它的頁面）。"
        "方框內第一行是 instance 名稱，第二行是 module。",
        "",
        "| 顏色 | 代表 | 例 |",
        "|---|---|---|",
    ] + [f"| `{fill}` | {c} | {CAT_EXAMPLE[c]} |" for c, fill, _s, _r in CATEGORIES] + [
        "| `#fff3d6` 六角形 | 本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自人工註解 | header FSM、狀態 RAM |",
        "| `#eeeeee` 圓角框 | 本模組的埠 | `i_hif_axis_*` |",
        "",
        "連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，"
        "經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。細節圖（各模組頁的「細節」）另有自己的圖例，畫在圖下方。",
        "",
    ]


CAT_EXAMPLE = {
    "時間・同步・reset": "`ptp_top`、`data_sync`、`streaming_cdc`、`reset_gen`",
    "周邊介面": "`i2c_ctrl_fsm`、`spi_ctrl_fsm`、`uart_ctrl_fsm`",
    "控制・暫存器（APB）": "`s_apb_reg`、`apb_intc_top`、`glb_ctrl_top`、`sys_init`",
    "緩衝・記憶體": "`axis_buffer`、`sc_fifo`、`axis_reg`",
    "測試・資料產生": "`data_gen`、`axis_checker`",
    "封包資料路徑": "`rx_parser`、`packetizer_top`、`dp_pkt_top`、`eth_pkt`，以及其他沒有列在上面的模組",
}


def build(up):
    ip = Path(up) / "fpga" / "nv_hsb_ip"
    files = sorted(f for f in list(ip.rglob("*.sv")) + list(ip.rglob("*.v")) if "simple_tb" not in str(f))
    mods = parse(files)
    find_instances(mods)
    pages = plan_pages(mods)
    docs = {p: p.read_text() for p in (ROOT / "docs" / "modules").glob("*.md")}
    out, figs, meta = {}, {}, {}
    for name, page in pages.items():
        text, dot = render(mods[name], mods, pages, docs)
        if dot:
            figs[page.with_suffix(".svg")] = dot
            meta[page.with_suffix(".svg")] = (name, None, page)
        for d in NOTES.get(name, {}).get("details", []):
            figs[page.parent / f"{d['file']}.svg"] = DETAILS[d["file"]]()
            meta[page.parent / f"{d['file']}.svg"] = (name, d["title"], page)
        lines = text.split("\n")
        if name == TOP:
            lines = top_intro(pages) + lines[1:]
        else:
            lines = lines[:2] + legend(page) + lines[2:]
        out[page] = "\n".join(lines).rstrip() + "\n"
    # directory index pages
    dirs = defaultdict(list)
    for name, page in pages.items():
        if len(page.parts) == 2:
            dirs[page.parts[0]].append((name, page))
    lib = dirs.pop("lib", [])
    if lib:
        rows = ["# 共用元件", "",
                "`lib_axis/`、`lib_apb/`、`misc/` 底下、本身還有子 instance 的元件，以及被兩個以上頂層模組用到的模組"
                "（例如 `roce_icrc`）。只有葉節點的元件不另外建頁。", "",
                "| Module | 原始碼 |", "|---|---|"]
        for name, page in lib:
            rows.append(f"| [`{name}`]({page.name}) | [`{rel_src(mods[name])}`]({URL}{rel_src(mods[name])}) |")
        out[Path("lib/README.md")] = "\n".join(rows) + "\n"
    for d, items in dirs.items():
        readme = Path(d) / "README.md"
        if readme in out and len(items) > 1:
            sub = [n for n, p in items if p.name != "README.md"]
            out[readme] = out[readme].rstrip() + "\n\n## 本目錄的其他頁面\n\n" + \
                "\n".join(f"- [`{n}`]({n}.md)" for n in sub) + "\n"
    n_inst = sum(len(m.insts) for m in mods.values())
    return out, figs, meta, len(mods), n_inst, len(pages)


def top_intro(pages):
    dirs = [n for n, p in pages.items() if p.name == "README.md" and len(p.parts) == 2]
    return [
        f"# Block view：`{TOP}`（instance 層級）",
        "",
        "這個目錄依 RTL 的 instance 名稱畫出每一層的方塊圖，由 [`tools/gen_blocks.py`](../../tools/gen_blocks.py) "
        "從固定 commit 的原始碼產生，請勿手動修改。本頁是最上層的 top view；`HOLOLINK_top` 底下每個還有子 instance "
        "的模組各有一個目錄，往下每一層的模組各一頁，共用元件放在 [lib](lib/README.md)。",
        "",
        "目錄：" + "、".join(f"[{d}]({d}/README.md)" for d in dirs) + "、[lib](lib/README.md)。",
        "",
    ] + legend(Path("README.md")) + [
        "Bridge 模式（`BRIDGE_IF_INST`）、測試資料產生器（`SIF_RX_DATA_GEN`）等由 `ifdef 選擇的 instance 都畫在圖上，"
        "以虛線框表示；實際合成哪些由板級的 `HOLOLINK_def.svh` 決定（見 [boards](../boards.md)）。",
        "",
    ]


def viewer(svgs, meta):
    """One self-contained page with every diagram: pick a sheet, drag, pinch or wheel to zoom,
    and follow the double-framed boxes into the module below (tools/blocks_viewer.html)."""
    figs = []
    for p in sorted(svgs, key=lambda p: (p.parent != Path("."), str(p.parent), meta[p][1] is not None, str(p))):
        name, detail, _page = meta[p]
        top = str(p.parent) if str(p.parent) != "." else ""
        figs.append({
            "key": re.sub(r"[^A-Za-z0-9]+", "-", str(p.with_suffix(""))),
            "page": re.sub(r"[^A-Za-z0-9]+", "-", str(meta[p][2].with_suffix(""))),
            "group": "總覽" if not top else top,
            "dir": top,
            "label": f"{name}：{detail}" if detail else name,
            "short": f"細節：{detail}" if detail else name,
            "svg": svgs[p],
        })
    data = json.dumps(figs, ensure_ascii=False).replace("</", "<\\/")
    tpl = (ROOT / "tools" / "blocks_viewer.html").read_text()
    return tpl.replace("/*FIGS*/[]", data).replace('/*REPO*/""', json.dumps(REPO))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args:
        print(__doc__)
        return 2
    out, figs, meta, n_mod, n_inst, n_pages = build(args[0])
    write = "--write" in sys.argv
    stale = []
    drawn = available()
    if drawn:
        svgs = render_all(figs)
        out.update(svgs)
        out[Path("viewer.html")] = viewer(svgs, meta)
    elif write:
        raise SystemExit("node with elkjs is needed to draw the diagrams (npm install elkjs)")
    else:
        print("note: node / elkjs not found; SVG content not compared, only that every SVG exists")
    want = set(out) | set(figs) | {Path("viewer.html")}
    current = {p.relative_to(OUT) for p in OUT.rglob("*") if p.is_file()} if OUT.exists() else set()
    for page, text in out.items():
        f = OUT / page
        if not f.exists() or f.read_text() != text:
            stale.append(str(page))
            if write:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text)
    for p in sorted(want - set(out)):
        if not (OUT / p).exists():
            stale.append(f"{p} (missing)")
    for p in sorted(current - want):
        stale.append(f"{p} (no longer generated)")
        if write:
            (OUT / p).unlink()
    n_svg = len(figs)
    print(f"modules parsed: {n_mod}; instances: {n_inst}; pages: {sum(1 for p in out if p.suffix == '.md')} "
          f"({n_pages} module pages); diagrams: {n_svg}; {'rewritten' if write else 'out of date'}: {len(stale)}")
    for s in stale[:20]:
        print("  " + s)
    return 1 if stale and not write else 0


if __name__ == "__main__":
    sys.exit(main())
