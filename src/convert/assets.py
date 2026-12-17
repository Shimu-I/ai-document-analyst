"""Pictures, diagrams and equations kept as image files next to the Markdown.

A converter that is given an ``AssetStore`` saves each picture, diagram or equation it finds as a PNG
(or the original JPEG/GIF) and puts a Markdown image link in the text: ``![alt](assets/name.png)``.
The alt text carries the words that were inside the picture, so a text-only AI chat still gets them.
"""
from __future__ import annotations

import io
import re

MAX_ASSETS = 80          # per document; more are counted and reported, not saved
MAX_WIDTH = 1600         # pixels; wider crops are scaled down to keep files small


def safe_stem(filename: str) -> str:
    stem = re.sub(r"\.[^.]*$", "", filename or "document")
    return re.sub(r"[^\w\-]+", "_", stem).strip("_")[:40] or "document"


def alt_text(text: str, limit: int = 160) -> str:
    """Single-line text that is safe inside ![...]."""
    t = re.sub(r"\(cid:\d+\)", "", text or "")
    t = re.sub(r"\s+", " ", t).strip().replace("[", "(").replace("]", ")")
    return t if len(t) <= limit else t[: limit - 1].rstrip() + "…"


ICON_SIDE = 300          # pictures no larger than this on both sides are icons, bullets or logos


def is_icon(data: bytes) -> bool:
    """True for a small decorative picture. Icons are neither saved nor read with OCR: a 256 px icon
    produces no useful text, only invented characters."""
    try:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as im:
            return max(im.size) <= ICON_SIDE
    except Exception:
        return False


_COLOURS = {"white": (255, 255, 255), "black": (20, 20, 20), "grey": (128, 128, 128), "red": (200, 40, 40),
            "orange": (240, 140, 30), "yellow": (240, 210, 50), "green": (60, 160, 70), "teal": (30, 150, 150),
            "blue": (50, 100, 200), "purple": (130, 70, 170), "pink": (230, 130, 170), "brown": (130, 85, 50)}


def _colour_name(rgb) -> str:
    return min(_COLOURS, key=lambda n: sum((a - b) ** 2 for a, b in zip(_COLOURS[n], rgb)))


def describe_picture(data: bytes, where: str = "", author_alt: str = "", has_text: bool = False) -> str:
    """One plain sentence about a picture, worked out from the pixels (no AI model).

    It names the kind (flat-colour diagram or chart, screenshot, photo), size, main colours and
    where it sits. It cannot say what the picture means; the author's own alt text is added when present.
    """
    try:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as im:
            w, h = im.size
            small = im.convert("RGB").resize((96, max(1, round(96 * h / w))) if w >= h else (max(1, round(96 * w / h)), 96))
        px = list(getattr(small, "get_flattened_data", small.getdata)())
    except Exception:
        return ""
    quant = {}
    for r, g, b in px:
        k = (r >> 4, g >> 4, b >> 4)
        quant[k] = quant.get(k, 0) + 1
    rich = len(quant) / len(px)
    if rich > 0.08:
        kind = "photo or detailed picture"
    elif has_text and rich > 0.055:
        kind = "screenshot or slide image with text"
    else:
        kind = "diagram, chart or illustration with flat colours"
    names: dict[str, int] = {}
    for k, n in quant.items():
        nm = _colour_name(tuple(v * 16 + 8 for v in k))
        names[nm] = names.get(nm, 0) + n
    names.pop("white", None)
    main = [n for n, _ in sorted(names.items(), key=lambda t: -t[1])[:2]]
    shape = "wide banner" if w / h > 3 else "tall picture" if h / w > 1.6 else ""
    bits = [f"{kind}{' (' + shape + ')' if shape else ''}, {w}×{h} px"]
    if main:
        bits.append("mainly " + " and ".join(main))
    if where:
        bits.append(where)
    out = "; ".join(bits)
    if author_alt:
        out += f". Author's description: {alt_text(author_alt, 200)}"
    if has_text:
        out += ". The text read from it is quoted below"
    return out + "."


def png_bytes(img) -> bytes:
    """PIL image -> PNG bytes, scaled down when very wide."""
    if img.width > MAX_WIDTH:
        img = img.resize((MAX_WIDTH, max(1, round(img.height * MAX_WIDTH / img.width))))
    if img.mode not in ("RGB", "L", "RGBA"):
        img = img.convert("RGB")
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


class AssetStore:
    """Collects the image files of one document. Names are prefixed with the document name, so the
    files of several documents can share one ``assets/`` folder."""

    def __init__(self, filename: str, limit: int = MAX_ASSETS):
        self.stem = safe_stem(filename)
        self.files: dict[str, bytes] = {}
        self.counts: dict[str, int] = {}
        self.limit = limit
        self.skipped = 0

    def add(self, kind: str, data: bytes, ext: str = "png", tag: str = "") -> str | None:
        """Save one file; returns the Markdown path (``assets/...``) or None when the limit is reached."""
        if len(self.files) >= self.limit:
            self.skipped += 1
            return None
        n = self.counts[kind] = self.counts.get(kind, 0) + 1
        name = f"{self.stem}_{tag}{kind}{n}.{ext}"
        self.files[name] = data
        return f"assets/{name}"

    def count(self, kind: str) -> int:
        return self.counts.get(kind, 0)
