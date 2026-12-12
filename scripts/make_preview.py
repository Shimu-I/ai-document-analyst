"""Builds docs/assets/preview.png: a generated slide picture beside the Markdown the tool returns for it.
Run: TESSDATA_PREFIX=<folder with eng/ben> python scripts/make_preview.py
The Markdown shown is the real output of src.slides.read_slides, not typed by hand."""
import base64, html, io, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.slides import read_slides  # noqa: E402

FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
BOLD = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def font(paths, size):
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def make_slide():
    img = Image.new("RGB", (960, 540), "white")
    d = ImageDraw.Draw(img)
    d.text((50, 30), "Why this tool exists", fill="#1d2b53", font=font(BOLD, 54))
    rows = [("Picture slides cannot be copied", 0), ("OCR reads the text", 1), ("Bullets and nesting kept", 1),
            ("Chats count tokens", 0), ("Compact Markdown uses fewer", 1), ("Free, local, no API key", 0)]
    y = 140
    for text, lvl in rows:
        x = 60 + lvl * 56
        d.text((x, y), "\u2022  " + text, fill="#222222", font=font(FONTS, 36 if lvl == 0 else 31))
        y += 66
    return img


slide = make_slide()
buf = io.BytesIO()
slide.save(buf, "PNG")
res = read_slides(buf.getvalue(), "slide.png")[0]
md = res.markdown
print(md)
b64 = base64.b64encode(buf.getvalue()).decode()
page = f"""<!doctype html><meta charset=utf-8><style>
body{{margin:0;background:#F1E3D6;font-family:Inter,'DejaVu Sans',sans-serif;color:#3b3f52}}
.wrap{{width:1000px;padding:30px 32px 26px;box-sizing:border-box}}
h1{{margin:0 0 6px;font-size:38px;color:#525871}} .sub{{margin:0 0 20px;font-size:22px;color:#5d6173}}
.row{{display:flex;gap:28px;align-items:stretch}}
.card{{flex:1 1 0;min-width:0;background:#F8EBDF;border:1px solid #d9c3b3;border-radius:14px;padding:16px}}
.lab{{font-size:16px;letter-spacing:.06em;text-transform:uppercase;color:#857C91;font-weight:700;margin-bottom:10px}}
img{{width:100%;border-radius:8px;border:1px solid #d9c3b3;display:block}}
pre{{margin:0;background:#fff;border-radius:8px;padding:18px;font:17px/1.75 'DejaVu Sans Mono',monospace;white-space:pre-wrap;color:#1d1d1d;height:calc(100% - 30px);box-sizing:border-box;border:1px solid #d9c3b3}}
.arrow{{align-self:center;font-size:44px;color:#CD9FA0}}
.chips{{margin-top:20px;display:flex;gap:10px}} .chips span{{background:#F2C1A3;color:#3E4358;border-radius:999px;padding:6px 14px;font-size:19px;font-weight:600}}
</style><div class=wrap><h1>AI Document Analyst</h1><p class=sub>Slide saved as a picture in, Markdown with the same bullets and nesting out.</p>
<div class=row style="gap:18px"><div class=card><div class=lab>Input: slide picture</div><img src="data:image/png;base64,{b64}"></div>
<div class=arrow>&rarr;</div>
<div class=card><div class=lab>Output: Markdown</div><pre>{html.escape(md)}</pre></div></div>
<div class=chips><span>Local and free</span><span>Tesseract OCR</span><span>English + Bengali</span><span>Layout kept</span></div></div>"""
out = pathlib.Path("/tmp/pv/preview.html")
out.write_text(page)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1000, "height": 700}, device_scale_factor=2)
    pg.goto(f"file://{out}")
    h = pg.evaluate("document.querySelector('.wrap').getBoundingClientRect().height")
    pg.screenshot(path=str(ROOT / "docs/assets/preview.png"), clip={"x": 0, "y": 0, "width": 1000, "height": h})
    b.close()
