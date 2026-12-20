"""Splits Markdown into blocks for the preview page, so a picture and the text read from it stay together.

Each block is ``("md", text)`` or ``("img", alt, name, text)``. ``text`` is the quoted text that follows the
picture (without the ``> `` marks), or ``""`` when the picture has no text of its own.
"""
from __future__ import annotations

import re

IMG_LINE = re.compile(r"^!\[(.*?)\]\(assets/([^)\s]+)\)\s*$")


def _unquote(lines: list[str]) -> str:
    return "\n".join(l[2:] if l.startswith("> ") else l.lstrip(">") for l in lines)


def split_blocks(md: str, assets: set[str] | dict) -> list[tuple]:
    lines = md.split("\n")
    out: list[tuple] = []
    chunk: list[str] = []

    def flush():
        if "".join(chunk).strip():
            out.append(("md", "\n".join(chunk)))
        chunk.clear()

    i = 0
    while i < len(lines):
        m = IMG_LINE.match(lines[i].strip())
        if m and m.group(2) in assets:
            flush()
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            q: list[str] = []
            while j < len(lines) and lines[j].startswith(">"):
                q.append(lines[j])
                j += 1
            if q:
                out.append(("img", m.group(1), m.group(2), _unquote(q)))
                i = j
            else:
                out.append(("img", m.group(1), m.group(2), ""))
                i += 1
            continue
        chunk.append(lines[i])
        i += 1
    flush()
    return out


_SLIDE = re.compile(r"^## Slide (\d+)(?::\s*(.*))?$", re.M)


def split_slides(md: str) -> tuple[str, list[tuple[int, str, str]]]:
    """(text before the first slide, [(number, title, body)]) for a converted PowerPoint file."""
    ms = list(_SLIDE.finditer(md))
    if not ms:
        return md, []
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(md)
        out.append((int(m.group(1)), (m.group(2) or "").strip(), md[m.end():end].strip()))
    return md[:ms[0].start()], out
