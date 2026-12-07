#!/usr/bin/env python3
"""docs/blocks/: one page per module from HOLOLINK_top down, generated from the RTL.

Every module reached from HOLOLINK_top gets a page with the same sections: where it sits
(the instance path from HOLOLINK_top), what it does, source, block diagram, detail diagrams,
description, cautions, instances (with the inferred connections), ports, and who uses it.

  - Block diagram: modules with instances get a left-to-right diagram of their instances
    (connections inferred from port directions and net names, following assign only);
    modules without instances get a symbol (inputs left, outputs right). Both are drawn by
    tools/blockdraw.py (Eclipse Layout Kernel through node + elkjs).
  - Names of a module's own logic, modes and links: tools/blocks_notes.py.
  - Detail diagrams: tools/blocks_detail.py, attached through "details" in blocks_notes.py.
  - Description: hand-written tools/blocks_text/modules/<module>.md, a description of the
    vendor RTL only. System pages: tools/blocks_text/system/*.md, written to
    docs/blocks/system/; tools/blocks_text/timing/*.svg to docs/blocks/timing/. In these texts a
    link written as (@/path) is relative to docs/blocks/.
  - docs/blocks/viewer.html: every diagram and every page in one file (drag, zoom, click into modules, read any page).

Pages: docs/blocks/README.md is HOLOLINK_top; each child of HOLOLINK_top gets a directory
docs/blocks/<module>/ whose README.md is its page; modules below get <module>.md in the directory
that uses them, or in docs/blocks/lib/ when they come from lib_axis/, lib_apb/, misc/ or are used
from several directories.

Usage:
  python3 tools/gen_blocks.py <path-to-holoscan-sensor-bridge> [--write]
  --write  rewrite docs/blocks/ and render the SVGs (files that are no longer generated are
           removed); without it, only check that docs/blocks/ is current (exit 1 if not)
"""
import json
import os
import re
import sys
from collections import defaultdict, OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blocks_notes import RAM_MAPS, LOGIC_TABLES, DETAIL_MORE, MODULE_MORE, DETAIL_POINTS, COND_NOTES, LOGIC_MORE, OVERVIEW, SUBBLOCK, NOTES, CATEGORIES, LOGIC_DESC  # noqa: E402
from blockdraw import Panel, render_all, available  # noqa: E402
from blocks_detail import DETAILS, PACK  # noqa: E402

SHA = "41cecaa81ab906a55e7ec22e5e6989f7e602a4c8"
URL = f"https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/{SHA}/"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "blocks"
TEXT = ROOT / "tools" / "blocks_text"     # hand-written text: modules/<name>.md, system/*.md, timing/*.svg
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
    endfunction return automatic var bit byte
    ifdef ifndef elsif endif define undef include timescale""".split())   # `directives are not signals


# ---------------------------------------------------------------------------------------
# parsing
# ---------------------------------------------------------------------------------------

def mask_strings(text):
    return re.sub(r'"[^"\n]*"', lambda m: '"' + " " * (len(m.group(0)) - 2) + '"', text)


# SystemVerilog text helpers (from the former tools/scan_ports.py)
def strip(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def balanced(text, i):
    """text[i] == '('; return index after the matching ')'."""
    depth = 0
    for j in range(i, len(text)):
        c = text[j]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return j + 1
    return len(text)


def split_top(s):
    out, depth, cur = [], 0, ""
    for c in s:
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += c
    if cur.strip():
        out.append(cur)
    return out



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


UNMASKED = {}       # id(masked text) -> the text with comments blanked but strings kept


def parse(files):
    mods = OrderedDict()
    texts = {}
    for f in files:
        raw = f.read_text(errors="replace")
        # comments are blanked (not removed) so that line numbers stay exact
        text = mask_strings(blank_comments(raw))
        texts[f] = text
        UNMASKED[id(text)] = blank_comments(raw)      # same offsets, string literals kept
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
            ports, widths, cur, cur_w = {}, {}, None, ""
            for tok in split_top(text[i + 1:pend - 1]):
                tok = re.sub(r"`(?:ifdef|ifndef|elsif)\s+\w+|`(?:endif|else)\b", " ", tok)   # directives are not ports
                d = re.search(r"\b(input|output|inout)\b", tok)
                if d:
                    cur = d.group(1)
                names = re.findall(r"([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)*$", tok.strip())
                if d or re.search(r"\b(logic|wire|reg|bit)\b|::", tok):
                    head = tok.strip()[:tok.strip().rfind(names[0])] if names else tok
                    cur_w = " ".join(re.sub(r"\s+", "", x) for x in re.findall(r"\[[^\]]*\]", head))
                    if not cur_w:
                        rest = re.sub(r"\b(input|output|inout|logic|wire|reg|bit|var|signed|unsigned)\b", " ", head)
                        t = re.findall(r"[\w:]+", rest)
                        cur_w = t[-1] if t else ""
                if names and cur:
                    ports[names[0]] = cur
                    widths[names[0]] = cur_w
            em = re.search(r"\bendmodule\b", text[pend:])
            end = pend + em.start() if em else len(text)
            if name not in mods:
                mods[name] = Module(name, f, text, pend, end, ports, text[:m.start()].count("\n") + 1)
                mods[name].widths = widths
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
            stack.append({"kind": "ifdef", "label": ("" if m.group(1) == "ifdef" else "!") + m.group(2),
                          "line": text.count("\n", 0, m.start()) + 1})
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
            item = {"kind": "block", "label": m.group(5) or "", "line": text.count("\n", 0, m.start()) + 1}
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
                        base = max(start, m.start() - 400)
                        src = UNMASKED.get(id(text), text)[base:m.start()]     # keep "STRING" literals
                        item["cond"] = " ".join(src[im.end():close - 1].split()).replace("`", "")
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


DROPPED = []        # (parent, instance, module): instances left out because nothing uses their outputs
DECL_RE = re.compile(r"^\s*(wire|logic|reg|bit|integer|var|input|output|inout)\b[^;]*;", re.M)


def drop_unloaded(mods):
    """Leave out instances that drive nothing (no output read anywhere in the parent, so synthesis
    removes them) and assertion checkers; repeat, since removing one can leave its source unused."""
    changed = True
    while changed:
        changed = False
        for m in mods.values():
            keep = []
            for i in m.insts:
                outs = [e for p, e in i.conns.items() if i.mod.ports.get(p) == "output" and e.strip()]
                body = m.text
                for j in [i] + [x for x in m.insts if x not in keep and x is not i and m.insts.index(x) < m.insts.index(i)]:
                    body = body.replace(m.text[j.pos:m.text.find(";", j.pos)], " ")
                body = DECL_RE.sub(" ", body)
                used = any(re.search(r"\b" + x + r"\b", body) or m.ports.get(x) == "output"
                           for e in outs for x in set(re.findall(r"[A-Za-z_]\w*", e)) if x not in KEYWORDS)
                if is_assert(i) or (outs and not used):
                    DROPPED.append((m.name, i.name, i.mod.name))
                    changed = True
                else:
                    keep.append(i)
            m.insts = keep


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

    Every module reached from TOP gets a page. Each child of TOP gets a directory (its page is
    the directory's README.md). Below that, a module reached from one directory only gets a page
    there; a module under lib_axis/, lib_apb/ or misc/, or one reached from several directories,
    gets a page in lib/."""
    top = mods[TOP]
    owners = defaultdict(set)

    def mark(m, owner, seen):
        for inst in m.insts:
            c = inst.mod
            if (c.name, owner) not in seen:
                seen.add((c.name, owner))
                owners[c.name].add(owner)
                mark(c, owner, seen)

    heads = []
    for inst in top.insts:
        if inst.mod.name not in heads and not is_lib(inst.mod):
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
            if c.name in pages:
                continue
            if is_lib(c) or len(owners[c.name]) > 1:
                pages[c.name] = Path("lib") / f"{c.name}.md"
            else:
                pages[c.name] = Path(owner) / f"{c.name}.md"
            visit(c, owner)

    for inst in top.insts:
        c = inst.mod
        if c.name not in pages:
            pages[c.name] = Path("lib") / f"{c.name}.md"
    for h in heads:
        visit(mods[h], h)
    for inst in top.insts:
        visit(inst.mod, "lib")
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


def mdesc(s):
    return s.replace("|", "\\|")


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


def short_label(lst):
    """Wire label on the drawing: the bus name only (other nets are in the connection table)."""
    for kind, field in (("axis", AXIS_FIELD), ("APB", APB_FIELD)):
        bus = {m for k, p, q, m in lst if k == kind}
        if bus:
            return bus_names(bus, field) if kind == "axis" else "APB"
    nets = sorted({m for k, p, q, m in lst})
    return nets[0] + ("…" if len(nets) > 1 else "")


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
                sigs.append((-len({m for *_, m in lst}), nid[a], nid[b], short_label(lst)))
            continue
        kind = "bus" if "axis" in kinds else "apb"
        wires.append((nid[a], nid[b], short_label(lst), kind, False))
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
            wires.append((ex, ey, lab, "sig", bool(arrow and arrow[0] == "<-->")))
    wired = {w[0] for w in wires} | {w[1] for w in wires}
    main = Panel(grid=True)
    rest = Panel("沒有 axis / APB 連線的 instance 與本層邏輯（訊號見下方「連線明細」）",
                 spacing={"elk.algorithm": "rectpacking", "elk.hierarchyHandling": "SEPARATE_CHILDREN",
                          "elk.aspectRatio": "6", "elk.spacing.nodeNode": "16"})
    groups, cats_used = {}, set()

    def tag_for(path):
        """Loops (generate for) become a grey line in the box and a stacked box; conditions
        (ifdef / generate if) become the title of a dashed frame drawn after layout."""
        ts = [path[d][1] if path[d][0] == "note" else titles.get(path[:d + 1], "") for d in range(len(path))]
        loops = [t for t, c in zip(ts, path) if t and ("×" in t or c[0] == "for")]
        conds = [t for t, c in zip(ts, path) if t and t not in loops]
        return [], bool(loops), conds[-1] if conds else ""
    for k in io:
        if k[0] == "IN" and nid[k] in wired:
            main.node(nid[k], k[1], kind="port")
    for k in used:
        b = labels[k]
        p = main if nid[k] in wired else rest
        path = (("note", b["group"]),) if b.get("group") else ()
        lines = b["label"].split("<br/>")
        tag, many, frame = tag_for(path)
        lp = logic_path(mod.name, b["id"], pages)
        url = REPO + str(lp) if lp else (REPO + str(pages[mod.name]) + "#" + heading_id(f"本層邏輯：{lines[0]}")
                                         if pages and mod.name in pages else None)
        p.node(nid[k], lines[0], tag, kind="logic", stack=many, frame=frame, url=url)
    for inst in drawn:
        k = nid[id(inst)]
        p = main if k in wired else rest
        path = tuple((c["kind"], c["label"], c.get("cond", "")) for c in inst.ctx)
        hier = bool(inst.mod.insts)
        url = REPO + str(pages[inst.mod.name]) if inst.mod.name in pages else None
        if inst.mod.name in REG_TYPES and regs_path(mod.name, pages):
            url = REPO + str(regs_path(mod.name, pages))      # a register block opens its register table
        cat = category(inst.mod.name)
        cats_used.add(cat)
        tag, many, frame = tag_for(path)
        p.node(k, inst.name, ["~" + inst.mod.name] + tag, kind="hier" if hier else "inst", url=url,
               color=CAT_COLOR[cat], stack=many, frame=frame)
    for k in io:
        if k[0] == "OUT" and nid[k] in wired:
            main.node(nid[k], k[1], kind="port")
    for a, b, lab, kind, both in wires:
        ends = [main.nodes[x] for x in (a, b) if x in main.nodes and main.nodes[x].kind == "port"]
        if any(lab == pn.title for pn in ends):
            lab = ""                    # the port box already says it: i_hif_axis_* ──▶
        main.edge(a, b, lab, kind, both=both, priority=10 if kind == "bus" else None)
    panels = [p for p in (main, rest) if p.nodes]
    kinds_used = {w[3] for w in wires}
    marks = any(n.mark for p in panels for n in p.nodes.values())
    panels[-1].legend = (
        [("box", CAT_COLOR[c], c) for c, *_ in CATEGORIES if c in cats_used] +
        ([("hier", None, "雙框：有子模組")] if any(n.kind == "hier" for p in panels for n in p.nodes.values()) else []) +
        ([("stack", None, "疊框：多份")] if any(n.stack for p in panels for n in p.nodes.values()) else []) +
        ([("frame", None, "虛線框：條件編譯")] if any(n.frame for p in panels for n in p.nodes.values()) else []) +
        ([("logic", None, "本層邏輯")] if used else []) +
        [("port", None, "埠")] +
        [("line", k, LINE_TEXT[k]) for k in ("bus", "apb", "sig") if k in kinds_used])
    return panels


