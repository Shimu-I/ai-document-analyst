"""Builds docs/assets/ui_home.png (light) and docs/assets/ui_home_dim.png (Dim): the top of the Home page, rendered from the
page's own HTML and CSS (Streamlit itself is replaced by a stand-in, so the top bar is a copy of its markup).
Run: python scripts/make_home_shots.py"""
import pathlib, re, sys, types

ROOT = pathlib.Path(__file__).resolve().parents[1]
st = types.ModuleType("streamlit")
st.session_state, st.query_params = {}, {}
st.cache_data = lambda *a, **k: (lambda f: f)
sys.modules["streamlit"] = st
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))      # ui.py and landing.py import their siblings by plain name
import brand, ui, landing  # noqa: E402

NAV = ('<div class="st-key-topbar"><div data-testid="stHorizontalBlock" style="display:flex;align-items:center;gap:1rem;white-space:nowrap">'
       '<div class="brand"><span class="mark">'+brand.LOGO_SVG+'</span>Document Analyst</div><span class="stbadge ok">AI model · ready</span>'
       '<a class="navlink" style="background:rgba(31,74,53,.14);font-weight:700">Home</a><a class="navlink">Features</a>'
       '<a class="navlink">How it works</a><a class="navlink">About</a><a class="navlink">User guide</a><a class="navlink">Dashboard</a>'
       '<a class="navlink">Docs</a><a class="navlink" style="margin-left:auto;background:linear-gradient(180deg,#2E694B,#1F4A35);'
       'color:#FCF4DB!important;font-weight:650;border-radius:12px;padding:0 1.2rem">Open the app</a>'
       '<button style="border-radius:50%;width:2.6rem;height:2.6rem">☾</button></div></div>')


def page(dim: bool) -> str:
    strip = lambda x: re.sub(r"</?style>", "", x)
    css = strip(ui.CSS) + strip(landing.css()) + "body{margin:0;font-family:system-ui}.stApp{background:var(--bg)}"
    if dim:
        css += strip(ui.DIM_CSS)
    body = f'<div data-testid="stVerticalBlock" style="display:flex;flex-direction:column;gap:1rem">{NAV}{landing.hero()}</div>'
    return (f"<!doctype html><meta charset=utf-8><style>{css}</style><body><div class='stApp'>"
            f"<div data-testid='stMainBlockContainer' class='block-container'>{body}</div></div>")


from playwright.sync_api import sync_playwright  # noqa: E402
with sync_playwright() as p:
    b = p.chromium.launch()
    for dim, name in ((False, "ui_home.png"), (True, "ui_home_dim.png")):
        tmp = pathlib.Path("/tmp") / f"home_{name}.html"
        tmp.write_text(page(dim))
        pg = b.new_page(viewport={"width": 1700, "height": 780})
        pg.goto(f"file://{tmp}")
        pg.wait_for_timeout(4200)                      # let the entrance animation finish
        pg.screenshot(path=str(ROOT / "docs/assets" / name))
    b.close()
