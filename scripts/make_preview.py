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
    img = Image.new("RGB", (1280, 720), "white")
    d = ImageDraw.Draw(img)
    d.text((80, 50), "Development Methodologies", fill="#1d2b53", font=font(BOLD, 54))
    rows = [("Agile Development", 0), ("Scrum and Kanban boards", 1), ("Extreme Programming (XP)", 0),
            ("Pair programming", 1), ("Test-first development", 1), ("Develop Your Own Methodology", 0)]
    y = 190
    for text, lvl in rows:
        x = 100 + lvl * 70
        d.text((x, y), "•  " + text, fill="#222222", font=font(FONTS, 40 if lvl == 0 else 34))
        y += 88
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
.wrap{{width:1400px;padding:36px 40px 30px;box-sizing:border-box}}
h1{{margin:0 0 4px;font-size:30px;color:#525871}} .sub{{margin:0 0 22px;font-size:17px;color:#6b6f80}}
.row{{display:flex;gap:28px;align-items:stretch}}
.card{{flex:1;background:#F8EBDF;border:1px solid #d9c3b3;border-radius:14px;padding:16px}}
.lab{{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#857C91;font-weight:700;margin-bottom:10px}}
img{{width:100%;border-radius:8px;border:1px solid #d9c3b3;display:block}}
pre{{margin:0;background:#fff;border-radius:8px;padding:18px;font:18px/1.7 'DejaVu Sans Mono',monospace;color:#1d1d1d;height:calc(100% - 30px);box-sizing:border-box;border:1px solid #d9c3b3}}
.arrow{{align-self:center;font-size:40px;color:#CD9FA0}}
.chips{{margin-top:20px;display:flex;gap:10px}} .chips span{{background:#F2C1A3;color:#3E4358;border-radius:999px;padding:6px 14px;font-size:15px;font-weight:600}}
</style><div class=wrap><h1>AI Document Analyst</h1><p class=sub>A slide saved as a picture becomes editable Markdown with the same bullets and nesting.</p>
<div class=row><div class=card><div class=lab>Input: slide as a picture (PNG)</div><img src="data:image/png;base64,{b64}"></div>
<div class=arrow>&rarr;</div>
<div class=card><div class=lab>Output: Markdown from OCR</div><pre>{html.escape(md)}</pre></div></div>
<div class=chips><span>Local and free</span><span>Tesseract OCR</span><span>English + Bengali</span><span>Layout kept</span></div></div>"""
out = pathlib.Path("/tmp/pv/preview.html")
out.write_text(page)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1400, "height": 700}, device_scale_factor=1.5)
    pg.goto(f"file://{out}")
    h = pg.evaluate("document.querySelector('.wrap').getBoundingClientRect().height")
    pg.screenshot(path=str(ROOT / "docs/assets/preview.png"), clip={"x": 0, "y": 0, "width": 1400, "height": h})
    b.close()
