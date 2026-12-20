"""Check a conversion against the original file.

The original is read again by a separate, plain extractor (no layout rules, no OCR). Both texts are cut into
words and compared as counts: a word that the original has more often than the Markdown is "missing", a word
that the Markdown has more often is "added". Pages or slides are matched with their part of the Markdown so
that the two can be shown side by side, with the differences marked.

This finds lost or changed text. It does not judge layout, and it cannot tell a wrong reading order from a
right one. Headings, picture descriptions and OCR text that the converter adds are expected differences.
"""
from __future__ import annotations

import html
import io
import re
from collections import Counter
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path

from src.convert.base import clean_chars

WORD = re.compile(r"[\wঀ-৿]+", re.U)
CHECKED = (".pdf", ".docx", ".pptx", ".xlsx", ".xlsm", ".csv", ".tsv", ".txt", ".md")
_EXPECTED_ADDED = re.compile(r"^\s*(\*Picture|!\[|> |<!--|\|?\s*:?-{3,})")     # lines the converter writes itself


@dataclass
class Unit:
    label: str
    text: str
    number: int = 0          # page or slide number, 0 when the file has none


@dataclass
class UnitReport:
    label: str
    number: int
    words: int
    coverage: float
    missing: list[str]
    original_html: str = ""
    markdown_html: str = ""
    markdown: str = ""          # the raw Markdown of this page, for the rendered preview


@dataclass
class Report:
    total: int
    found: int
    coverage: float
    missing: list[tuple[str, int]]
    added: list[tuple[str, int]]
    units: list[UnitReport] = field(default_factory=list)


def words(text: str) -> list[str]:
    return [w.lower() for w in WORD.findall(text or "")]


def md_plain(md: str, keep_expected: bool = False) -> str:
    """Markdown with its syntax and the converter's own lines removed, leaving the document's words."""
    out = []
    for ln in (md or "").split("\n"):
        if not keep_expected and _EXPECTED_ADDED.match(ln):
            continue
        ln = ln.replace("<br>", " ")
        ln = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", ln)
        ln = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", ln)
        ln = re.sub(r"^#{1,6}\s+Slide\s+\d+:?\s*", "", ln)          # the converter's own slide headings
        out.append(ln)
    return "\n".join(out)


# --------------------------------------------------------------------------- the original file
def supported(filename: str) -> bool:
    return Path(filename or "").suffix.lower() in CHECKED


def original_units(data: bytes, filename: str, pages: tuple[int, int] | None = None) -> list[Unit]:
    """The original's text, cut into pages, slides or sheets (one unit for other files)."""
    units = _original_units(data, filename, pages)
    for u in units:
        u.text = clean_chars(u.text)            # same ligature and soft-break clean-up the converter applies
    return units


def _original_units(data: bytes, filename: str, pages: tuple[int, int] | None = None) -> list[Unit]:
    ext = Path(filename or "").suffix.lower()

    def in_range(n: int) -> bool:
        return not pages or pages[0] <= n <= pages[1]

    if ext == ".pdf":
        import pdfplumber

        from src.convert.pdf import WORD_GAP        # same word spacing as the converter, so spaces are not a difference
        units = []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for n, page in enumerate(pdf.pages, 1):
                if in_range(n):
                    try:
                        units.append(Unit(f"Page {n}", page.extract_text(x_tolerance=3, x_tolerance_ratio=WORD_GAP) or "", n))
                    except Exception:
                        units.append(Unit(f"Page {n}", "", n))
        return units
    if ext == ".pptx":
        from pptx import Presentation
        from pptx.enum.shapes import MSO_SHAPE_TYPE

        def texts(shapes):
            for sh in shapes:
                if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
                    yield from texts(sh.shapes)
                elif getattr(sh, "has_text_frame", False) and sh.has_text_frame:
                    yield sh.text_frame.text
                elif getattr(sh, "has_table", False) and sh.has_table:
                    for row in sh.table.rows:
                        for c in row.cells:
                            yield c.text

        units = []
        for n, sl in enumerate(Presentation(io.BytesIO(data)).slides, 1):
            if not in_range(n):
                continue
            parts = list(texts(sl.shapes))
            if sl.has_notes_slide:
                parts.append(sl.notes_slide.notes_text_frame.text or "")
            units.append(Unit(f"Slide {n}", "\n".join(p for p in parts if p), n))
        return units
    if ext == ".docx":
        from docx import Document
        d = Document(io.BytesIO(data))
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.extend(c.text for c in row.cells)
        return [Unit("Whole document", "\n".join(parts))]
    if ext in (".xlsx", ".xlsm"):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        units = []
        for ws in wb.worksheets:
            rows = (" ".join("" if v is None else str(v) for v in r) for r in ws.iter_rows(values_only=True))
            units.append(Unit(f"Sheet {ws.title}", "\n".join(rows)))
        return units
    return [Unit("Whole file", data.decode("utf-8", errors="replace"))]


