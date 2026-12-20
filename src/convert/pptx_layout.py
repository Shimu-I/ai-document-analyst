"""Slide layout reading for PPTX: turns the loose shapes of one slide into ordered, structured Markdown blocks.

Many decks (Google Slides, Canva, PowerPoint diagrams) are made of dozens of separate text boxes, rounded
boxes and connector lines. Listed in shape order they read as a pile of one-word paragraphs. Here the
geometry of the shapes is used instead:

* shapes that sit side by side (left column / right column) become separate zones, read left to right;
* a drawn box (a shape with a solid fill and text) is a diagram node; nodes on one horizontal line form a row,
  written as a flow ``A -> B -> C`` with the connector direction taken from the arrowheads of the lines
  between them, and text sitting on a connector (a label such as ``getTotal(42)``) kept with that arrow;
* text above or below the nodes is a bold label or an italic caption;
* a text box keeps its own structure: blank paragraphs separate groups, a bold first line is a heading,
  bullets stay bullets, a pasted ``•`` becomes a Markdown bullet.

Nothing is dropped except the slide-number placeholder (the slide number is already in the slide heading).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

EMU = 914400
_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
ARROWS = {"→": "R", "➜": "R", "➔": "R", "➡": "R", "⇒": "R", "⇢": "R", "⟶": "R",
          "←": "L", "⇐": "L", "⇠": "L", "⟵": "L", "↔": "B", "⇔": "B", "⟷": "B"}
_CODE = re.compile(r"[{}]|=>|\(\s*\)|;\s*$")


def _inches(v) -> float:
    return (v or 0) / EMU


@dataclass
class Item:
    kind: str                      # text | node | pic | line | arrow
    left: float
    top: float
    right: float
    bottom: float
    blocks: list[str] = field(default_factory=list)   # text: finished Markdown blocks; pic: blocks
    paras: list[str] = field(default_factory=list)    # node: its paragraphs (plain text)
    label: str = ""                # text: the single short paragraph, when it can be a label
    direction: str = ""            # line / arrow: R, L, B or "" (no arrowhead)

    @property
    def cx(self): return (self.left + self.right) / 2

    @property
    def cy(self): return (self.top + self.bottom) / 2


# ---------------------------------------------------------------- paragraphs

def _runs(p):
    """(text, bold) pieces of a paragraph; a soft line break is a space."""
    out = []
    for child in p._p:
        tag = child.tag.rsplit("}", 1)[-1]
        if tag in ("r", "fld"):
            t = child.find(_A + "t")
            text = (t.text or "") if t is not None else ""
            rpr = child.find(_A + "rPr")
            bold = rpr is not None and rpr.get("b") in ("1", "true")
            out.append((text, bold))
        elif tag == "br":
            out.append((" ", False))
    if not out and p.text:
        out.append((p.text, False))
    return out


def _clean(s: str, clean_chars) -> str:
    return clean_chars(s).replace("\x0b", " ").replace("\n", " ")


_GLYPH = re.compile(r"^\s*[•▪●◦·‣]\s*")


def _drop_glyph(runs):
    """Remove a leading typed bullet glyph (and the space after it) from the runs of a paragraph."""
    full = "".join(t for t, _ in runs)
    if not _GLYPH.match(full):
        return runs
    cut = _GLYPH.match(full).end()
    out = []
    for t, b in runs:
        if cut >= len(t):
            cut -= len(t)
            continue
        out.append((t[cut:], b))
        cut = 0
    return out


def _para_info(p, clean_chars, strip_bullet: bool = False):
    """(plain text, markdown text, all-bold) of one paragraph."""
    runs = [(_clean(t, clean_chars), b) for t, b in _runs(p)]
    if strip_bullet:
        runs = _drop_glyph(runs)
    plain = "".join(t for t, _ in runs).strip()
    if not plain:
        return "", "", False
    withtext = [(t, b) for t, b in runs if t.strip()]
    all_bold = bool(withtext) and all(b for _, b in withtext)
    if all_bold:
        return plain, f"**{plain}**", True
    parts, cur, cur_b = [], "", None
    for t, b in runs:
        if cur_b is None or b == cur_b or not t.strip():
            cur += t
            cur_b = b if cur_b is None else cur_b
        else:
            parts.append((cur, cur_b))
            cur, cur_b = t, b
    parts.append((cur, cur_b))
    md = ""
    for t, b in parts:
        if b and t.strip():
            core = t.strip()
            lead = t[:len(t) - len(t.lstrip())]
            trail = t[len(t.rstrip()):]
            md += f"{lead}**{core}**{trail}"
        else:
            md += t
    return plain, re.sub(r"\s+", " ", md).strip(), False


def _bullet_kind(p) -> tuple[bool, bool]:
    pPr = p._p.pPr
    tags = [ch.tag.rsplit("}", 1)[-1] for ch in pPr] if pPr is not None else []
    return ("buChar" in tags or "buAutoNum" in tags), ("buNone" in tags)


def text_blocks(sh, is_body: bool, clean_chars) -> tuple[list[str], str]:
    """Markdown blocks for a text shape plus its label text (set when it is one short plain paragraph)."""
    groups: list[list[tuple[str, str, bool, bool, int]]] = [[]]
    for p in sh.text_frame.paragraphs:
        plain, md, bold = _para_info(p, clean_chars)
        if not plain:
            if groups[-1]:
                groups.append([])
            continue
        has_bu, no_bu = _bullet_kind(p)
        bullet = (is_body and not no_bu) or has_bu
        if _GLYPH.match(plain):
            bullet = True
            plain, md, bold = _para_info(p, clean_chars, strip_bullet=True)
        groups[-1].append((plain, md, bold, bullet, p.level))
    blocks: list[str] = []
    label = ""
    flat = [g for g in groups if g]
    if len(flat) == 1 and len(flat[0]) == 1 and not flat[0][0][3] and len(flat[0][0][0]) <= 80:
        label = flat[0][0][0]
    for g in flat:
        head = g[0]
        if len(g) > 1 and head[2] and not head[3]:
            rest = g[1:]
            if len(rest) == 1 and not rest[0][3]:
                blocks.append(f"{head[1]}  \n{rest[0][1]}")
            else:
                blocks.append(head[1] + "\n\n" + "\n".join(
                    "  " * r[4] + "- " + r[1] for r in rest))
        elif any(x[3] for x in g):
            blocks.append("\n".join(("  " * x[4] + "- " + x[1]) if x[3] else x[1] for x in g))
        else:
            blocks.append("\n\n".join(x[1] for x in g))
    return blocks, label


# ---------------------------------------------------------------- shape classification

def _solid(sh, MSO_FILL) -> bool:
    try:
        return sh.fill.type == MSO_FILL.SOLID
    except Exception:
        return False


def line_direction(sh) -> str:
    """Arrowhead of a connector: R (points right), L, B (both) or '' (plain line)."""
    try:
        lns = sh._element.xpath(".//a:ln")
        xf = sh._element.xpath(".//a:xfrm")
        flip = bool(xf) and xf[0].get("flipH") in ("1", "true")
        ln = lns[0] if lns else None
        if ln is None:
            return ""
        has = lambda tag: (ln.find(_A + tag) is not None
                           and ln.find(_A + tag).get("type", "none") != "none")
        head, tail = has("headEnd"), has("tailEnd")      # head = at the start point, tail = at the end
        right = (tail and not flip) or (head and flip)
        left = (tail and flip) or (head and not flip)
        return "B" if right and left else "R" if right else "L" if left else ""
    except Exception:
        return ""


def _short_label(it: Item) -> bool:
    return it.kind == "text" and bool(it.label)


# ---------------------------------------------------------------- layout

def _zones(items: list[Item], slide_w: float) -> tuple[list[Item], list[list[Item]]]:
    """Split items into full-width ones and side-by-side zones (x intervals that do not overlap)."""
    wide = [i for i in items if i.right - i.left > 0.8 * slide_w]
    rest = sorted((i for i in items if i not in wide), key=lambda i: i.left)
    zones: list[list[Item]] = []
    edge = -1e9
    for it in rest:
        if zones and it.left < edge + 0.1:
            zones[-1].append(it)
            edge = max(edge, it.right)
        else:
            zones.append([it])
            edge = it.right
    return wide, zones


def _rows(nodes: list[Item]) -> list[list[Item]]:
    rows: list[list[Item]] = []
    for n in sorted(nodes, key=lambda n: (n.top, n.left)):
        for r in rows:
            y0, y1 = min(x.top for x in r), max(x.bottom for x in r)
            ov = min(y1, n.bottom) - max(y0, n.top)
            if ov > 0.4 * min(n.bottom - n.top, y1 - y0):
                r.append(n)
                break
        else:
            rows.append([n])
    for r in rows:
        r.sort(key=lambda n: n.left)
    return rows


def _node_md(n: Item) -> tuple[str, str, bool]:
    """(title, detail, detail-is-code) of a node."""
    title = n.paras[0]
    rest = n.paras[1:]
    code = bool(rest) and any(_CODE.search(x) for x in rest)
    if code:
        return title, re.sub(r"\s+", " ", " ".join(rest)), True
    detail = ""
    for x in rest:                      # a line ending in a comma continues on the next paragraph
        detail += (" " if detail.endswith(",") else "; " if detail else "") + x
    return title, detail, False


def _arrow(d: str) -> str:
    return {"R": "→", "L": "←", "B": "↔"}.get(d, "—")


def _row_md(row: list[Item], connectors: list[Item], labels: list[Item], used: set[int]) -> tuple[str, list[str]]:
    """One row of nodes as a Markdown list item; code samples go to extra fenced blocks."""
    y0, y1 = min(n.top for n in row), max(n.bottom for n in row)
    extra: list[str] = []
    parts: list[str] = []
    for i, n in enumerate(row):
        title, detail, code = _node_md(n)
        if len(row) == 1:
            if code:
                parts.append(f"**{title}**")
                extra.append("```\n" + "\n".join(n.paras[1:]) + "\n```")
            else:
                parts.append(f"**{title}**" + (f" — {detail}" if detail else ""))
        else:
            piece = f"**{title}**"
            if detail:
                piece += f" (`{detail}`)" if code else f" ({detail})"
            parts.append(piece)
        if i + 1 < len(row):
            nxt = row[i + 1]
            lo, hi = n.right - 0.1, nxt.left + 0.1
            dirs = [c for c in connectors if lo <= c.cx <= hi and y0 - 0.1 <= c.cy <= y1 + 0.1]
            for c in dirs:
                used.add(id(c))
            labs = [lb for lb in labels if lo <= lb.cx <= hi and id(lb) not in used
                    and any(abs(lb.cy - c.cy) <= 0.3 for c in dirs)]
            for lb in labs:
                used.add(id(lb))
            ds = {c.direction for c in dirs}
            if "B" in ds or ("R" in ds and "L" in ds):
                d = "B"
            elif "R" in ds:
                d = "R"
            elif "L" in ds:
                d = "L"
            else:
                d = "" if dirs else "-"
            sym = " | " if d == "-" else f" {_arrow(d)} "
            if labs:
                sym = sym.rstrip() + " [" + "; ".join(lb.label for lb in sorted(labs, key=lambda x: x.cy)) + "] "
            parts.append(sym)
    return "- " + "".join(parts), extra


def layout(items: list[Item], slide_w: float) -> list[str]:
    """Ordered Markdown blocks for the items of one slide."""
    connectors = [i for i in items if i.kind in ("line", "arrow")]
    bridges = [c for c in connectors if c.right - c.left < 0.6 * slide_w]
    content = [i for i in items if i.kind in ("text", "node", "pic")] + bridges
    wide, zones = _zones(content, slide_w)
    used: set[int] = set()
    zone_blocks: list[tuple[float, list[str]]] = []
    for z in zones:
        zone_blocks.append((min(i.top for i in z), _zone(z, connectors, used)))
    out: list[str] = []
    first = min((t for t, _ in zone_blocks), default=1e9)
    above = [w for w in wide if w.top < first]
    below = [w for w in wide if w.top >= first]
    for w in sorted(above, key=lambda i: i.top):
        out.extend(_wide_blocks(w))
    for _, b in sorted(zone_blocks, key=lambda x: 0):   # zones already left to right
        out.extend(b)
    for w in sorted(below, key=lambda i: i.top):
        out.extend(_wide_blocks(w))
    # a connector made of text (an arrow character) that touched no node row is kept as text
    for c in connectors:
        if c.kind == "arrow" and id(c) not in used and c.blocks:
            out.extend(c.blocks)
    return out


def _wide_blocks(it: Item) -> list[str]:
    return list(it.blocks)


def _zone(z: list[Item], connectors: list[Item], used: set[int]) -> list[str]:
    nodes = [i for i in z if i.kind == "node"]
    rows = _rows(nodes)
    labels = [i for i in z if _short_label(i)]
    entries: list[tuple[float, str, object]] = []
    for r in rows:
        entries.append((min(n.top for n in r), "row", r))
    row_labels_used = used
    # text sitting on a connector between two nodes of a row is claimed while the rows are written
    row_md: dict[int, tuple[str, list[str]]] = {}
    for r in rows:
        row_md[id(r)] = _row_md(r, connectors, labels, row_labels_used)
    for it in z:
        if it.kind in ("text", "pic") and id(it) not in row_labels_used:
            entries.append((it.top, it.kind, it))
    entries.sort(key=lambda e: (round(e[0] * 4), 0 if e[1] == "row" else 1))
    has_rows = bool(rows)
    last_row = max((i for i, e in enumerate(entries) if e[1] == "row"), default=-1)
    blocks: list[str] = []
    bullets: list[str] = []

    def flush():
        if bullets:
            blocks.append("\n".join(bullets))
            bullets.clear()

    for idx, (_, kind, obj) in enumerate(entries):
        if kind == "row":
            line, extra = row_md[id(obj)]
            bullets.append(line)
            if extra:
                flush()
                blocks.extend(extra)
            continue
        flush()
        if kind == "pic":
            blocks.extend(obj.blocks)
            continue
        if has_rows and obj.label:
            text = obj.label
            if idx < last_row:
                blocks.append(f"**{text}**" if not text.startswith("**") else text)
            else:
                blocks.append(f"*{text}*")
        else:
            blocks.extend(obj.blocks)
    flush()
    return blocks