CAT_COLOR = {c: (fill, stroke) for c, fill, stroke, _ in CATEGORIES}
LINE_TEXT = {"bus": "axis", "apb": "APB",
             "ctrl": "控制關係", "sig": "其他訊號"}


def category(module):
    for c, _f, _s, rx in CATEGORIES:
        if re.match(rx, module):
            return c


def figure(stem, alt):
    return [f"[![{alt}]({stem}.svg)]({stem}.svg)", "",
            "點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。", ""]


CLOCKISH = re.compile(r"(^|_)(clk|rst|rst_n|reset|resetn|aclk|arst|pclk|prst|presetn|aresetn)$")


def symbol_panel(mod, pages=None):
    """A module without instances: its ports, inputs on the left and outputs on the right,
    one box per bus (axis / APB) or signal. Clocks and resets are left to the port table."""
    p = Panel()
    cat = category(mod.name)
    groups = OrderedDict()          # (kind, base) -> port names
    for name, d in mod.ports.items():
        if CLOCKISH.search(name.lower()):
            continue
        if AXIS_FIELD.search(name):
            key = ("axis", re.sub(r"^[io]_", "", AXIS_FIELD.sub("", name)))
        elif APB_FIELD.search(name) or re.search(r"apb", mod.widths.get(name, "")):
            key = ("apb", re.sub(r"^[io]_|_?(m2s|s2m)$", "", APB_FIELD.sub("", name)))
        else:
            key = ("sig", name)
        groups.setdefault(key, []).append(name)
    sides = {"input": [], "output": []}
    seen = {}
    for (kind, base), names in groups.items():
        lead = [n for n in names if re.search(r"(tvalid|tdata|m2s|paddr|psel)$", n)] or names
        side = "input" if mod.ports[lead[0]] == "input" else "output"
        if kind == "axis":
            label = AXIS_FIELD.sub("", lead[0])
        elif kind == "apb":
            label = "APB" + ("（" + base + "）" if base else "")
        else:
            label = base
        k = (kind, side, label)
        seen[k] = ["bus" if kind == "axis" else kind, names]
        sides[side].append(k)
    rows = max(len(sides["input"]), len(sides["output"]), 1)
    dets = NOTES.get(mod.name, {}).get("details", [])
    lp = logic_path(mod.name, "logic", pages) if pages and logic_desc(mod.name, "logic") else None
    goto = detail_path(mod.name, dets[0], pages) if dets and pages else lp    # the box opens its explanation
    hint = [f"點方塊：{dets[0]['title']}" if dets else "點方塊：運作說明"] if goto else []
    p.node("m", mod.name, ["~" + CAT_NAME.get(cat, cat)] + hint, kind="inst", color=CAT_COLOR[cat], width=200,
           height=min(rows, 15) * 48 - 8, url=REPO + str(goto) if goto else None)
    for side in ("input", "output"):
        keys = sides[side]
        if len(keys) > 14:
            extra = keys[13:]
            keys = keys[:13]
            n = sum(len(seen[k][1]) for k in extra)
            k = ("rest", side, f"其他 {n} 個訊號")
            seen[k] = ["sig", []]
            keys.append(k)
        for i, k in enumerate(keys):
            kind, names = seen[k]
            title = k[2] + ("_*" if k[0] == "axis" else "")
            if k[0] == "sig" and names and mod.widths.get(names[0]):
                title += "  " + mod.widths[names[0]]
            nid = f"{side[0]}{i}"
            p.node(nid, title, kind="port")
            ek = "bus" if k[0] == "axis" else "apb" if k[0] == "apb" else "pin"
            if side == "input":
                p.edge(nid, "m", "", ek, fixed=True)
            else:
                p.edge("m", nid, "", ek, fixed=True)
    p.symbol = ("m", [n for n in p.nodes if n.startswith("i")], [n for n in p.nodes if n.startswith("o")])
    p.legend = ([("box", CAT_COLOR[cat], cat), ("port", None, "埠（同一個 bus 合成一個）")] +
                [("line", k, t) for k, t in (("bus", "axis"), ("apb", "APB"), ("pin", "其他訊號"))
                 if any(e["kind"] == k for e in p.edges)])
    return [p]


CAT_NAME = {}


def breadcrumbs(mods, pages):
    """module -> [(module, instance name)] from TOP (first path found, breadth first)."""
    path = {TOP: []}
    queue = [TOP]
    while queue:
        m = queue.pop(0)
        for inst in mods[m].insts:
            c = inst.mod.name
            if c not in path and c in pages:
                path[c] = path[m] + [(m, inst.name)]
                queue.append(c)
    return path


def fragment(name):
    """Hand-written text of a module page: (description, cautions)."""
    f = TEXT / "modules" / f"{name}.md"
    if not f.exists():
        return "", ""
    text = f.read_text().strip("\n")
    m = re.search(r"^## 注意事項\s*$", text, re.M)
    if not m:
        return text, ""
    return text[:m.start()].strip("\n"), text[m.end():].strip("\n")


def relink(text, page):
    """Links written as @/path (from docs/blocks) become relative to the page."""
    up = "/".join([".."] * len(page.parent.parts))
    return re.sub(r"\]\(@/", "](" + (up + "/" if up else ""), text)


def detail_path(name, d, pages):
    return pages[name].parent / f"{name}-{d['slug']}.md"


def logic_desc(name, lid):
    return LOGIC_DESC.get((name, "default" if lid == "logic" else lid), "")


def heading_id(text):
    """The id doc_html gives a heading with this text."""
    import html as _h
    return re.sub(r"[^\w\- ]", "", _h.unescape(re.sub(r"[`*]", "", text)).strip().lower()).replace(" ", "-")


def logic_path(name, lid, pages):
    """Page that explains a logic block: its detail page, or a page of its own."""
    desc = logic_desc(name, lid)
    if desc.startswith("detail:"):
        slug = desc.split(":", 1)[1]
        for mname, note in NOTES.items():
            for d in note.get("details", []):
                if d.get("slug") == slug and (mname == name or mname in SUB_OF.get(name, ())):
                    return detail_path(mname, d, pages)
        return None
    key = (name, lid if lid != "logic" else "default")
    if key in LOGIC_MORE or key in LOGIC_TABLES:
        return pages[name].parent / f"{name}-{lid}.md"
    return None                                          # explained in the module page's 子區塊


SUB_OF = {"packetizer_top": ("packetizer",)}     # a logic block explained on a child module's page

REG_TYPES = {"s_apb_reg", "s_apb_ram", "m_apb_reg"}


def register_tables():
    """module -> (overview rows, register rows) cut from the system register page by its 區塊 column."""
    f = TEXT / "system" / "registers.md"
    if not f.exists():
        return {}
    text = f.read_text()
    owner, out = {}, defaultdict(lambda: ([], []))
    for line in text.split("\n"):
        m = re.match(r"\| `0x[0-9A-F_]+` \| \[([^\]]+)\]\([^)]*\) \| `(\w+)` \|", line)
        if m:
            owner[m.group(1)] = m.group(2)
            out[m.group(2)][0].append(line)
    for line in text.split("\n"):
        m = re.match(r"\| `0x[0-9A-F_]+` \| (?:`[^`]+`|\[`[^`]+`\]\([^)]*\)) \| [^|]* \| [^|]* \| \[([^\]]+)\]", line)
        if m and m.group(1) in owner:
            out[owner[m.group(1)]][1].append(line)
    return dict(out)


REGS = {}
REG_ROWS = {}       # module -> [(addr, name, type, reset, block, desc)] from the register sheet
BLOCK_BASE = {}     # module -> [(base, block name)]
PKG_NOTE = {}       # package localparam -> its trailing comment


def register_rows():
    f = TEXT / "system" / "registers.md"
    rows, bases = defaultdict(list), defaultdict(list)
    if not f.exists():
        return rows, bases
    owner = {}
    for line in f.read_text().split("\n"):
        m = re.match(r"\| `(0x[0-9A-F_]+)` \| \[([^\]]+)\]\([^)]*\) \| `(\w+)` \|", line)
        if m:
            owner[m.group(2)] = m.group(3)
            bases[m.group(3)].append((int(m.group(1).replace("_", ""), 16), m.group(2)))
    for line in f.read_text().split("\n"):
        m = re.match(r"\| `(0x[0-9A-F_]+)` \| (?:`([^`]+)`|\[`([^`]+)`\]\([^)]*\)) \| ([^|]*) \| ([^|]*) \| \[([^\]]+)\]\([^)]*\) \| (.*) \|\s*$", line)
        if m and m.group(6) in owner:
            rows[owner[m.group(6)]].append((int(m.group(1).replace("_", ""), 16), m.group(2) or m.group(3),
                                            m.group(4).strip(), m.group(5).strip().strip("`"), m.group(6), m.group(7).strip()))
    return rows, bases


RTL_REGS = {}       # module -> [register instance info], filled in build()


def regs_path(name, pages):
    return pages[name].parent / f"{name}-regs.md" if (name in REGS or name in RTL_REGS) and name in pages else None


PKG = {}            # package localparams (regmap_pkg register indexes and the like)


def eval_int(expr, env):
    try:
        e = re.sub(r"\d*'[hH]([0-9a-fA-F_]+)", lambda m: str(int(m.group(1).replace("_", ""), 16)), expr.strip())
        e = re.sub(r"\d*'[dD]?([0-9_]+)", lambda m: m.group(1).replace("_", ""), e)
        e = re.sub(r"\b([A-Za-z_]\w*)\b", lambda m: str(env[m.group(1)]) if m.group(1) in env else m.group(1), e)
        e = e.replace("$clog2", "clog2")
        return int(eval(e, {"__builtins__": {}, "clog2": lambda v: max(int(v) - 1, 0).bit_length()}))
    except Exception:
        return None


def local_params(mod, seg=None, env=None):
    seg = mod.text[text_module_start(mod):mod.end] if seg is None else seg
    env = dict(PKG) if env is None else env
    for m in re.finditer(r"\b(?:parameter|localparam)\b(?:\s+(?:int|integer|logic|bit)\b)?(?:\s*\[[^\]]*\])?\s*([A-Za-z_]\w*)\s*=\s*([^,;)]+)", seg):
        v = eval_int(m.group(2), env)
        if v is not None:
            env[m.group(1)] = v
    return env


def stmt_at(text, pos):
    a = max(text.rfind(";", 0, pos), text.rfind("\n", 0, text.rfind("\n", 0, pos))) + 1
    e = text.find(";", pos)
    line = re.sub(r"\s+", " ", text[a:e + 1 if e >= 0 else pos + 80]).strip()
    line = re.sub(r"^(end|begin|else)\b\s*", "", line)
    return line[:90] + ("…" if len(line) > 90 else "")


def fields_of(stmt, word):
    """[(bits, signal)] that one statement takes from (or puts into) a register word."""
    out = []
    m = re.match(r"(?:assign\s+)?(.+?)\s*(?:<=|=)(?!=)\s*(.+?);?$", stmt)
    if not m:
        return out
    lhs, rhs = m.group(1).strip(), m.group(2).strip()
    wn, wi = word.split("[", 1)
    pat = re.escape(wn) + r"\s*\[\s*" + r"\s*".join(re.escape(t) for t in re.findall(r"\w+|[^\w\s]", wi[:-1])) + r"\s*\]" + r"(\s*\[([^\]]+)\])?"
    def width(bits):
        a, _, c = bits.partition(":")
        try:
            return int(a) - int(c or a) + 1
        except ValueError:
            return None
    concat = None
    if rhs.startswith("{") and rhs.endswith("}"):
        parts = split_top(rhs[1:-1])
        ws = []
        for part in parts:
            pm = re.fullmatch(r"\s*\w+\s*\[[^\]]+\](?:\s*\[([^\]]+)\])?\s*", part)
            ws.append(width(re.sub(r"\s+", "", pm.group(1))) if pm and pm.group(1) else (32 if pm else None))
        if None not in ws:
            concat = (parts, ws)
    for side, other in ((rhs, lhs), (lhs, rhs)):
        for f in re.finditer(pat, side):
            bits = re.sub(r"\s+", "", f.group(2)) if f.group(2) else "31:0"
            if side is rhs:
                sig = re.sub(r"\s+", "", other)
                if concat:
                    parts, ws = concat
                    k = next((i for i, p in enumerate(parts) if re.search(pat, p)), None)
                    if k is not None:
                        lo = sum(ws[k + 1:])
                        sig += f"[{lo + ws[k] - 1}:{lo}]"
                elif rhs.startswith("{"):
                    sig += "（拼接的一部分）"
                out.append((bits, "→ " + sig))
            else:
                out.append((bits, "← " + re.sub(r"\s+", " ", other)[:60]))
    return out


