"""Result: converted files open as tabs, like in a browser. Each tab shows one file in full (preview, side by side with the
original, select and save, raw Markdown, downloads)."""
import streamlit as st

import result_tabs
import result_view
import ui
from src import history, store

ui.page_title("Result", "Done and ready. Read it, check it against the original, or save just the parts that are needed.", tick=True)

saved = store.ids()
rows = {row["id"]: row for row in history.fetch() if row["ok"] and row["id"] in saved}     # newest first
fresh = st.session_state.get("results", [])


def valid(token):
    if isinstance(token, int):
        return token in rows
    return isinstance(token, str) and token[1:].isdigit() and int(token[1:]) < len(fresh)


def name_of(token):
    if isinstance(token, int):
        return rows[token]["filename"] if token in rows else "file"
    return fresh[int(token[1:])]["filename"]


tabs = [t for t in st.session_state.get("tabs", []) if valid(t)]
wanted = st.session_state.pop("open_ids", None)                    # set by the button under Convert
if wanted is None and "tabs" not in st.session_state:             # a link from the Dashboard: /result?id=12
    q = st.query_params.get("id")
    wanted = [int(q)] if (q and str(q).isdigit()) else None
wanted = [t for t in (wanted or []) if valid(t)]
if wanted:
    tabs = result_tabs.add(tabs, wanted)
    st.session_state["tab_active"] = wanted[0]
st.session_state["tabs"] = tabs


def open_tab(token):
    st.session_state["tabs"] = result_tabs.add(st.session_state["tabs"], [token])
    st.session_state["tab_active"] = token


def close_tab():
    gone = st.session_state["tab_active"]
    rest, nxt = result_tabs.close(st.session_state["tabs"], gone)
    result_tabs.forget(st.session_state, f"v{gone}")
    st.session_state.get("loaded", {}).pop(gone, None)
    st.session_state["tabs"] = rest
    if nxt is None:
        st.session_state.pop("tab_active", None)
    else:
        st.session_state["tab_active"] = nxt


closed = [i for i in rows if i not in tabs]
if not tabs:
    if closed:
        st.markdown("#### Open a file")
        pick = st.selectbox("From the history", closed, format_func=lambda i: f"{rows[i]['ts'][:16]}  ·  {rows[i]['filename']}")
        st.button("Open in a tab", type="primary", on_click=open_tab, args=(pick,))
    else:
        st.info("Nothing to show yet. Convert a file first; every conversion can be opened here afterwards, "
                "also from the Dashboard history.")
    if st.button("Go to Convert"):
        st.switch_page("views/convert.py")
    st.stop()

if st.session_state.get("tab_active") not in tabs:
    st.session_state["tab_active"] = tabs[0]
bar, plus = st.columns([6, 1.5], vertical_alignment="bottom")
with bar:
    with st.container(key="filetabs"):
        active = st.radio("Open files", tabs, format_func=lambda t: "📄  " + result_tabs.short(name_of(t)), horizontal=True,
                          key="tab_active", label_visibility="collapsed")
with plus.popover("＋  Open file", use_container_width=True):
    if closed:
        pick = st.selectbox("From the history", closed, format_func=lambda i: f"{rows[i]['ts'][:16]}  ·  {rows[i]['filename']}",
                            key="tab_pick")
        st.button("Open in a new tab", key="tab_add", type="primary", on_click=open_tab, args=(pick,), use_container_width=True)
    else:
        st.caption("Every file of the history is open already. Convert another file to add more.")

c1, c2, c3, _ = st.columns([1.3, 1, 1, 4])
c1.button("✕  Close this tab", on_click=close_tab, use_container_width=True)
if c2.button("← Convert", use_container_width=True):
    st.switch_page("views/convert.py")
if c3.button("History", use_container_width=True):
    st.switch_page("views/dashboard.py")

token = active
loaded = st.session_state.setdefault("loaded", {})
if isinstance(token, int):
    if token not in loaded:
        r = store.load(token)
        if r is None:
            st.error("This result could not be read from disk any more.")
            st.stop()
        loaded[token] = r
        for k in list(loaded):                                     # keep a few files in memory, not every one ever opened
            if len(loaded) <= 4:
                break
            if k != token:
                del loaded[k]
    r = loaded[token]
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