# --------------------------------------------------------------------------- matching Markdown to units
def _blocks(md: str) -> list[str]:
    return [b for b in re.split(r"\n\s*\n", md or "") if b.strip()]


def align(md: str, units: list[Unit]) -> list[str]:
    """The part of the Markdown that belongs to each unit, in the same order as the units."""
    if len(units) <= 1:
        return [md]
    blocks = _blocks(md)
    regions: list[list[str]] = [[] for _ in units]
    if all(u.label.startswith("Slide ") for u in units):          # slides carry their number in the heading
        by_no = {u.number: i for i, u in enumerate(units)}
        cur = 0
        for b in blocks:
            m = re.match(r"##\s+Slide\s+(\d+)", b)
            if m and int(m.group(1)) in by_no:
                cur = by_no[int(m.group(1))]
            regions[cur].append(b)
        return ["\n\n".join(r) for r in regions]
    # pages: line the two word streams up (difflib) and give each block the page that most of its words sit on
    o_ids, o_page = [], []
    for i, u in enumerate(units):
        for w in words(u.text):
            o_ids.append(w)
            o_page.append(i)
    m_ids, m_block = [], []
    for bi, b in enumerate(blocks):
        for w in words(md_plain(b, keep_expected=True)):
            m_ids.append(w)
            m_block.append(bi)
    votes: list[Counter] = [Counter() for _ in blocks]
    for i, j, n in SequenceMatcher(None, o_ids, m_ids).get_matching_blocks():
        for k in range(n):
            votes[m_block[j + k]][o_page[i + k]] += 1
    cur = 0
    for bi, b in enumerate(blocks):
        if votes[bi]:
            cur = votes[bi].most_common(1)[0][0]
        regions[cur].append(b)
    return ["\n\n".join(r) for r in regions]


# --------------------------------------------------------------------------- comparison
def _diff(orig: Counter, other: Counter) -> Counter:
    return Counter({w: n - other.get(w, 0) for w, n in orig.items() if n > other.get(w, 0)})


def _reconcile(o: Counter, m: Counter) -> tuple[Counter, Counter]:
    """Treat 'remain' + 'ing' in one text as the same as 'remaining' in the other. Plain extractors split words at
    kerning gaps; that is not a lost word. Returns the two counts with such pairs made equal."""
    o2, m2 = Counter(o), Counter(m)
    for a, n in list(_diff(m, o).items()):                  # glued in the Markdown, split in the original
        if len(a) < 4:
            continue
        for i in range(2, len(a) - 1):
            p, q = a[:i], a[i:]
            k = min(n, o2[p] - m2[p], o2[q] - m2[q])
            if k > 0:
                o2[a] += k
                m2[p] += k
                m2[q] += k
                n -= k
            if n <= 0:
                break
    for a, n in list(_diff(o, m).items()):                  # glued in the original, split in the Markdown
        if len(a) < 4:
            continue
        for i in range(2, len(a) - 1):
            p, q = a[:i], a[i:]
            k = min(n, m2[p] - o2[p], m2[q] - o2[q])
            if k > 0:
                m2[a] += k
                o2[p] += k
                o2[q] += k
                n -= k
            if n <= 0:
                break
    return o2, m2


def _mark_original(text: str, md_counts: Counter) -> str:
    budget = Counter(md_counts)
    out, pos = [], 0
    for m in WORD.finditer(text):
        out.append(html.escape(text[pos:m.start()]))
        w = m.group(0).lower()
        if budget[w] > 0:
            budget[w] -= 1
            out.append(html.escape(m.group(0)))
        else:
            out.append(f'<mark class="miss">{html.escape(m.group(0))}</mark>')
        pos = m.end()
    out.append(html.escape(text[pos:]))
    return "".join(out).replace("\n", "<br>")