def rtl_regs(mod):
    """Register instances of a module, with the RTL lines that use each control / status word."""
    out = []
    env = local_params(mod)
    lines = mod.text.split("\n")
    stmts = statements(mod)
    for inst in mod.insts:
        if inst.mod.name not in REG_TYPES:
            continue
        pm = re.match(re.escape(inst.mod.name) + r"\s*#\s*\(", mod.text[inst.pos:])
        params = {}
        if pm:
            st = inst.pos + pm.end() - 1
            for tok in split_top(mod.text[st + 1:balanced(mod.text, st) - 1]):
                m = re.match(r"\s*\.(\w+)\s*\((.*)\)\s*$", tok, re.S)
                if m:
                    params[m.group(1)] = re.sub(r"\s+", " ", m.group(2)).strip()
        dflt = local_params(inst.mod)
        penv = dict(dflt)
        for k, v in params.items():
            x = eval_int(v, env)
            if x is not None:
                penv[k] = x
        if "W_OFST" in penv:
            penv.setdefault("R_TOTL", 2 ** penv["W_OFST"] // 4)
        if "R_CTRL" not in params and "R_TOTL" in penv and inst.mod.name == "s_apb_reg":
            penv["R_CTRL"] = penv["R_TOTL"] // 2
        conn = {k: re.sub(r"\s+", "", v) for k, v in inst.conns.items()} if isinstance(inst.conns, dict) else {}
        rows = []
        body = mod.text[text_module_start(mod):mod.end]
        base = text_module_start(mod)
        for port, kind in (("o_ctrl", "控制（RW）"), ("i_stat", "狀態（RO）")):
            net = conn.get(port, "")
            if not re.fullmatch(r"\w+", net):
                continue
            n = penv.get("N_CTRL" if port == "o_ctrl" else "N_STAT")
            uses = defaultdict(list)
            for m in re.finditer(r"\b" + re.escape(net) + r"\s*\[\s*([^\]]+?)\s*\]", body):
                ln = mod.text[:base + m.start()].count("\n") + 1
                stmt = re.sub(r"\s+", " ", lines[ln - 1]).strip()
                if re.match(r"(logic|wire|reg|bit)\b", stmt):
                    continue
                whole = next(((a, z) for a, z, kw in stmts if a <= ln <= z and kw == "assign"), None)
                if whole:                           # a multi-line assign: the whole statement (link stays on the word's line)
                    stmt = re.sub(r"\s+", " ", " ".join(lines[whole[0] - 1:whole[1]])).strip()

                if stmt not in [u[1] for u in uses[m.group(1)]]:
                    uses[m.group(1)].append((ln, stmt))
            for idx in sorted(uses, key=lambda k: (eval_int(k, env) is None, eval_int(k, env) or 0, k)):
                i = eval_int(idx, env)
                if port == "o_ctrl":
                    off = i * 4 if i is not None else None
                else:
                    off = penv.get("R_CTRL", 0) * 4 + i * 4 if i is not None and "R_CTRL" in penv else None
                rows.append((off, kind, f"{net}[{idx}]", uses[idx][:3]))
            out_n = (net, kind, n)
            rows.append((None, kind, None, out_n))
        out.append({"inst": inst, "params": params, "penv": penv, "rows": rows,
                    "line": inst.line})
    return out


def driver_lines(mod, nets):
    """Lines in the module where these nets are assigned."""
    body = mod.text
    found = []
    for net in sorted(nets):
        for m in re.finditer(r"(^|[;\s])(assign\s+)?" + re.escape(net) + r"\b(\s*\[[^\]]*\])*\s*(<=|=)(?!=)", body, re.M):
            found.append((body[:m.start()].count("\n") + 1 + (1 if m.group(1) == "\n" else 0), net))
    return sorted(set(found))[:16]


def statements(mod):
    """Top-level assign / always / declaration statements of a module body: [(first line, last line, text)]."""
    seg0 = mod.start
    body = mod.text[seg0:mod.end]
    out = []
    starts = [m.start() for m in re.finditer(r"^[ \t]*(assign|always_ff|always_comb|always_latch|always|logic|wire|reg)\b", body, re.M)]
    stops = sorted(set(starts + [m.start() for m in re.finditer(r"^[ \t]*(\w+\s*(#\s*\()?[^;]*?\w+\s*\(|end\w*\b|generate\b|`\w+|localparam\b|parameter\b|genvar\b|initial\b|function\b|task\b)", body, re.M)] + [len(body)]))
    for st in starts:
        kw = re.match(r"[ \t]*(\w+)", body[st:]).group(1)
        if kw.startswith("always"):
            m = re.search(r"\bbegin\b", body[st:st + 400])
            semi = body.find(";", st)
            if m and (semi < 0 or st + m.start() < semi):
                depth, i = 0, st + m.start()
                for t in re.finditer(r"\b(begin|end)\b", body[i:]):
                    depth += 1 if t.group(1) == "begin" else -1
                    if depth == 0:
                        end = i + t.end()
                        break
                else:
                    end = len(body)
            else:
                end = semi + 1
        else:
            end = body.find(";", st) + 1
        a = mod.text[:seg0 + st].count("\n") + 1
        z = mod.text[:seg0 + end].count("\n") + 1
        out.append((a, z, kw))
    return out


def logic_code(mod, nets, limit=120, everything=False):
    """Source lines of the statements that drive or read these nets."""
    lines = RAW.get(mod.path, mod.text).split("\n")
    rx = re.compile(r"\b(" + "|".join(re.escape(n) for n in sorted(nets, key=len, reverse=True)) + r")\b") if nets else None
    keep, used = [], 0
    for a, z, kw in statements(mod):
        text = "\n".join(mod.text.split("\n")[a - 1:z])
        if not everything and (not rx or not rx.search(text)):
            continue
        if kw in ("logic", "wire", "reg"):
            z = a
        keep.append((a, z, kw))
        used += z - a + 1
        if used > limit:
            break
    return keep, lines, used > limit


RAW = {}


def logic_used(k, b, edges, note):
    return any(k in e for e in edges) or any(b["id"] in l[:2] for l in note.get("links", []))


def emphasize(text):
    """A one-paragraph description: its first sentence in bold (the point), the rest as short items."""
    text = text.strip()
    if "\n" in text or not text:
        return text
    parts = [p for p in re.split(r"(?<=。)", text) if p.strip()]
    head = parts[0].strip()
    if head.count("`") % 2 == 0 and "**" not in head:
        head = f"**{head}**"
    rest = [p.strip() for p in parts[1:]]
    if len(rest) >= 2:
        return head + "\n\n" + "\n".join(f"- {p}" for p in rest)
    return " ".join([head] + rest)


def first_sentence(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    m = re.match(r"(.+?[。；])", text)
    s = (m.group(1) if m else text).rstrip("；")
    if len(s) > 70:                      # long: keep the first clause
        cut = [i for i, c in enumerate(s) if c in "，；：" and i > 15]
        s = (s[:cut[0]] if cut else s[:70]) + "…"
    if s.count("`") % 2:
        s = s[:s.rfind("`")] + "…"
    return s


def sub_pages(mod, mods, pages, crumbs):
    """Detail pages, logic block pages and the register page of one module: {path: (md, panels)}."""
    out = {}
    name, page = mod.name, pages[mod.name]
    note = NOTES.get(name, {})
    trail = [f"[`{m}`]({link(page, pages[m])})" for m, _ in crumbs.get(name, [])] + [f"[`{name}`]({page.name})"]
    drawn, edges, wide, fan = connectivity(mod)
    edges, labels = split_logic(edges, note)
    src = rel_src(mod)
    inst_name = {id(i): i.name for i in drawn}

    def signals(lid):
        key = ("LOGIC", lid) if lid != "logic" else LOGIC
        rows, driven, rows_t = [], set(), []
        for (a, b), lst in edges.items():
            if key not in (a, b):
                continue
            other = b if a == key else a
            if isinstance(other, tuple) and other[0] == "LOGIC":
                who = labels[other]["label"].split("<br/>")[0]
            elif isinstance(other, tuple):
                who = other[1] + ("（輸入埠）" if other[0] == "IN" else "（輸出埠）")
            else:
                who = inst_name.get(other, "?")
            nets = sorted({m for *_, m in lst})
            if a == key:
                driven |= set(nets)
            rows_t.append(["→" if a == key else "←", who, "、".join(nets[:6]) + (f" …（共 {len(nets)}）" if len(nets) > 6 else "")])
            rows.append(f"| {'→' if a == key else '←'} | `{who}` | " + "、".join(f"`{x}`" for x in nets[:10]) +
                        (f" …（共 {len(nets)}）" if len(nets) > 10 else "") + " |")
        out_lines, code_lines = [], []
        if rows:
            out_lines += ["| 方向 | 對象 | 訊號 |", "|---|---|---|"] + rows + [""]
        allnets = set()
        for (a, b), lst in edges.items():
            if key in (a, b):
                allnets |= {m for *_, m in lst}
        allnets = {n for n in allnets if re.fullmatch(r"\w+", n)}
        alone = lid == "logic" and len(labels) == 1          # the module's only logic block: list all of it
        keep, lines, cut = logic_code(mod, allnets, 300 if alone else 120, everything=alone)
        decl = [x for x in keep if x[2] in ("logic", "wire", "reg")]
        body = [x for x in keep if x[2] not in ("logic", "wire", "reg")]
        if decl:
            code_lines += ["**宣告**", "", "```systemverilog"] + [f"L{a:<5}" + lines[a - 1].rstrip() for a, z, _ in decl] + ["```", ""]
        if body:
            what = "本模組全部的 assign / always" if alone else "用到上面訊號的 assign / always"
            code_lines += [f"**{what}**（[原始檔]({URL}{src})）", "", "```systemverilog"]
            for a, z, _ in body:
                code_lines += [f"L{n:<5}" + lines[n - 1].rstrip() for n in range(a, z + 1)] + [""]
            code_lines[-1:] = ["```", ""]
            if cut:
                code_lines += [f"（只列前 {300 if alone else 120} 行，其餘見原始檔。）", ""]
            code_lines += ["行號連結：" + "、".join(f"[L{a}]({URL}{src}#L{a}-L{z})" for a, z, _ in body[:40]), ""]
        summ = []
        for a, z, kw in body:
            text = " ".join(lines[a - 1:z])
            tg = []
            for m in re.finditer(r"(?:^|[;\s(])(?:assign\s+)?([A-Za-z_]\w*)(?:\s*\[[^\]]*\])*(?:\.\w+)?\s*(?:<=|=)(?!=)", text):
                n = m.group(1)
                if n not in tg and n not in ("i", "j", "k", "m", "p", "int", "genvar") and n not in KEYWORDS:
                    tg.append(n)
            what = "always_ff" if kw == "always_ff" else "always_comb" if kw == "always_comb" else kw
            summ.append([f"L{a}" + (f"–L{z}" if z > a else ""), what, "、".join(tg[:5]) + (f" …（共 {len(tg)}）" if len(tg) > 5 else "")])
        return {"sig": out_lines, "code": code_lines, "rows_t": rows_t, "summ": summ}

    def relations(lid):
        rows = []
        for x, y, lab, *arrow in note.get("links", []):
            if lid in (x, y):
                other = y if x == lid else x
                lab_o = next((bb["label"].split("<br/>")[0] for bb in labels.values() if bb["id"] == other), other)
                op = logic_path(name, other, pages)
                who = f"[{lab_o}]({op.name})" if op else f"`{lab_o}`"
                rows.append(f"| {who} | {lab} |")
        return (["| 對象 | 關係 |", "|---|---|"] + rows + [""]) if rows else []

    def compose(title, kind, path, overview, fig, how, sig, code, rel, points=None):
        """Every detail and logic page has the same chapters, in this order; empty ones are left out.
        The reading part is about the mechanism (概要, 重點, 圖, 運作, 相關); signals and code are reference,
        folded at the end."""
        demote = lambda ls: [("#" + l) if l.startswith("#") else l for x in ls for l in str(x).split("\n")]
        md = [f"# `{name}`：{title}", "", "位置：" + " › ".join(trail + [f"**{title}**"]), ""]
        pts = [f"- {relink(p, path)}" for p in (points or [])] + ([""] if points else [])
        for head, body in (("概要", overview), ("重點", pts), ("圖", fig), ("運作", demote(how)), ("相關", rel)):
            if body and any(str(x).strip() for x in body):
                md += [f"## {head}", ""] + body + ([""] if body[-1] != "" else [])
        ref = []                                   # pages explain mechanisms; no signal / source listing
        if ref:
            md += ["## 參考：訊號與原始碼", "", '<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>', ""]
            for head, body in ref:
                md += [head, ""] + [("#" + l) if l.startswith("### ") else l for l in body] + ([""] if body[-1] != "" else [])
            md += ["</details>", ""]
        return "\n".join(md).rstrip() + "\n"
    page_of = pages[name]

    for d in note.get("details", []):
        path = detail_path(name, d, pages)
        more = DETAIL_MORE.get((name, d["slug"]))
        how = [relink(more.strip(), path), ""] if more else []
        sig, code, rel = [], [], []
        blocks = [(k, b) for k, b in labels.items()
                  if logic_desc(name, b["id"]) == f"detail:{d['slug']}" and any(k in e for e in edges)]
        for k, b in blocks:
            parts = signals(b["id"])
            bt = b["label"].split("<br/>")[0]
            if parts["sig"]:
                sig += ([f"### {bt}", ""] if len(blocks) > 1 else []) + parts["sig"]
            if parts["code"]:
                code += ([f"### {bt}", ""] if len(blocks) > 1 else []) + parts["code"]
            rel += relations(b["id"])
        if sig:
            sig = ["→ 表示由這段邏輯送出，← 表示送進來。", ""] + sig
        for parent, kids in SUB_OF.items():          # logic of a parent module explained here
            if name in kids and parent in pages:
                pm = mods[parent]
                pdrawn, pedges, *_ = connectivity(pm)
                pedges, plabels = split_logic(pedges, NOTES.get(parent, {}))
                for k, b in plabels.items():
                    if logic_desc(parent, b["id"]) == f"detail:{d['slug']}" and any(k in e for e in pedges):
                        rel += [f"- 本頁也說明上層 [`{parent}`]({link(path, pages[parent])}) 的「{b['label'].split('<br/>')[0]}」。", ""]
        out[path] = (compose(d["title"], "", path,
                          [relink(d["text"], path), ""], figure(path.stem, d["title"]), how, sig, code, rel,
                          DETAIL_POINTS.get((name, d["slug"]))), d)
    for k, b in labels.items():
        lp = logic_path(name, b["id"], pages)
        desc = logic_desc(name, b["id"])
        if not lp or desc.startswith("detail:") or not logic_used(k, b, edges, note):
            continue
        title = b["label"].split("<br/>")[0]
        parts = signals(b["id"])
        tup = ("TABLE", parts["rows_t"], parts["summ"])
        what = "・".join(b["label"].split("<br/>")[1:])
        tables = LOGIC_TABLES.get((name, b["id"] if b["id"] != "logic" else "default"), [])
        more = LOGIC_MORE.get((name, b["id"] if b["id"] != "logic" else "default"))
        tmd = [relink(more.strip(), lp), ""] if more else []
        for ttl, rows in tables:
            hdr = [c.lstrip("*") for c in rows[0]]
            tmd += [f"### {ttl}", "", "| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)] + \
                   ["| " + " | ".join(f"`{c}`" if (j == 0 and c.startswith("[")) else c for j, c in enumerate(r)) + " |" for r in rows[1:]] + [""]
        sig = (["→ 表示由這段邏輯送出，← 表示送進來。", ""] + parts["sig"]) if parts["sig"] else []
        md = compose(title, "本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）" + (f"，{what}" if what else ""), lp,
                  [relink(desc, lp), ""] if desc else [], [], [l.replace("### ", "## ", 1) if l.startswith("### ") else l for l in tmd],
                  sig, parts["code"], relations(b["id"]))
        figs_l = []
        if desc:                                    # the explanation itself, so the viewer shows what it does
            plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", desc).replace("`", "").replace("**", "")
            plain = re.sub(r"（L\d+[^）]*）", "", plain)
            plain = re.sub(r"[，、]\s*L\d+(–L\d+)?(?=）)", "", plain)
            plain = re.sub(r"\s*L\d+(–L\d+)?\s*(、\s*)?(?=[）、])", "", plain).replace("（）", "").replace("（，", "（")
            rows = [["*", "這段邏輯做什麼"]]
            for k, sent in enumerate(x for x in re.split(r"(?<=。)", plain) if x.strip()):
                sent = sent.strip()
                chunks, cur, wsum = [], "", 0
                for ch in sent:
                    cur += ch
                    wsum += 2 if ord(ch) > 0x2E80 else 1
                    if wsum >= 84 and ch in "，、；：）) ":
                        chunks.append(cur); cur, wsum = "", 0
                if cur:
                    chunks.append(cur)
                for c, chunk in enumerate(chunks):
                    rows.append([str(k + 1) if c == 0 else "", chunk])
            p = Panel(f"{title}：說明", spacing=PACK)
            p.node("t", "", table=rows, kind="table")
            figs_l.append(p)
        for ttl, rows in tables:
            p = Panel(ttl, spacing=PACK)
            p.node("t", "", table=rows, kind="table")
            figs_l.append(p)
        if not tables and tup[2]:
            p = Panel(f"{title}：程式段落與它產生的訊號", spacing=PACK)
            p.node("t", "", table=[["*行", "種類", "指定的訊號"]] + tup[2], kind="table")
            figs_l.append(p)
        if not figs_l and tup[1]:
            p = Panel(f"{title}：進出訊號", spacing=PACK)
            p.node("t", "", table=[["*方向", "對象", "訊號"]] + tup[1], kind="table")
            figs_l.append(p)
        p = figs_l
        out[lp] = (md, None)        # text only: the viewer shows the page itself
    rp = regs_path(name, pages)
    if rp:
        blocks, regs = REGS.get(name, ([], []))
        md = [f"# `{name}`：暫存器", "", "位置：" + " › ".join(trail + ["**暫存器**"]), ""]
        regs_i = RTL_REGS.get(name, [])
        bases_i = BLOCK_BASE.get(name, [])
        md += ["## 概要", "",
               f"`{name}` 的 APB 暫存器" + ("：" + "、".join(f"`{r['inst'].name}`（{r['inst'].mod.name}）" for r in regs_i) if regs_i else "") + "。" +
               ("基底：" + "、".join(f"`0x{b0:08X}`（{bn}）" for b0, bn, *_ in bases_i) + "。" if bases_i else "") +
               "每個 instance 一節：暫存器列位址對照表（位址、名稱、讀寫類型、reset 值、位元欄位與它控制或反映的邏輯），RAM 列內容配置。", ""]
        panels = []
        for r in RTL_REGS.get(name, []):
            inst, pe = r["inst"], r["penv"]
            iname, tname = inst.name, inst.mod.name
            md += [f"## `{iname}`（{tname}）", ""]
            sheet = REG_ROWS.get(name, [])
            bases = BLOCK_BASE.get(name, [])
            is_ram = tname == "s_apb_ram"
            mine = [b for b in bases if ("RAM" in b[1]) == is_ram]
            base = mine[0][0] if mine else None
            bname = mine[0][1] if mine else None
            srows = [r for r in sheet if bname and r[4] == bname]
            if tname == "s_apb_reg":
                stat0 = pe.get("R_CTRL", 0) * 4
                words = {}
                for off, kind, word, uses in r["rows"]:
                    if word is None or off is None:
                        continue
                    idx = word[word.index("[") + 1:-1]
                    pkgname = re.match(r"\s*([A-Za-z_]\w*)", idx)
                    nm = pkgname.group(1) if pkgname else ""
                    flds = []
                    for ln, st in uses:
                        for bits, sig in fields_of(st, word):
                            flds.append((bits, sig, ln))
                    words[off] = {"name": nm, "type": "RW" if kind.startswith("控制") else "RO", "reset": "",
                                  "desc": PKG_NOTE.get(nm, ""), "fields": flds, "word": word}
                for a, nm, ty, rst, _blk, desc in srows:
                    off = a - base
                    w = words.setdefault(off, {"name": nm, "type": ty, "reset": rst, "desc": "", "fields": [], "word": ""})
                    w["name"], w["type"], w["reset"] = nm, ty or w["type"], rst
                    w["desc"] = relink(desc, rp) if desc else w["desc"]
                md += [f"**位址對照表**：" + (f"基底 `0x{base:08X}`（{bname}）。" if base is not None else
                       "暫存器總表沒有這個區塊，位址欄只列區塊內偏移（基底由上層的 APB switch 決定）。") +
                       f"控制字從偏移 0x00 起，狀態字從 0x{stat0:02X} 起。欄位與訊號取自 RTL：→ 表示控制位元送到哪個訊號，← 表示狀態位元來自哪裡。", "",
                       "| 位址 | 偏移 | 名稱 | 類型 | Reset | 位元 | 欄位 / 訊號 | 說明 |", "|---|---|---|---|---|---|---|---|"]
                trows = [["*位址", "名稱", "類型", "位元", "欄位 / 訊號"]]
                for off in sorted(words):
                    w = words[off]
                    addr = f"0x{base + off:08X}" if base is not None else "—"
                    fl = w["fields"] or [("", "（RTL 沒有用到）" if w["word"] == "" else "", None)]
                    seen = set()
                    first = True
                    for bits, sig, ln in fl:
                        if (bits, sig) in seen:
                            continue
                        seen.add((bits, sig))
                        sigmd = (f"[`{mdesc(sig[2:])}`]({URL}{src}#L{ln})" if ln else "") if sig.startswith(("→", "←")) else sig
                        if sig.startswith(("→", "←")):
                            sigmd = f"`{w['word']}` " + sig[:2] + sigmd
                        nm = f"`{w['name']}`" if w["name"] else f"`{w['word']}`"
                        rst = w["reset"] if "`" in w["reset"] else f"`{w['reset']}`"
                        md.append(f"| {'`' + addr + '`' if first else ''} | {'`0x%02X`' % off if first else ''} | {nm if first else ''} | "
                                  f"{w['type'] if first else ''} | {rst if first and w['reset'] else ''} | "
                                  f"{('[' + bits + ']') if bits else ''} | {sigmd} | {w['desc'] if first else ''} |")
                        trows.append([addr if first else "", (w["name"] or w["word"]) if first else "", w["type"] if first else "",
                                      f"[{bits}]" if bits else "", (sig[:46] + "…") if len(sig) > 46 else sig])
                        first = False
                n_c = sum(1 for x in r["rows"] if x[2] and x[1].startswith("控制"))
                n_s = sum(1 for x in r["rows"] if x[2] and x[1].startswith("狀態"))
                md += ["", f"`N_CTRL` = {pe.get('N_CTRL', '?')}（RTL 用到 {n_c} 個）、`N_STAT` = {pe.get('N_STAT', '?')}（RTL 用到 {n_s} 個）。"
                       "表中沒有欄位的字可以讀寫，但沒有接到任何邏輯。", ""]
            else:
                conns = [(k, v) for k, v in inst.conns.items() if not re.search(r"apb|clk|rst", k)]
                layout = RAM_MAPS.get((name, iname))
                if tname == "s_apb_ram":
                    depth, width = pe.get("R_CTRL"), pe.get("R_WIDTH")
                    md += [f"APB 可讀寫的 RAM：{depth if depth else '?'} 字 × {width if width else '?'} bit，"
                           "APB 寫入、使用端用 `i_addr` 讀出（APB 存取時優先）。" +
                           (f"基底 `0x{base:08X}`（{bname}）。" if base is not None else ""), ""]
                trows = None
                if layout:
                    sections = layout if isinstance(layout, list) else [("位址對照表", layout[0], layout[1])]
                    trows, extra = None, []
                    for title, intro, rows_l in sections:
                        md += [f"### {title}", ""] + ([relink(intro, rp), ""] if intro else [])
                        if not rows_l:
                            continue
                        md += ["| 位址 | 偏移 | 內容 | 位元 | 說明 |", "|---|---|---|---|---|"]
                        tr = [["*位址", "內容", "位元", "說明"]]
                        for off, what, bits, desc in rows_l:
                            rng = re.fullmatch(r"0x([0-9A-Fa-f]+)–0x([0-9A-Fa-f]+)", off) if isinstance(off, str) else None
                            if rng and base is not None:
                                addr = f"0x{base + int(rng.group(1), 16):08X}–0x{base + int(rng.group(2), 16):08X}"
                            elif isinstance(off, int):
                                addr = f"0x{base + off:08X}" if base is not None else f"+0x{off:X}"
                            else:
                                addr = off
                            o = f"`0x{off:03X}`" if isinstance(off, int) else ""
                            md.append(f"| {('`' + addr + '`') if addr else ''} | {o} | {relink(what, rp)} | {bits} | {relink(desc, rp)} |")
                            for k, (bt, dd, ww) in enumerate(zip((bits or "").split("<br/>") + [""] * 3, (desc or "").split("<br/>"),
                                                                 (what or "").split("<br/>") + [""] * 3)):
                                strip = lambda x: re.sub(r"[`*]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", x))
                                dd = strip(dd)
                                tr.append([addr if k == 0 else "", strip(ww), bt, dd[:50] + ("…" if len(dd) > 50 else "")])
                        md.append("")
                        p2 = Panel(f"{iname}：{title}", spacing=PACK)
                        p2.node("t", "", table=tr, kind="table")
                        extra.append(p2)
                    panels.extend(extra)
                    trows = "done"
                pass
                if trows is None:
                    trows = [["*埠", "接到"]] + [[k, v[:48]] for k, v in conns]
            if trows != "done":
                p = Panel(f"{iname}（{tname}）", spacing=PACK)
                p.node("t", "", table=trows, kind="table")
                panels.append(p)
        if blocks:
            md += ["## 相關", "",
                   f"取自[暫存器總表]({link(rp, Path('system/registers.md'))})。多實例的區塊列實例 0 的位址。", "",
                   "| 基底 | 區塊 | RTL | 間距 / 數量 | 暫存器數 |", "|---|---|---|---|---:|"] + [relink(l, rp) for l in blocks] + [""]
        if panels:                    # one sheet: every table side by side, control and status words apart
            tables = []
            for pp in panels:
                rows = pp.nodes["t"].table
                if pp.title.endswith("（s_apb_reg）") and len(rows) > 12:
                    parts, cur = {"RW": [], "RO": []}, "RW"
                    for r in rows[1:]:
                        cur = r[2] if r[2] in parts else cur
                        parts[cur].append(r)
                    for ty, label in (("RW", "控制字（RW）"), ("RO", "狀態字（RO）")):
                        if parts[ty]:
                            tables.append((f"{pp.title}：{label}", [rows[0]] + parts[ty]))
                else:
                    tables.append((pp.title, rows))
            sheet = Panel(f"{name} 暫存器位址對照", spacing=dict(PACK, **{"elk.aspectRatio": "1.8", "elk.spacing.nodeNode": "28"}))
            for k, (ttl, rows) in enumerate(tables):
                sheet.node(f"t{k}", ttl.replace("`", ""), table=rows, kind="table")
            panels = [sheet]
            md[7:7] = ["## 圖", ""] + figure(rp.stem, "暫存器")
        out[rp] = ("\n".join(md).rstrip() + "\n", ("fig", panels, "暫存器") if panels else None)
    return out


def split_fragment(name):
    """Hand text of a module: (first paragraph = overview fallback, the rest)."""
    desc, _ = fragment(name)
    if not desc:
        return "", ""
    paras = desc.split("\n\n")
    if paras and not paras[0].lstrip().startswith(("|", "#", "```", "-", "<")):
        return paras[0].strip(), "\n\n".join(paras[1:]).strip()
    return "", desc.strip()


def overview_of(name):
    """功能綜觀 of a module: hand OVERVIEW, else the first paragraph of its hand text, else its
    logic description."""
    if name in OVERVIEW:
        return OVERVIEW[name].strip()
    first, _ = split_fragment(name)
    intro = NOTES.get(name, {}).get("intro", "")
    if first or intro:
        return "\n\n".join(x for x in (first, intro) if x)
    for d in NOTES.get(name, {}).get("details", []):
        return first_sentence(d["text"])
    d = logic_desc(name, "logic")
    return d if d and not d.startswith("detail:") else ""


def tidy_hand(text, mod, has_regs):
    """Hand text under 運作機制, put into one shape on every page:
    an optional 時脈 line, then ### sections named after mechanisms (### 介面 first, ### 時序 last).
    Dropped: what the page shows elsewhere (file / source / instance tables, the structure sketch,
    parameter and register tables), wrapper headings that only repeat the module name or say
    「行為」, step numbers and 「（`module`）」 suffixes of headings."""
    text = re.sub(r"(實例：\[[^\]]*\]\([^)]*\)。)(#)", r"\1\n\n\2", text)
    blocks = re.split(r"\n{2,}", text.strip())
    keep, clock = [], ""
    for blk in blocks:
        head = blk.split("\n", 1)[0]
        if re.match(r"^\|\s*(檔案|模組)\s*\|\s*(行數|原始碼)", head):
            continue
        if re.match(r"^實例：", blk) or re.match(r"^\|\s*參數\s*\|", head):
            continue
        if has_regs and (re.match(r"^\|\s*Offset\s*\|", head) or re.match(r"^基底 `0x", blk)):
            continue
        if re.match(r"^\|\s*項目\s*\|\s*值\s*\|", head):
            for row in blk.split("\n")[2:]:
                cells = [c.strip() for c in row.strip("|").split("|")]
                if cells and cells[0] == "時脈":
                    clock = "時脈：" + cells[1] + "。"
            continue
        keep.append(blk)
    text = "\n\n".join(keep)
    drop = ["參數", "介面"] + (["內部結構"] if mod.insts else []) + (["暫存器"] if has_regs else [])
    names = {mod.name} | {i.mod.name for i in mod.insts}
    # parse into (level, title, body) sections
    secs, cur = [], [0, "", []]
    for line in text.split("\n"):
        m = re.match(r"^(#{2,6})\s+(.*)$", line)
        if m:
            secs.append(cur)
            cur = [len(m.group(1)), m.group(2).strip(), []]
        else:
            cur[2].append(line)
    secs.append(cur)
    out, skip_lvl, shift = [], None, []      # shift: stack of (level, amount) for promoted subtrees
    for lvl, title, body in secs:
        if lvl and skip_lvl is not None and lvl > skip_lvl:
            continue
        skip_lvl = None
        while shift and lvl and lvl <= shift[-1][0]:
            shift.pop()
        if not lvl:
            out.append((0, "", body))
            continue
        t = re.sub(r"^\d+\.\s*", "", title)
        bare = re.sub(r"`", "", t).strip()
        if bare in drop:
            skip_lvl = lvl
            continue
        m = re.match(r"^`(\w+)`(?:（(.*)）)?$", t)
        wrapper = (m and m.group(1) in names) or bare in ("行為", "I2C", "UART", "SPI / QSPI")
        if wrapper:
            sub = m.group(2) if m and m.group(2) else ""
            shift.append((lvl, 1))
            if sub:
                out.append((lvl, sub, body))
            else:
                out.append((0, "", body))
            continue
        t = re.sub(r"（`(\w+)`）$", lambda x: "" if x.group(1) in names else x.group(0), t)
        out.append((lvl - sum(a for _, a in shift), t, body))
    lv = [l for l, _, _ in out if l]
    base = min(lv) if lv else 3
    secs = [(l - base + 3 if l else 0, t, "\n".join(b).strip()) for l, t, b in out]
    # 介面 first, 時序 last (top-level sections with their subsections)
    head = [x for x in secs if not x[0]]
    tops, curg = [], None
    for x in secs:
        if not x[0]:
            continue
        if x[0] == 3 or curg is None:
            curg = [x]
            tops.append(curg)
        else:
            curg.append(x)
    rank = lambda g: 0 if g[0][1] == "介面" else 2 if g[0][1] == "時序" else 1
    tops.sort(key=rank)
    parts = ([clock] if clock else []) + [b for _, _, b in head if b]
    for g in tops:
        for l, t, b in g:
            parts.append("#" * min(l, 6) + " " + t + ("\n\n" + b if b else ""))
    return re.sub(r"\n{3,}", "\n\n", "\n\n".join(p for p in parts if p)).strip()


def demote(text, by=None):
    """Shift headings so the shallowest one becomes ### (by=None) or by a fixed amount."""
    if by is None:
        lv = [len(h) for h in re.findall(r"^(#{1,6}) ", text, re.M)]
        by = 3 - min(lv) if lv else 0
    return re.sub(r"^(#{1,5}) ", lambda m: "#" * min(6, len(m.group(1)) + by) + " ", text, flags=re.M)


def endpoint_name(x, name_of, labels, io):
    if isinstance(x, tuple) and x[0] == "LOGIC":
        return "本層邏輯：" + labels[x]["label"].split("<br/>")[0]
    if isinstance(x, tuple):
        if x[1] == "其他":
            return "本模組的" + ("輸入埠" if x[0] == "IN" else "輸出埠")
        return f"埠 `{x[1]}`"
    return f"`{name_of.get(x, '?')}`"


def subblock_section(mod, page, pages, drawn, edges, labels, note):
    """## 子區塊: every instance and every logic block of the block view, each with what it does
    here, what it connects to, how it is configured and the branch it is in."""
    name_of = {id(i): i.name for i in drawn}
    groups = OrderedDict()                  # instances with one shared description are listed once
    for inst in drawn:
        key = (mod.name, "*" + inst.mod.name)
        if key in SUBBLOCK or (sum(1 for i in drawn if i.mod is inst.mod) > 3 and (mod.name, inst.name) not in SUBBLOCK):
            groups.setdefault(("mod", inst.mod.name), []).append(inst)
        else:
            groups.setdefault(("inst", id(inst)), []).append(inst)
    summary, body = [], []
    for (kind, _), insts in groups.items():
        first = insts[0]
        child = first.mod.name
        role = SUBBLOCK.get((mod.name, first.name)) if kind == "inst" else SUBBLOCK.get((mod.name, "*" + child))
        auto = not role
        if not role:
            ov = overview_of(child)
            role = first_sentence(ov) if ov else ""
        title = "、".join(f"`{i.name}`" for i in insts) if len(insts) <= 4 else f"`{first.name}` 等 {len(insts)} 個"
        mlink = f"[`{child}`]({link(page, pages[child])})" if child in pages else f"`{child}`"
        summary.append(f"| {title} | {mlink} | {first_sentence(relink(role, page)) if role else '—'} |")
        body += [f"### {title}（{mlink}）", ""]
        if role:
            body += [emphasize(relink(role, page)), ""]

    seen = set()
    for k, b in labels.items():
        if not logic_used(k, b, edges, note):
            continue
        lbl = b["label"].split("<br/>")[0]
        lp = logic_path(mod.name, b["id"], pages)
        desc = logic_desc(mod.name, b["id"])
        if lbl in seen:
            continue
        seen.add(lbl)
        text = SUBBLOCK.get((mod.name, "logic:" + b["id"])) or desc
        if text.startswith("detail:"):
            d = next((d for d in note.get("details", []) if d["slug"] == desc.split(":", 1)[1]), None)
            text = d["text"].split("\n\n")[0] if d else ""
        summary.append(f"| 本層邏輯：{lbl} | — | {first_sentence(relink(text, page)) if text else '本模組自己的 assign / always'} |")
        body += [f"### 本層邏輯：{lbl}", ""]
        if text:
            body += [emphasize(relink(text, page)), ""]
        if lp:
            body += [f"詳細說明見「[{lbl}]({lp.name})」。", ""]

    if not summary:
        return []
    return ["## 子區塊", ""] + body


def render(mod, mods, pages, crumbs):
    page = pages[mod.name]
    drawn, edges, wide, fan = connectivity(mod)
    note = NOTES.get(mod.name, {})
    edges, labels = split_logic(edges, note)
    src = rel_src(mod)
    nlines = mod.text.count("\n") + 1
    out = [f"# `{mod.name}`", ""]
    trail = [f"[`{m}`]({link(page, pages[m])})" for m, _ in crumbs.get(mod.name, [])]
    if mod.name != TOP:
        inst = crumbs[mod.name][-1][1]
        out += ["位置：" + " › ".join(trail + [f"**`{mod.name}`**（`{inst}`）"]), ""]
    # 1. overview
    ov = overview_of(mod.name)
    out += ["## 功能綜觀", "", emphasize(relink(ov, page)) if ov and "\n" not in ov else
            re.sub(r"^([^\n]*?。)", lambda m: m.group(1) if "**" in m.group(1) or m.group(1).count("`") % 2 else f"**{m.group(1)}** ", relink(ov, page), count=1) if ov else "（無）", ""]
    # 2. block view
    panel = block_panel(mod, drawn, edges, note, labels, pages) if drawn else symbol_panel(mod, pages)
    out += ["## 方塊圖", ""] + figure(page.stem, f"{mod.name} block view")
    if drawn:
        out += ["每個方塊的功能見下一節「子區塊」；雙框方塊可點進下一層。", ""]
    else:
        out += ["沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。", ""]
    if branch_chains(mod):
        out += ["標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。", ""]
    # 3. sub-blocks, or how a leaf works
    _, rest = split_fragment(mod.name)
    rest = tidy_hand(rest, mod, bool(regs_path(mod.name, pages))) if rest else ""
    how = logic_desc(mod.name, "logic")
    how = "" if how.startswith("detail:") else how
    if drawn:
        out += subblock_section(mod, page, pages, drawn, edges, labels, note)
        work = [x for x in (rest, MODULE_MORE.get(mod.name, "")) if x]
    else:
        work = [x for x in ((how if how != ov else ""), rest, MODULE_MORE.get(mod.name, "")) if x]
    dets = [f"- [{d['title']}]({detail_path(mod.name, d, pages).name})：{first_sentence(d['text'])}"
            for d in note.get("details", [])]
    if work or dets:
        out += ["## 運作機制", ""]
        if dets:
            out += ["各機制的說明頁：", ""] + dets + [""]
        out += [demote(relink(w, page)) + "\n" for w in work]
    # 4. branches
    params = module_params(mod)
    uses = [(m, i) for m in mods.values() for i in m.insts if i.mod is mod and m.name in pages]
    over = [(m, i, inst_params(i)) for m, i in uses]
    out += branch_section(mod, page, params, over)
    # 5. registers
    rp = regs_path(mod.name, pages)
    if rp:
        insts = "、".join(f"`{r['inst'].name}`" for r in RTL_REGS.get(mod.name, []))
        out += ["## 暫存器", "", f"[暫存器位址與欄位]({rp.name})" + (f"：{insts}" if insts else "") +
                (f"，共 {len(REGS[mod.name][1])} 個暫存器" if mod.name in REGS and REGS[mod.name][1] else "") + "。", ""]
    # 6. reference (folded)
    ref = []
    if params:
        ref += ["<details markdown=\"1\"><summary>參數（" + str(len(params)) + "）</summary>", "",
                "| 參數 | 預設值 | 原始碼註解 |", "|---|---|---|"] + \
               [f"| `{n}` | `{mdesc(v)}` | {mdesc(c)} |" for n, v, c in params] + ["", "</details>", ""]
    if any(o for *_, o in over):
        ref += ["<details markdown=\"1\"><summary>上層實例化時覆寫的參數</summary>", "",
                "| 上層 | instance | 覆寫的參數 |", "|---|---|---|"] + \
               [f"| [`{m.name}`]({link(page, pages[m.name])}) | [`{i.name}`]({URL}{rel_src(m)}#L{i.line}) | " +
                ("、".join(f"`{k} = {mdesc(v)}`" for k, v in o.items()) or "（全部預設）") + " |" for m, i, o in over] + \
               ["", "</details>", ""]
    if mod.insts and edges:
        name = {id(i): i.name for i in drawn}
        rows = []
        for (a, z), lst in edges.items():
            def nm(x, io):
                if isinstance(x, tuple) and x[0] == "LOGIC":
                    return labels[x]["label"].split("<br/>")[0]
                return x[1] + io if isinstance(x, tuple) else name.get(x, "?")
            nets = sorted({m for k, p, q, m in lst})
            more = f" …（共 {len(nets)}）" if len(nets) > 8 else ""
            rows.append(f"| `{nm(a, '（輸入）')}` | `{nm(z, '（輸出）')}` | {label_of(lst)} | " + "、".join(f"`{x}`" for x in nets[:8]) + more + " |")
        extra = []
        for n, (a, cnt) in sorted(wide.items()):
            who = a[1] if isinstance(a, tuple) else a.name
            extra.append(f"`{n}`（{who} → {cnt} 個）")
        ref += ["<details markdown=\"1\"><summary>連線明細（" + str(len(rows)) + "）</summary>", ""] + \
               (["連到多個 instance、沒有畫出的訊號：" + "、".join(extra) + "。", ""] if extra else []) + \
               ["| 從 | 到 | 種類 | 訊號 |", "|---|---|---|---|"] + rows + ["", "</details>", ""]
    asserts = [i for i in mod.insts if is_assert(i)]
    if asserts:
        ref += ["Assertion instance（不畫）：" + "、".join(f"`{i.name}`（{i.mod.name}）" for i in asserts) + "。", ""]
    prow = [f"| `{n}` | {'輸入' if d == 'input' else '輸出' if d == 'output' else d} | {('`' + mod.widths[n] + '`') if mod.widths.get(n) else '1'} |"
            for n, d in mod.ports.items()]
    ref += ["<details markdown=\"1\"><summary>埠（" + str(len(prow)) + "）</summary>", "",
            "| 埠 | 方向 | 寬度或型別 |", "|---|---|---|"] + prow + ["", "</details>", ""]
    users = OrderedDict()
    for m in mods.values():
        for i in m.insts:
            if i.mod is mod and m.name in pages:
                users.setdefault(m.name, []).append(i.name)
    if users:
        ref += ["被誰使用：" + "；".join(f"[`{m}`]({link(page, pages[m])})（" + "、".join(f"`{x}`" for x in xs) + "）"
                                      for m, xs in users.items()), ""]
    out += (["## 相關", ""] + [ref[-2], ""]) if users else []
    return "\n".join(out), panel


BOARDS = {}         # board folder -> {"define": {name: value}, "param": {name: rhs}} from HOLOLINK_def.svh


def board_defs(up):
    out = {}
    for f in sorted((Path(up) / "fpga").rglob("HOLOLINK_def.svh")):
        rel = f.relative_to(Path(up) / "fpga")
        board = rel.parts[1] if len(rel.parts) > 1 else rel.parts[0]
        t = blank_comments(f.read_text(errors="replace"))
        d = {m.group(1): (m.group(2) or "").strip() for m in re.finditer(r"`define\s+(\w+)[ \t]*([^\n]*)", t)}
        p = {}
        for m in re.finditer(r"\blocalparam\b[^;=]*?\b(\w+)\s*(?:\[[^\]]*\]\s*)*=\s*([^;]+);", t):
            p[m.group(1)] = re.sub(r"\s+", " ", m.group(2)).strip()
        out[board] = {"define": d, "param": p, "file": str(Path("fpga") / rel)}
    return out


def branch_chains(mod):
    """Generate-if chains and `ifdef chains of a module body: [{kind, items: [(cond, a, z)]}]
    (cond None = else; lines a..z of each branch)."""
    t, raw = mod.text, UNMASKED.get(id(mod.text), mod.text)
    st0 = text_module_start(mod)
    line = lambda p: t.count("\n", 0, p) + 1
    procs = [(a, z) for a, z, kw in statements(mod) if kw.startswith("always")]
    for m in re.finditer(r"\b(function|task|initial)\b", t[st0:mod.end]):
        e = re.search(r"\bend" + m.group(1) + r"\b|\bend\b", t[st0 + m.end():mod.end])
        if e:
            procs.append((line(st0 + m.start()), line(st0 + m.end() + e.end())))
    inproc = lambda ln: any(a <= ln <= z for a, z in procs)

    def match_end(p):                         # p: position right after `begin`
        depth = 1
        for tk in re.finditer(r"\b(begin|end)\b", t[p:mod.end]):
            depth += 1 if tk.group(1) == "begin" else -1
            if depth == 0:
                return p + tk.end()
        return mod.end
    chains, seen = [], set()
    for m in re.finditer(r"\bif\s*\(", t[st0:mod.end]):
        p = st0 + m.start()
        if p in seen or re.search(r"\belse\s*$", t[max(st0, p - 20):p]) or inproc(line(p)):
            continue
        items, q = [], p
        while True:
            pm = re.match(r"if\s*\(", t[q:])
            if pm:
                close = balanced(t, q + pm.end() - 1)
                bm = re.match(r"\s*begin\b", t[close:])
                if not bm:
                    break
                cond = " ".join(raw[q + pm.end():close - 1].split()).replace("`", "")
                seen.add(q)
                e = match_end(close + bm.end())
                items.append((cond, line(q), line(e)))
            else:
                bm = re.match(r"begin\b", t[q:])
                e = match_end(q + bm.end())
                items.append((None, line(q), line(e)))
                break
            em = re.match(r"\s*else\s+", t[e:])
            if not em:
                break
            q = e + em.end()
            if not re.match(r"if\s*\(|begin\b", t[q:]):
                break
        if items:
            chains.append({"kind": "if", "items": items})
    # `ifdef chains
    stack = []
    for m in re.finditer(r"`(ifdef|ifndef|elsif|else|endif)\b\s*(\w*)", t[st0:mod.end]):
        p, kw, nm = st0 + m.start(), m.group(1), m.group(2)
        if kw in ("ifdef", "ifndef"):
            stack.append({"kind": "ifdef", "items": [(("!" if kw == "ifndef" else "") + nm, line(p), None)]})
        elif stack and kw in ("elsif", "else"):
            c = stack[-1]
            c["items"][-1] = c["items"][-1][:2] + (line(p),)
            c["items"].append((nm if kw == "elsif" else None, line(p), None))
        elif stack and kw == "endif":
            c = stack.pop()
            c["items"][-1] = c["items"][-1][:2] + (line(p),)
            chains.append(c)
    chains.sort(key=lambda c: c["items"][0][1])
    return chains


def module_params(mod):
    """[(name, default, comment)] of the module's #( ... ) header; comment from the source line."""
    t, raw = UNMASKED.get(id(mod.text), mod.text), RAW.get(mod.path, mod.text)
    m = re.search(r"\bmodule\s+" + re.escape(mod.name) + r"\b\s*(?:import[^;]*;\s*)*#\s*\(", t)
    if not m:
        return []
    a = m.end() - 1
    z = balanced(t, a)
    out = []
    for pm in re.finditer(r"\bparameter\b(?:\s+(?:int|integer|logic|bit|string|real))?(?:\s*\[[^\]]*\])?\s*([A-Za-z_]\w*)\s*=\s*", t[a:z]):
        st = a + pm.end()
        depth, i = 0, st
        while i < z - 1:
            c = t[i]
            if c in "([{":
                depth += 1
            elif c in ")]}":
                depth -= 1
            elif c == "," and depth == 0:
                break
            i += 1
        val = re.sub(r"\s+", " ", t[st:i]).strip()
        line = raw[raw.rfind("\n", 0, st) + 1: raw.find("\n", st)]
        cm = re.search(r"//\s*(.*)$", line)
        out.append((pm.group(1), val, cm.group(1).strip() if cm else ""))
    return out


def inst_params(inst):
    """Parameter overrides written at an instance: {name: value}."""
    t = UNMASKED.get(id(inst.parent.text), inst.parent.text)
    pm = re.match(re.escape(inst.mod.name) + r"\s*#\s*\(", t[inst.pos:])
    out = {}
    if pm:
        st = inst.pos + pm.end() - 1
        for tok in split_top(t[st + 1:balanced(t, st) - 1]):
            m = re.match(r"\s*\.(\w+)\s*\((.*)\)\s*$", tok, re.S)
            if m:
                out[m.group(1)] = re.sub(r"\s+", " ", m.group(2)).strip()
    return out


def branch_section(mod, page, params, over):
    """## 條件分支：every generate-if / `ifdef in the module, grouped by the parameter or macro that
    selects it: what each branch contains, and the values that select it (module default, what
    each parent passes, and the board HOLOLINK_def.svh files)."""
    chains = branch_chains(mod)
    if not chains:
        return []
    src, pnames = rel_src(mod), {n for n, _, _ in params}
    dflt = {n: v for n, v, _ in params}
    groups = OrderedDict()
    for c in chains:
        names = tuple(sorted(n for n in set(re.findall(r"[A-Za-z_]\w*", re.sub(r'"[^"]*"', " ", " ".join(x[0] or "" for x in c["items"]))))
                             if len(n) > 1 and n not in ("TRUE", "FALSE")))
        groups.setdefault((c["kind"], names), []).append(c)
    lnk = lambda a, z: f"[L{a}–L{z}]({URL}{src}#L{a}-L{z})"
    md = ["## 條件分支", "",
          "RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。", ""]
    SIM_ONLY = {"ASSERT_ON", "SIMULATION", "FV_ASSERT_ON", "DV_REDUCED"}
    for key in list(groups):                 # verification-only branches generate nothing in hardware
        kind, names = key
        note = COND_NOTES.get((mod.name, "/".join(names))) or next((COND_NOTES[(mod.name, n)] for n in names if (mod.name, n) in COND_NOTES), "")
        if (names and set(names) <= SIM_ONLY) or note.startswith("SVA") or mod.name == "axis_checker":
            del groups[key]
    if not groups:
        return []
    for (kind, names), cs in groups.items():
        md += [f"### " + (" / ".join(f"`{n}`" for n in names) or f"`{cs[0]['items'][0][0]}`（generate 迴圈內）"), ""]
        note = COND_NOTES.get((mod.name, "/".join(names))) or \
            next((COND_NOTES[(mod.name, n)] for n in names if (mod.name, n) in COND_NOTES), None) or \
            next((COND_NOTES[(None, n)] for n in names if (None, n) in COND_NOTES), None)
        if note:
            md += [relink(note, page), ""]
        elif os.environ.get("COND_MISSING"):
            print("MISSING", mod.name, names, file=sys.stderr)
        rows, rest = [], OrderedDict()
        for c in cs:
            for cond, a, z in c["items"]:
                if kind == "ifdef":
                    cd = (f"未定義 `{cond[1:]}`" if cond.startswith("!") else f"定義了 `{cond}`") if cond else \
                        ("`else`：未定義 " + c["items"][0][0] if not c["items"][0][0].startswith("!") else "`else`：定義了 " + c["items"][0][0][1:])
                else:
                    cd = f"`{cond}`" if cond else "以上條件都不成立（`else`）"
                insts = [i for i in mod.insts if a <= i.line <= (z or a)]
                if insts:
                    rows.append(f"| {cd} | " + "、".join(f"`{i.name}`（{i.mod.name}）" for i in insts) + " |")
                else:
                    rest.setdefault(cd, []).append(1)
        if rows:
            md += ["| 條件 | 產生的子區塊 |", "|---|---|"] + list(OrderedDict.fromkeys(rows)) + [""]
        if rest:
            md += ["只改變本模組自己邏輯的條件：" + "、".join(rest) + "。", ""]
        vals = []
        for n in names:
            if n in pnames:
                vals.append(f"`{n}` 預設 `{mdesc(dflt[n])}`")
                for m, i, o in over:
                    if n in o:
                        v = o[n]
                        line = f"`{m.name}` 的 `{i.name}` 傳入 `{mdesc(v)}`"
                        ref = re.match(r"(\w+)", v)
                        per = [(bd, BOARDS[bd]["param"][ref.group(1)]) for bd in BOARDS if ref and ref.group(1) in BOARDS[bd]["param"]]
                        if per:
                            line += "；各板級：" + "、".join(f"{bd} `{mdesc(x)}`" for bd, x in per)
                        vals.append(line)
            elif kind == "ifdef" and BOARDS:
                on = [bd for bd in BOARDS if n in BOARDS[bd]["define"]]
                off = [bd for bd in BOARDS if n not in BOARDS[bd]["define"]]
                vals.append(f"`{n}`：" + ("定義於 " + "、".join(bd + (f"（`{BOARDS[bd]['define'][n]}`）" if BOARDS[bd]["define"][n] else "") for bd in on) if on else "各板級都未定義") +
                            ("；未定義於 " + "、".join(off) if on and off else ""))
        if vals:
            md += ["設定值：", ""] + [f"- {v}" for v in vals] + [""]
    names_all = [g[1] for g in groups]
    title = "、".join(" / ".join(nm) or "迴圈內條件" for nm in names_all)
    return md[:4] + [f'<details markdown="1"><summary>{len(groups)} 組條件：{title}</summary>', ""] + md[4:] + ["</details>", ""]


def reading_page():
    tools = "../../../tools/blocks_notes.py"
    return "\n".join([
        "# 圖的讀法", "",
        "[← top view](../README.md)", "",

        "**擺放**：資料由左往右流。本模組的輸入埠固定在最左欄、輸出埠在最右欄（灰色圓角框）；其餘方塊依資料流分欄，"
        "讓每條線跨過的欄數最少，同一欄由上往下排，盡量和上游方塊對齊。同一欄的方塊靠左對齊、寬度相同（以 40 px 為單位），"
        "排成整齊的格子；一側接了很多線的方塊會加高，讓每條線有自己的位置。沒有 axis / APB 連線的 instance 集中在圖下方另一區。"
        "`ifdef 與 generate if 的條件畫成虛線框（框的標題是最內層的條件，例如 `ifdef SENSOR_TX_IF_INST`；完整條件列在「子區塊」與「條件分支」），"
        "同一欄上下相鄰、條件相同的方塊共用一個框；框是排版完成後才畫上的，不會打亂對齊。generate for 的方塊畫成疊框，"
        "迴圈（例如每個 host 埠一份）列在「子區塊」。圖上只放名稱，每個方塊的說明在圖下方的「子區塊」。",
        "",
        "**連線**：只有水平與垂直兩種走向。線一律接在方塊側邊的中間：只有一條線時接在正中央，"
        "同一側有多條線時以中央為準、上下對稱排開（間距 22 px）。兩端都在中央附近而能對齊時畫成直線；"
        "要換列時先水平直走，到目標那一欄前的通道才轉彎（垂直段放在通道右側 24 px 處，同一通道再有別的線就每條往左 14 px），"
        "最後短短一段進入方塊。兩條線交叉時，水平線以小半圓跳過垂直線，表示兩者沒有相連。"
        "標籤直接寫在線上：線在文字前後斷開（──── tx_axis_* ───▶），放在線從來源出發的那一段；線的名稱和它連到的埠相同時不再重複標示；那一段放不下（會壓到別的線、方塊或標籤）時才改放在線的上方或下方。",
        "",
        "| 線 | 意思 |",
        "|---|---|",
        "| 黑色粗線 | axis。標籤是 bus 名稱（net 名稱去掉 `tdata`、`tvalid` 等欄位，例如 `tx_axis_*`）；"
        "同一對方塊之間的其他訊號列在「連線明細」 |",
        "| 藍線 | APB |",
        f"| 棕線 | 人工註解補上的控制關係（[`tools/blocks_notes.py`]({tools})），例如 FSM 讀寫哪個 RAM |",
        "| 灰色細虛線 | 其他訊號。只在它是兩部分之間唯一的連接時畫一條，標籤是其中一個訊號名（「…」表示還有別的）；全部列在「連線明細」 |",
        "",
        "**顏色**：方塊的顏色代表模組的功能，和層級無關；本身還有子 instance 的模組用雙框表示（點了會到它的頁面）。"
        "方框內第一行是 instance 名稱，第二行是 module。",
        "",
        "| 顏色 | 代表 | 例 |",
        "|---|---|---|",
    ] + [f"| `{fill}` | {c} | {CAT_EXAMPLE[c]} |" for c, fill, _s, _r in CATEGORIES] + [
        "| `#fff3d6` 六角形 | 本模組自己的 always / assign 邏輯（狀態機、RAM 陣列、拼接等），名稱取自人工註解 | Header 狀態機、狀態 RAM |",
        "| `#eeeeee` 圓角框 | 本模組的埠 | `i_hif_axis_*` |",
        "",
        "沒有子 instance 的模組畫成符號圖：中間是模組，左邊是輸入埠、右邊是輸出埠，同一個 axis bus 或 APB 合成一個框；"
        "時脈與 reset 不畫。圖上每個方塊都可以點：instance 連到該模組的頁面；"
        "黃色六角形（本層邏輯）連到說明它的機制頁，沒有機制頁時連到模組頁「子區塊」中的那一項；暫存器方塊"
        "（`s_apb_reg`、`s_apb_ram`）連到所在模組的暫存器頁；機制圖裡寫到 instance 或模組名稱的方塊也連到該模組。",
        "",
        "連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，"
        "經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。機制圖另有自己的圖例，畫在圖下方。",
        "",
        "文字頁只說明功能與機制，不列原始碼行號、埠與訊號清單。頁面分三種，各有固定的章節順序（沒有內容的章節省略）：",
        "",
        "| 頁面 | 標題 | 章節 |",
        "|---|---|---|",
        "| 模組頁 | `模組` | 功能綜觀 → 方塊圖 → 子區塊（總表，再逐一說明每個 instance 與本層邏輯的功能）→ 運作機制 → 條件分支 → 暫存器 → 相關 |",
        "| 機制頁 | `模組`：機制名稱 | 概要 → 重點 → 圖 → 運作 → 相關 |",
        "| 暫存器頁 | `模組`：暫存器 | 概要 → 圖 → 每個暫存器 instance 一節 → 相關 |",
        "",
        "功能綜觀、子區塊與運作機制是依原廠 RTL 整理的描述，其餘由 "
        "[`tools/gen_blocks.py`](../../../tools/gen_blocks.py) 從固定 commit 的原始碼產生。"
        "在 `viewer.html` 的文字模式，模組頁的方塊圖直接畫在頁面中，點方塊進入該子區塊的頁面。"
        "機制頁的檔名是 `<模組>-<短名>.md`（例如 `dp_pkt_top-fsm`、`eth_pkt-vlan`），暫存器頁是 `<模組>-regs.md`。",
        "",
        "**暫存器頁**（點 `u_reg_map`、`u_config_ram` 等 APB 暫存器方塊）：從 RTL 直接整理——"
        "`s_apb_reg` 列出每個用到的控制字與狀態字、偏移（控制字從 0x00、狀態字從 `R_CTRL × 4` 起）與使用它的那一行；"
        "`s_apb_ram` 列出深度、寬度與內容配置；總表裡有的區塊再附上總表的欄位。"
        "暫存器頁有一張位址對照圖；本層邏輯頁只有文字。在 viewer 裡點方塊會切到該頁的圖，沒有圖的頁面直接顯示文字，上方「文字」按鈕可看任何一張圖所屬頁面的內容。",
        "",
    ]) + "\n"


CAT_EXAMPLE = {
    "時間・跨時脈・reset": "`ptp_top`、`data_sync`、`streaming_cdc`、`reset_gen`",
    "控制・暫存器・周邊": "`s_apb_reg`、`apb_intc_top`、`glb_ctrl_top`、`sys_init`、`i2c_ctrl_fsm`、`spi_ctrl_fsm`、`uart_ctrl_fsm`",
    "資料路徑・緩衝": "`rx_parser`、`packetizer_top`、`dp_pkt_top`、`eth_pkt`、`axis_buffer`、`sc_fifo`、`data_gen`，以及其他沒有列在上面的模組",
}


def link_detail(panels, mod, mods, pages):
    """Boxes of a detail diagram that name an instance under the module, or a module with a page,
    link to that module's page (the page's own module is not linked)."""
    insts = {}

    def walk(m):
        for i in m.insts:
            insts.setdefault(i.name, i.mod.name)
            walk(i.mod)
    walk(mod)
    for p in panels:
        for n in p.nodes.values():
            if n.kind not in ("hier", "inst", "logic", "state"):
                continue
            for tok in re.findall(r"[A-Za-z_]\w+", n.title):
                target = insts.get(tok) or (tok if tok in pages else None)
                if target and target != mod.name and target in pages:
                    n.url = REPO + str(pages[target])
                    pass
                    break
    return panels


def regmap_page(out, pages, mods):
    """All register blocks and APB RAMs on one page, by address: the address-map tables of every
    <module>-regs.md, with their links rewritten for system/."""
    target = Path("system/regmap.md")
    entries = []
    for path, md in out.items():
        if not path.name.endswith("-regs.md"):
            continue
        name = path.name[:-len("-regs.md")]
        if not any(r["inst"].mod.name != "m_apb_reg" for r in RTL_REGS.get(name, [])) and name not in REGS:
            continue                    # an APB master only (sys_init): no address space of its own
        lines = md.split("\n")
        try:
            a = next(i for i, l in enumerate(lines) if l.startswith("## `"))
        except StopIteration:
            continue
        z = next((i for i, l in enumerate(lines) if l.startswith("## 相關")), len(lines))
        body = []
        for l in lines[a:z]:
            if l.startswith("#"):
                l = "#" + l
            def fix(m):
                u = m.group(1)
                if re.match(r"(https?:|#|\.\./)", u):
                    return "](" + u + ")"
                return "](../" + str(path.parent / u) + ")"
            body.append(re.sub(r"\]\(([^)]+)\)", fix, l))
        bases = [b for b in BLOCK_BASE.get(name, [])]
        base = min((b[0] for b in bases), default=None)
        kinds = "、".join(f"`{r['inst'].name}`（{r['inst'].mod.name}）" for r in RTL_REGS.get(name, []))
        entries.append((base if base is not None else 1 << 40, name, path, kinds, bases, body))
    entries.sort(key=lambda e: (e[0], e[1]))
    md = ["# 暫存器與 RAM 對照總表", "", "[← top view](../README.md)", "",
          "所有 APB 暫存器區塊（`s_apb_reg`）與 APB RAM（`s_apb_ram`）的位址對照，依基底位址排列，每一段就是各模組暫存器頁的位址對照表："
          "暫存器逐欄位列出位元與它在 RTL 中接到的訊號，RAM 列出內部配置。由 `tools/gen_blocks.py` 從 RTL 與[暫存器總表](registers.md)產生。", "",
          "- 只要絕對位址與名稱的平面清單，看[暫存器總表](registers.md)。",
          "- 多實例的區塊列實例 0 的位址；「—」表示這個區塊不在總表中，只列區塊內偏移（基底由上層 `apb_switch` 決定）。",
          "- Data Plane 設定 RAM 有 4K / 非 4K 兩種配置，`HOLOLINK_top` 使用 4K 模式。", "",
          "## 總覽", "", "| 基底 | 模組 | 暫存器 / RAM | 區塊 | 頁面 |", "|---|---|---|---|---|"]
    for base, name, path, kinds, bases, _ in entries:
        b = "<br/>".join(f"`0x{x:08X}`" for x, _ in sorted(bases)) or "—"
        blk = "<br/>".join(n for _, n in sorted(bases)) or ""
        md.append(f"| {b} | [`{name}`](#{name.lower()}) | {kinds} | {blk} | [{path.name}](../{path}) |")
    md.append("")
    for base, name, path, kinds, bases, body in entries:
        md += [f"## {name}", "", f"頁面：[`{path}`](../{path})" + (f"，原始碼 [`{rel_src(mods[name])}`]({URL}{rel_src(mods[name])})" if name in mods else "") + "。", ""] + body + [""]
    return "\n".join(md).rstrip() + "\n"


def build(up):
    ip = Path(up) / "fpga" / "nv_hsb_ip"
    files = sorted(f for f in list(ip.rglob("*.sv")) + list(ip.rglob("*.v")) if "simple_tb" not in str(f))
    mods = parse(files)
    find_instances(mods)
    DROPPED.clear()
    drop_unloaded(mods)
    pages = plan_pages(mods)
    crumbs = breadcrumbs(mods, pages)
    REGS.clear()
    REGS.update(register_tables())
    BOARDS.clear()
    BOARDS.update(board_defs(up))
    PKG.clear()
    RAW.clear()
    RAW.update({f: f.read_text(errors="replace") for f in files})
    for f in files:
        t = blank_comments(f.read_text(errors="replace"))
        for pk in re.finditer(r"\bpackage\s+\w+\s*;(.*?)\bendpackage\b", t, re.S):
            local_params(None, pk.group(1), PKG)
    rr, bb = register_rows()
    REG_ROWS.clear(); REG_ROWS.update(rr)
    BLOCK_BASE.clear(); BLOCK_BASE.update(bb)
    PKG_NOTE.clear()
    for f in files:
        for m in re.finditer(r"localparam\s+(\w+)\s*=\s*[^;]+;\s*//\s*(.+)", RAW[f]):
            note = m.group(2).strip()
            if not re.fullmatch(r"0x[0-9A-Fa-f_]+", note):
                PKG_NOTE[m.group(1)] = esc(re.sub(r"^0x[0-9A-Fa-f_]+\s*(//)?\s*", "", note))
    RTL_REGS.clear()
    for name in pages:
        r = rtl_regs(mods[name])
        if r:
            RTL_REGS[name] = r
    out, figs, meta = {}, {}, {}
    for name, page in pages.items():
        text, panel = render(mods[name], mods, pages, crumbs)
        figs[page.with_suffix(".svg")] = panel
        meta[page.with_suffix(".svg")] = (name, None, page)
        out[page] = text.rstrip() + "\n"
        for path, (md, d) in sub_pages(mods[name], mods, pages, crumbs).items():
            out[path] = md
            if isinstance(d, tuple):
                figs[path.with_suffix(".svg")] = d[1]
                meta[path.with_suffix(".svg")] = (name, d[2], path)
            elif d:
                figs[path.with_suffix(".svg")] = link_detail(DETAILS[d["file"]](), mods[name], mods, pages)
                meta[path.with_suffix(".svg")] = (name, d["title"], path)
    # lib index
    lib = [(n, p) for n, p in pages.items() if p.parts[0] == "lib"]
    rows = ["# 共用元件（lib）", "", "[← top view](../README.md)", "",
            "`lib_axis/`、`lib_apb/`、`misc/` 底下的元件，以及被兩個以上頂層模組用到的模組。", "",
            "| Module | 分類 | 原始碼 |", "|---|---|---|"]
    for name, page in lib:
        rows.append(f"| [`{name}`]({page.name}) | {category(name)} | [`{rel_src(mods[name])}`]({URL}{rel_src(mods[name])}) |")
    desc, _ = fragment("_lib")
    if desc:
        rows += ["", "## 說明", "", relink(desc, Path("lib/README.md"))]
    out[Path("lib/README.md")] = "\n".join(rows) + "\n"
    # system pages, timing diagrams, reading rules
    for f in sorted((TEXT / "system").glob("*.md")):
        out[Path("system") / f.name] = relink(f.read_text(), Path("system") / f.name).rstrip() + "\n"
    out[Path("system/reading.md")] = reading_page()
    out[Path("system/regmap.md")] = regmap_page(out, pages, mods)
    for f in sorted((TEXT / "timing").glob("*.svg")):
        out[Path("timing") / f.name] = f.read_text()
    n_inst = sum(len(m.insts) for m in mods.values())
    return out, figs, meta, len(mods), n_inst, len(pages)


def doc_html(md, path):
    """A Markdown page as HTML for the viewer: GitHub-style heading ids, figure links as buttons,
    relative links tagged so the viewer can follow them without leaving the page."""
    import markdown as _md
    text = re.sub(r"\[!\[([^\]]*)\]\(([^)]+\.svg)\)\]\(([^)]+\.svg)\)", r"[▦ 開圖：\1](\2)", md)
    text = text.replace("點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。\n", "")
    html = _md.markdown(text, extensions=["tables", "fenced_code", "md_in_html"])
    seen = {}

    def hid(m):
        plain = re.sub(r"<[^>]+>", "", m.group(2))
        import html as _h
        a = re.sub(r"[^\w\- ]", "", _h.unescape(plain).strip().lower()).replace(" ", "-")
        n = seen.get(a, 0)
        seen[a] = n + 1
        return f'<h{m.group(1)} id="{a if not n else f"{a}-{n}"}">{m.group(2)}</h{m.group(1)}>'
    html = re.sub(r"<h([1-6])>(.*?)</h\1>", hid, html)

    def fold(m):
        n = m.group(0).count("\n")
        return m.group(0) if n <= 12 else f"<details><summary>原始碼（{n} 行，點開）</summary>{m.group(0)}</details>"
    html = re.sub(r"<pre>.*?</pre>", fold, html, flags=re.S)

    def link(m):
        href = m.group(1)
        if re.match(r"https?:", href):
            return f'<a href="{href}" target="_blank" rel="noopener"'
        if href.startswith("#"):
            return f'<a href="{href}" data-anchor="{href[1:]}"'
        tgt, _, frag = href.partition("#")
        p = os.path.normpath(str(path.parent / tgt)).replace(os.sep, "/")
        return f'<a href="#" data-path="{p}" data-anchor="{frag}"'
    return re.sub(r'<a href="([^"]*)"', link, html)


def viewer(svgs, meta, out=None):
    """One self-contained page with every diagram and every page: pick a sheet, drag, pinch or wheel
    to zoom, follow the double-framed boxes into the module below, and read any page's text
    (register tables, explanations) without leaving it (tools/blocks_viewer.html)."""
    figs = []
    for p in sorted(svgs, key=lambda p: (p.parent != Path("."), str(p.parent), meta[p][1] is not None, str(p))):
        name, detail, _page = meta[p]
        top = str(p.parent) if str(p.parent) != "." else ""
        figs.append({
            "key": re.sub(r"[^A-Za-z0-9]+", "-", str(p.with_suffix(""))),
            "page": re.sub(r"[^A-Za-z0-9]+", "-", str(meta[p][2].with_suffix(""))),
            "path": str(p),
            "doc": str(meta[p][2]),
            "group": "總覽" if not top else top,
            "dir": top,
            "label": f"{name}：{detail}" if detail else name,
            "short": detail if detail else name,
            "svg": svgs[p],
        })
    docs = []
    for p in sorted(x for x in (out or {}) if x.suffix == ".md"):
        md = out[p]
        m = re.match(r"#\s+(.+)", md)
        title = re.sub(r"[`*]", "", m.group(1)) if m else str(p)
        top = str(p.parent) if str(p.parent) != "." else ""
        docs.append({"path": str(p), "title": title, "group": "系統文件" if top == "system" else ("總覽" if not top else top),
                     "html": doc_html(md, p)})
    data = json.dumps(figs, ensure_ascii=False).replace("</", "<\\/")
    ddata = json.dumps(docs, ensure_ascii=False).replace("</", "<\\/")
    tpl = (ROOT / "tools" / "blocks_viewer.html").read_text()
    return tpl.replace("/*FIGS*/[]", data).replace("/*DOCS*/[]", ddata).replace('/*REPO*/""', json.dumps(REPO))


LLINK = r"\[(?:原始碼 )?`?(?:[\w./]+\.s?vh?#)?L\d+(?:[–-]L?\d+)?`?\]\([^)]*\)"


def strip_src(md):
    """Pages explain mechanisms; source line references are left out."""
    seq = LLINK + r"(?:\s*[、，,]\s*" + LLINK + r")*"
    md = re.sub(r"（\s*" + seq + r"\s*）", "", md)                       # （[L12–L30](…)）
    md = re.sub(r"\(\s*" + seq + r"\s*\)", "", md)
    md = re.sub(r"(?m)^" + seq + r"\s*[。：:]\s*", "", md)                # [L12–L30](…)。 at the start
    md = re.sub(r"\s*[、，,；]\s*" + seq, "", md)                          # …，[L12](…)
    md = re.sub(seq + r"\s*[、，,；]\s*", "", md)
    md = re.sub(seq, "", md)
    md = re.sub(r"\[((?:[^\[\]]|\[[^\]]*\])+)\]\(" + re.escape(URL) + r"[^)]*\)", r"\1", md)   # other source links: text only
    md = md.replace("（）", "").replace("（，", "（").replace("()", "")
    return md


def _bold(piece):
    piece = piece.strip()
    if not piece or "**" in piece or piece.count("`") % 2 or piece.count("[") != piece.count("]"):
        return None
    return f"**{piece}**"


def highlight(md):
    """Mark the point of each prose paragraph in bold: its first sentence (or, for a long one, the
    clause before the first comma), and the term of a 「term：explanation」 list item or paragraph.
    Tables, code, headings, HTML and paragraphs that already have bold text are left alone."""
    out, fence = [], False
    for block in re.split(r"(\n{2,})", md):
        if block.startswith("\n") or not block.strip():
            out.append(block)
            continue
        if block.count("```") % 2:
            fence = not fence
            out.append(block)
            continue
        first = block.lstrip()[:1]
        if fence or first in "|#<!>" or block.lstrip().startswith(("位置：", "**", "- **", "```")) or "**" in block.split("\n")[0]:
            out.append(block)
            continue
        lines = block.split("\n")
        if all(re.match(r"\s*([-*]|\d+\.)\s", l) for l in lines if l.strip()):   # a list: bold each item's term
            new = []
            for l in lines:
                m = re.match(r"(\s*(?:[-*]|\d+\.)\s+)([^：\n]{2,24}?)(：)(.+)", l)
                b = _bold(m.group(2)) if m and "**" not in l else None
                if b:
                    new.append(m.group(1) + b + m.group(3) + m.group(4))
                    continue
                m = re.match(r"(\s*(?:[-*]|\d+\.)\s+)(.+)", l)       # long item: its leading clause
                c = [i for i, ch in enumerate(m.group(2)) if ch in "，；。"] if m and "**" not in l else []
                b = _bold(m.group(2)[:c[0]]) if c and 6 <= c[0] <= 40 and len(m.group(2)) > 40 else None
                new.append(m.group(1) + b + m.group(2)[c[0]:] if b else l)
            out.append("\n".join(new))
            continue
        if len(lines) > 1:
            out.append(block)
            continue
        text = block
        m = re.match(r"([^：。\n]{2,24}?)(：)(.+)", text)              # 「term：…」
        if m and not re.search(r"[（(`]", m.group(1)[:1]) and _bold(m.group(1)):
            out.append(_bold(m.group(1)) + m.group(2) + m.group(3))
            continue
        parts = re.split(r"(?<=[。！？])", text, maxsplit=1)
        head = parts[0]
        if len(parts) < 2 or not parts[1].strip():
            out.append(block)                                      # one sentence: nothing to pick out
            continue
        plain = re.sub(r"\([^)]*\)", "", head)
        if len(plain) > 90:
            c = [i for i, ch in enumerate(head) if ch in "，；" and i >= 8]
            if not c:
                out.append(block)
                continue
            b = _bold(head[:c[0]])
            out.append(b + head[c[0]:] + parts[1] if b else block)
            continue
        b = _bold(head)
        out.append(b + " " + parts[1].lstrip() if b else block)
    return "".join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args:
        print(__doc__)
        return 2
    out, figs, meta, n_mod, n_inst, n_pages = build(args[0])
    for p in list(out):
        if p.suffix == ".md" and p.parts[0] != "system":
            out[p] = strip_src(out[p])
        if p.suffix == ".md" and p != Path("system/reading.md"):
            out[p] = highlight(out[p])
    write = "--write" in sys.argv
    stale = []
    drawn = available()
    if drawn:
        svgs = render_all(figs)
        out.update(svgs)
        out[Path("viewer.html")] = viewer(svgs, meta, out)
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
