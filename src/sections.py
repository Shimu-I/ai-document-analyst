"""Pick which parts of a converted document to keep.

The Markdown is cut at its headings into sections. Sections such as References are switched off by
default; the person ticks what is needed and saves only that. Nothing here changes the conversion itself.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from src.convert.base import estimate_tokens

_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_OFF_BY_DEFAULT = re.compile(r"^\W*(?:\d+(?:\.\d+)*[.)]?\s*)?(?:references?|bibliography|works\s+cited|literature\s+cited)\b", re.I)
_IMAGE_LINE = re.compile(r"^\s*!\[[^\]]*\]\([^)]*\)\s*$")


@dataclass
class Section:
    index: int
    title: str
    level: int
    text: str
    tokens: int
    default_on: bool


def _headings(lines: list[str]) -> list[tuple[int, int, str]]:
    """(line number, level, title) of each heading, ignoring lines inside code fences."""
    out, fence = [], False
    for i, ln in enumerate(lines):
        if ln.lstrip().startswith("```"):
            fence = not fence
            continue
        m = None if fence else _HEADING.match(ln)
        if m:
            out.append((i, len(m.group(1)), m.group(2).strip()))
    return out


def split_sections(md: str) -> list[Section]:
    """Sections at the shallowest heading level that occurs at least twice. One section when there are none."""
    lines = md.split("\n")
    heads = _headings(lines)
    counts: dict[int, int] = {}
    for _, lv, _ in heads:
        counts[lv] = counts.get(lv, 0) + 1
    level = min((lv for lv, n in counts.items() if n >= 2), default=0)
    if not level:
        return [Section(0, "Whole document", 0, md, estimate_tokens(md), True)]
    starts = [(i, lv, t) for i, lv, t in heads if lv <= level]
    out: list[Section] = []
    if starts[0][0] > 0 and "\n".join(lines[:starts[0][0]]).strip():
        pre = "\n".join(lines[:starts[0][0]]).rstrip() + "\n"
        out.append(Section(0, "Start of the document", 0, pre, estimate_tokens(pre), True))
    for n, (i, lv, title) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        text = "\n".join(lines[i:end]).rstrip() + "\n"
        out.append(Section(len(out), title, lv, text, estimate_tokens(text), not _OFF_BY_DEFAULT.match(title)))
    return out


def join(sections: list[Section], chosen: set[int] | list[int]) -> str:
    keep = set(chosen)
    return "\n".join(s.text.rstrip("\n") + "\n" for s in sections if s.index in keep).strip("\n") + "\n"


def strip_pictures(md: str) -> str:
    """The same Markdown without the picture links. Description lines and quoted picture text stay."""
    kept = [ln for ln in md.split("\n") if not _IMAGE_LINE.match(ln)]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept))


def assets_used(md: str, assets: dict[str, bytes]) -> dict[str, bytes]:
    """The image files that the given Markdown links to (keys look like 'assets/name.png')."""
    return {k: v for k, v in assets.items() if k in md or f"assets/{k}" in md}


def parse_page_list(text: str, available: list[int]) -> list[int]:
    """'1-3, 5, 8-10' -> [1, 2, 3, 5, 8, 9, 10], keeping only numbers in ``available``.

    Raises ValueError with a plain message for anything that is not a list of numbers and ranges, or when
    nothing is left."""
    t = (text or "").replace("\u2013", "-").replace(";", ",")
    out: set[int] = set()
    for part in (p.strip() for p in t.split(",")):
        if not part:
            continue
        bits = [b.strip() for b in part.split("-")]
        try:
            if len(bits) == 1:
                lo = hi = int(bits[0])
            elif len(bits) == 2 and bits[0] and bits[1]:
                lo, hi = int(bits[0]), int(bits[1])
            else:
                raise ValueError
        except ValueError:
            raise ValueError("write pages like 1-5, 8, 10-12") from None
        if hi < lo:
            raise ValueError(f"{part}: the first number is larger than the last")
        out.update(n for n in range(lo, hi + 1) if n in set(available))
    if not out:
        raise ValueError("none of these pages exist in this file")
    return sorted(out)


def compress(numbers: list[int]) -> str:
    """[1, 2, 3, 5, 8, 9] -> '1-3, 5, 8-9'."""
    runs: list[list[int]] = []
    for n in sorted(set(numbers)):
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in runs)


_REF_HEADING = re.compile(r"^#{1,6}\s+(?:\d+(?:\.\d+)*[.)]?\s*)?(?:references?|bibliography|works\s+cited|literature\s+cited)\b",
                          re.I | re.M)


def first_reference_part(parts: list[str]) -> int | None:
    """Index of the first part (page or slide text) that holds a References heading, or None."""
    for i, t in enumerate(parts):
        if _REF_HEADING.search(t or ""):
            return i
    return None


def references_start_page(parts: list[str]) -> bool:
    """True when the first References heading is the first thing on its page (so the whole page can be dropped)."""
    i = first_reference_part(parts)
    if i is None:
        return False
    m = _REF_HEADING.search(parts[i])
    return bool(m) and not parts[i][:m.start()].strip()