def _mark_markdown(md: str, orig_counts: Counter) -> str:
    budget = Counter(orig_counts)
    lines = []
    for ln in md.split("\n"):
        if _EXPECTED_ADDED.match(ln) or not ln.strip():
            lines.append(html.escape(ln))
            continue
        plain = md_plain(ln)
        keep = {m.group(0) for m in WORD.finditer(plain)}
        out, pos = [], 0
        for m in WORD.finditer(ln):
            out.append(html.escape(ln[pos:m.start()]))
            w = m.group(0).lower()
            if m.group(0) not in keep:                          # inside a link target or similar
                out.append(html.escape(m.group(0)))
            elif budget[w] > 0:
                budget[w] -= 1
                out.append(html.escape(m.group(0)))
            else:
                out.append(f'<mark class="add">{html.escape(m.group(0))}</mark>')
            pos = m.end()
        out.append(html.escape(ln[pos:]))
        lines.append("".join(out))
    return "<br>".join(lines)


def compare(data: bytes, filename: str, markdown: str, pages: tuple[int, int] | None = None) -> Report:
    units = original_units(data, filename, pages)
    regions = align(markdown, units)
    o_all = Counter(w for u in units for w in words(u.text))
    m_all = Counter(words(md_plain(markdown)))                    # without the converter's own lines
    m_found = Counter(words(md_plain(markdown, keep_expected=True)))   # quoted notes and picture text do count as found
    total = sum(o_all.values())
    o_all, m_found = _reconcile(o_all, m_found)
    _, m_all = _reconcile(Counter(o_all), m_all)
    miss, add = _diff(o_all, m_found), _diff(m_all, o_all)
    found = total - sum(miss.values())
    reports = []
    for u, region in zip(units, regions):
        uo, um = Counter(words(u.text)), Counter(words(md_plain(region, keep_expected=True)))
        n = sum(uo.values())
        uo, um = _reconcile(uo, um)
        um_missing = _diff(uo, um)
        cov = 1.0 if n == 0 else 1 - sum(um_missing.values()) / n
        reports.append(UnitReport(u.label, u.number, n, cov, [w for w, _ in um_missing.most_common(40)],
                                  _mark_original(u.text, um), _mark_markdown(region, uo), region))
    return Report(total, found, 1.0 if total == 0 else found / total,
                  miss.most_common(60), add.most_common(60), reports)


def pdf_page_png(data: bytes, number: int, scale: float = 1.4) -> bytes | None:
    """One page of the original PDF as a picture, or None when it cannot be drawn."""
    try:
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(data)
        img = pdf[number - 1].render(scale=scale).to_pil().convert("RGB")
        buf = io.BytesIO()
        img.save(buf, "PNG")
        return buf.getvalue()
    except Exception:
        return None


def pdf_pages_jpeg(pdf: bytes, numbers, scale: float = 1.3, quality: int = 80, on_page=None) -> dict[int, bytes]:
    """Several pages of a PDF as small JPEG pictures, opening the file once. ``on_page(done, total)`` reports progress.
    A page that cannot be drawn is left out."""
    out: dict[int, bytes] = {}
    numbers = list(numbers)
    try:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(pdf)
    except Exception:
        return out
    for i, n in enumerate(numbers, 1):
        try:
            img = doc[n - 1].render(scale=scale).to_pil().convert("RGB")
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=quality, optimize=True)
            out[n] = buf.getvalue()
        except Exception:
            pass
        if on_page:
            on_page(i, len(numbers))
    return out


def as_pdf(data: bytes, filename: str) -> bytes | None:
    """The original as PDF bytes so that its pages can be drawn: the file itself for a PDF, a LibreOffice
    export for PowerPoint and Word, None when that is not possible (no LibreOffice, or another format)."""
    ext = Path(filename or "").suffix.lower()
    if ext == ".pdf":
        return data
    if ext in (".pptx", ".docx"):
        try:
            from src.slides import _to_pdf
            return _to_pdf(data, filename)
        except Exception:
            return None
    return None


def pdf_page_count(pdf: bytes) -> int:
    try:
        import pypdfium2 as pdfium
        return len(pdfium.PdfDocument(pdf))
    except Exception:
        return 0
