"""Builds docs/assets/ui_home_dim.png: the top of the Home page in Dim mode, rendered from the page's own HTML and CSS
(Streamlit itself is replaced by a stand-in). Run: python scripts/make_home_dim.py"""
import pathlib, sys, types

ROOT = pathlib.Path(__file__).resolve().parents[1]
st = types.ModuleType("streamlit")
st.session_state, st.query_params = {}, {}
st.cache_data = lambda *a, **k: (lambda f: f)
sys.modules["streamlit"] = st
sys.path.insert(0, str(ROOT))
from app import ui, landing  # noqa: E402

LINKS = ["Home", "Features", "How it works", "About", "User guide", "Dashboard", "Docs"]
cols = ['<div data-testid="stColumn"><div class="brand">Document Analyst</div></div>',
        '<div data-testid="stColumn"><div class="chipwrap"><span class="stbadge">AI model · off</span></div></div>']
for i, name in enumerate(LINKS):
    if name in ("Features", "How it works", "About"):
        cols.append(f'<div data-testid="stColumn"><a class="navlink">{name}</a></div>')
    else:
        cur = ' aria-current="page"' if name == "Home" else ""
        cols.append(f'<div data-testid="stColumn"><div data-testid="stPageLink"><a{cur}><p>{name}</p></a></div></div>')
cols.append('<div data-testid="stColumn"><div data-testid="stPageLink"><a><p>Open the app</p></a></div></div>')
cols.append('<div data-testid="stColumn"><button>☀</button></div>')
bar = '<div class="st-key-topbar"><div data-testid="stHorizontalBlock" style="display:flex">' + "".join(cols) + "</div></div>"
page = (f"<!doctype html><meta charset=utf-8><style>body{{margin:0;background:#2A2E3E;font-family:Inter,'Source Sans 3',sans-serif}}"
        f".block-container>*{{margin-bottom:1rem}}</style><body class='stApp'><div class='block-container'>"
        f"{ui.CSS}{landing.LANDING_CSS}{ui.DIM_CSS}{bar}{landing.hero()}</div>")
tmp = pathlib.Path("/tmp/home_dim.html")
tmp.write_text(page)
from playwright.sync_api import sync_playwright  # noqa: E402
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1905, "height": 800})
    pg.goto(f"file://{tmp}")
    bottom = pg.evaluate("document.querySelector('.lp-hero').getBoundingClientRect().bottom")
    pg.screenshot(path=str(ROOT / "docs/assets/ui_home_dim.png"), clip={"x": 0, "y": 0, "width": 1905, "height": min(700, bottom + 10)})
    b.close()
