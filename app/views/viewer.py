"""Result: one converted file in full (preview, side by side with the original, select and save, raw Markdown)."""
import streamlit as st

import result_view
import ui
from src import history, store

ui.page_title("Result", "Read a converted file, compare it with the original, or save only the parts needed.")

saved = store.ids()
options = {}                                   # token -> label, newest first
for row in history.fetch():
    if row["ok"] and row["id"] in saved:
        options[row["id"]] = f"{row['ts'][:16]}  ·  {row['filename']}"
fresh = st.session_state.get("results", [])
for i, r in enumerate(fresh):
    if r.get("_id") not in options:
        options[f"s{i}"] = f"just now  ·  {r['filename']}  (not saved to history)"

if not options:
    st.info("Nothing to show yet. Convert a file first; every conversion can be opened here afterwards, "
            "also from the Dashboard history.")
    if st.button("Go to Convert", type="primary"):
        st.switch_page("views/convert.py")
    st.stop()

wanted = st.session_state.pop("open_id", None)           # set by the 'Open full view' button
if wanted is None and "viewer_pick" not in st.session_state:     # a link from the Dashboard: /result?id=12
    q = st.query_params.get("id")
    wanted = int(q) if (q and str(q).isdigit()) else None
tokens = list(options)
if wanted in options:
    st.session_state["viewer_pick"] = wanted
if st.session_state.get("viewer_pick") not in options:
    st.session_state["viewer_pick"] = tokens[0]

top1, top2, top3 = st.columns([4, 1, 1], vertical_alignment="bottom")
top1.selectbox("Conversion", tokens, format_func=lambda t: options[t], key="viewer_pick")
if top2.button("← Convert", use_container_width=True):
    st.switch_page("views/convert.py")
if top3.button("History", use_container_width=True):
    st.switch_page("views/dashboard.py")

token = st.session_state["viewer_pick"]
if isinstance(token, int):
    r = store.load(token)
    if r is None:
        st.error("This result could not be read from disk any more.")
        st.stop()
    inc = False
else:
    r = fresh[int(token[1:])]
    inc = st.session_state.get("include_summary", False)
if isinstance(token, int):
    st.query_params["id"] = str(token)
elif "id" in st.query_params:
    del st.query_params["id"]
key = f"v{token}"
result_view.summary_card(r, key, inc)
st.markdown("")
result_view.full_view(r, key, inc)
