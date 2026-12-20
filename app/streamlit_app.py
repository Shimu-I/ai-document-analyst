"""Web app entry point.   streamlit run app/streamlit_app.py

Pages: Home (landing page with features and a short manual), Convert (the tool), Dashboard (history of
conversions), User guide (interactive tour), Options reference (options, formats, limits). Navigation is a top bar; the sidebar is hidden.
Needs Streamlit 1.36 or newer (st.navigation).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

import ui  # noqa: E402

@st.cache_resource(show_spinner=False)
def _warm() -> bool:
    """Import the heavy modules once, when the app first opens, so the first visit to each page is not slow."""
    import pandas  # noqa: F401
    from src import history, precheck, service, store  # noqa: F401
    import landing  # noqa: F401
    return True


st.set_page_config(page_title="Document Analyst", page_icon=str(Path(__file__).with_name("assets") / "logo.png"), layout="wide", initial_sidebar_state="collapsed")
ui.inject_css()
_warm()

pages = [
    st.Page("views/home.py", title="Home", icon="🏠", default=True),
    st.Page("views/convert.py", title="Convert", icon="📄"),
    st.Page("views/viewer.py", title="Result", icon="📖", url_path="result"),
    st.Page("views/dashboard.py", title="Dashboard", icon="📊"),
    st.Page("views/tour.py", title="User guide", icon="🧭", url_path="how-to-use"),
    st.Page("views/guide.py", title="Options reference", icon="📘", url_path="guide"),
    st.Page("views/docs.py", title="Documentation", icon="📚"),
]
current = st.navigation(pages)          # registers the pages; the sidebar list is hidden by CSS
ui.topbar(current.title)
if current.title != "Home":
    ui.page_art()
current.run()
if current.title != "Home":
    ui.page_foot()
