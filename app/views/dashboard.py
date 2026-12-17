"""Dashboard: history of every conversion, with time spent and document types."""
import html

import pandas as pd
import streamlit as st

import ui
from src import history, store

ui.page_title("Dashboard", "Every conversion made in this app: when, what type, how long it took.")

try:
    rows = history.fetch()
except Exception as e:
    st.error(f"The history could not be read: {e}")
    rows = []

if not rows:
    with st.container(border=True):
        st.markdown("**No conversions yet.**")
        st.caption("Each file converted on the Convert page is recorded here with its date, type, size and "
                   "processing time. Only names and counts are stored, never the document text.")
        if st.button("Go to Convert", type="primary"):
            st.switch_page("views/convert.py")
    st.stop()

df = pd.DataFrame(rows)
df["ts"] = pd.to_datetime(df["ts"])
df["date"] = df["ts"].dt.date
df["doc_type"] = df["doc_type"].replace("", "(failed)")

# ------------------------------------------------------------------ filters
f1, f2, f3 = st.columns([1.2, 1.6, 1])
lo, hi = df["date"].min(), df["date"].max()
period = f1.date_input("Period", value=(lo, hi), min_value=lo, max_value=hi)
types = f2.multiselect("Document type", sorted(df["doc_type"].unique()))
status = f3.selectbox("Status", ["All", "Converted", "Failed"])
if isinstance(period, (tuple, list)) and len(period) == 2:
    df = df[(df["date"] >= period[0]) & (df["date"] <= period[1])]
if types:
    df = df[df["doc_type"].isin(types)]
if status == "Converted":
    df = df[df["ok"] == 1]
elif status == "Failed":
    df = df[df["ok"] == 0]

if df.empty:
    st.info("No conversions match these filters.")
    st.stop()

# ------------------------------------------------------------------ totals
good = df[df["ok"] == 1]
tiles = [
    ("Documents", f"{len(df):,}"),
    ("Success rate", f"{100 * len(good) / len(df):.0f}%"),
    ("Processing time", ui.human_time(float(df["seconds"].sum()))),
    ("Average time", ui.human_time(float(good["seconds"].mean())) if len(good) else "–"),
    ("Data processed", ui.human_size(float(df["size_bytes"].sum()))),
    ("Words converted", f"{int(good['words'].sum()):,}"),
    ("≈ Tokens produced", f"{int(good['tokens'].sum()):,}"),
    ("Tables found", f"{int(good['tables'].sum()):,}"),
    ("Figures saved", f"{int(good['figures'].sum()):,}"),
    ("Equations kept", f"{int(good['formulas'].sum()):,}"),
]
st.markdown('<div class="kpis">' + "".join(f"<div class='kpi'><span>{n}</span><b>{v}</b></div>" for n, v in tiles)
            + "</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ history (above the charts)
h1, h2, h3 = st.columns([3, 1.2, 1], vertical_alignment="center")
h1.subheader("History")
show_all = h2.toggle("Show all rows", value=False, help="Off: the latest 15 conversions.")
h3.download_button("⬇️ Export CSV", history.to_csv(rows), file_name="conversion_history.csv", mime="text/csv",
                   use_container_width=True)
latest = df.sort_values("ts", ascending=False)
if not show_all:
    latest = latest.head(15)


def cell(v):
    return html.escape(str(v))


heads = [("When", ""), ("File", ""), ("Type", ""), ("Size", "num"), ("Pages", "num"), ("Words", "num"),
         ("≈ Tokens", "num"), ("Tables", "num"), ("Figures", "num"), ("Time", "num"), ("Status", ""), ("Result", "")]
widths = [8, 20, 13, 6, 5, 6, 6, 5, 6, 6, 7, 10]
saved = store.ids()
theme = "&theme=dim" if ui.dim() else ""
colgroup = "".join(f"<col style='width:{w}%'>" for w in widths)
thead = "".join(f"<th class='{c}'>{n}</th>" for n, c in heads)
trs = []
for r in latest.itertuples():
    ok = int(r.ok) == 1
    err = f"<span class='err'>{cell(r.error)}</span>" if (not ok and r.error) else ""
    trs.append("<tr>" + "".join([
        f"<td>{r.ts:%Y-%m-%d}<br>{r.ts:%H:%M}</td>",
        f"<td>{cell(r.filename)}{err}</td>",
        f"<td>{cell(r.doc_type)}<br><span style='color:var(--muted)'>{cell(r.ext)}</span></td>",
        f"<td class='num'>{cell(ui.human_size(r.size_bytes))}</td>",
        f"<td class='num'>{int(r.pages)}</td>",
        f"<td class='num'>{int(r.words):,}</td>",
        f"<td class='num'>{int(r.tokens):,}</td>",
        f"<td class='num'>{int(r.tables)}</td>",
        f"<td class='num'>{int(r.figures)}</td>",
        f"<td class='num'>{cell(ui.human_time(float(r.seconds)))}</td>",
        f"<td class='{'ok' if ok else 'bad'}'>{'Converted' if ok else 'Failed'}</td>",
        (f"<td><a class='openbtn' target='_self' href='/result?id={int(r.id)}{theme}'>📖 Open</a></td>"
         if int(r.id) in saved else "<td class='none'>not kept</td>"),
    ]) + "</tr>")
st.markdown(f"<div class='htable-wrap'><table class='htable'><colgroup>{colgroup}</colgroup>"
            f"<thead><tr>{thead}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>", unsafe_allow_html=True)
if not show_all and len(df) > 15:
    st.caption(f"Showing the latest 15 of {len(df)}. Turn on \"Show all rows\" for the rest.")

with st.expander("Clear history"):
    st.caption("Deletes every record shown here. Converted files are not affected.")
    if st.checkbox("Confirm deletion of the whole history") and st.button("Delete history"):
        n = history.clear()
        st.success(f"Deleted {n} record(s).")
        st.rerun()

# ------------------------------------------------------------------ charts (last)
st.subheader("Charts")
c1, c2 = st.columns(2)
with c1.container(border=True):
    st.markdown("**Documents per day**")
    st.bar_chart(df.groupby("date").size().rename("documents"), color="#525871", height=200)
with c2.container(border=True):
    st.markdown("**Processing time per day (seconds)**")
    st.bar_chart(df.groupby("date")["seconds"].sum().rename("seconds"), color="#CD9FA0", height=200)
c3, c4 = st.columns(2)
with c3.container(border=True):
    st.markdown("**By document type**")
    if len(good):
        st.bar_chart(good.groupby("doc_type").size().rename("documents"), color="#525871", height=200)
    else:
        st.caption("Nothing converted yet in this selection.")
with c4.container(border=True):
    st.markdown("**By file format**")
    st.bar_chart(df.groupby("ext").size().rename("documents"), color="#CD9FA0", height=200)
