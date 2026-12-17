"""The two result-card tools of the Convert page: choose what to save, and check against the original file.

Kept in a module (not in the page script) so the page file stays short.
"""
from __future__ import annotations

import io
import zipfile

import streamlit as st

from src import compare, sections


def _zip(md_name: str, md: str, assets: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(md_name, md)
        for name, blob in assets.items():
            z.writestr(f"assets/{name}", blob)
    return buf.getvalue()


def _pages_regions(r: dict, key: str):
    """(numbers, labels, texts): the Markdown cut into the original's pages or slides, or None when not possible."""
    name, data = r["filename"], r.get("_orig")
    if not data or not name.lower().endswith((".pdf", ".pptx")):
        return None
    ck = f"regions_{key}"
    if ck not in st.session_state:
        pages = tuple(r["page_range"]) if r.get("page_range") else None
        units = compare.original_units(data, name, pages)
        texts = compare.align(r["markdown"], units)
        st.session_state[ck] = ([u.number for u in units], [u.label for u in units], texts)
    return st.session_state[ck]


def select_pages(r: dict, key: str, regions, assets: dict[str, bytes]) -> None:
    numbers, labels, texts = regions
    what = "slides" if labels and labels[0].startswith("Slide") else "pages"
    ref = sections.first_reference_part(texts)
    whole = ref is not None and sections.references_start_page(texts)       # References open the page: drop it too
    suggestion = sections.compress(numbers if ref is None else numbers[: ref if whole else ref + 1])
    st.caption(f"Type the {what} to save, for example 1-5, 8, 10-12. The {what} are those of the original file "
               f"({numbers[0]} to {numbers[-1]}). Text is assigned to a page by matching it with the original, so "
               "a paragraph that runs over a page break can land on either side.")
    if ref is not None:
        if whole:
            st.info(f"The References start at the top of {what[:-1]} {numbers[ref]}, so the suggestion stops before it.")
        else:
            st.info(f"The References start part-way down {what[:-1]} {numbers[ref]}, so the suggestion keeps that {what[:-1]} "
                    "(it may also hold the end of the text). Change the numbers freely.")
    tk = f"pgtext_{key}"
    if tk not in st.session_state:
        st.session_state[tk] = suggestion
    c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
    c1.text_input(f"{what.capitalize()} to save", key=tk)
    c2.button("All", key=f"pgall_{key}", on_click=lambda: st.session_state.__setitem__(tk, sections.compress(numbers)),
              use_container_width=True)
    try:
        chosen = sections.parse_page_list(st.session_state[tk], numbers)
    except ValueError as e:
        st.error(str(e))
        return
    index = {n: i for i, n in enumerate(numbers)}
    text = "\n\n".join(texts[index[n]].strip("\n") for n in chosen if texts[index[n]].strip()) + "\n"
    from src.convert.base import estimate_tokens
    total = sum(estimate_tokens(t) for t in texts)
    picked = estimate_tokens(text)
    st.markdown(f"**{len(chosen)} of {len(numbers)} {what} · ≈{picked:,} of {total:,} tokens**")
    base = r["markdown_filename"].rsplit(".", 1)[0] + f"-{what}-" + sections.compress(chosen).replace(", ", "_")
    d1, d2 = st.columns(2)
    d1.download_button(f"⬇️ Save selected {what} (.md)", text, file_name=base + ".md", mime="text/markdown",
                       key=f"pgmd_{key}", type="primary", use_container_width=True)
    used = sections.assets_used(text, assets) if assets else {}
    if used:
        d2.download_button("⬇️ Save selected + images (.zip)", _zip(base + ".md", text, used), file_name=base + ".zip",
                           mime="application/zip", key=f"pgzip_{key}", use_container_width=True)


def select_and_save(r: dict, md: str, key: str, assets: dict[str, bytes]) -> None:
    regions = _pages_regions(r, key)
    if regions:
        mode = st.radio("Choose by", ["Pages or slides", "Sections"], horizontal=True, key=f"mode_{key}")
        if mode == "Pages or slides":
            select_pages(r, key, regions, assets)
            return
    else:
        st.caption("Choosing by page is available for PDF and PowerPoint files; this file is chosen by section.")
    select_sections(r, md, key, assets)


def select_sections(r: dict, md: str, key: str, assets: dict[str, bytes]) -> None:
    secs = sections.split_sections(md)
    st.caption("Tick the parts that are needed and save only those. This works for any document. Sections called "
               "References or Bibliography start unticked. Nothing is changed in the conversion itself.")
    if len(secs) < 2:
        st.info("No headings were found, so there is nothing to choose between. Use the page range before "
                "converting (PDF and PowerPoint), or save the whole file.")
        return
    keys = [f"sel_{key}_{s.index}" for s in secs]
    for s, k in zip(secs, keys):
        if k not in st.session_state:
            st.session_state[k] = s.default_on

    def set_all(value):
        for k in keys:
            st.session_state[k] = value

    def references_off():
        for s, k in zip(secs, keys):
            st.session_state[k] = s.default_on

    b1, b2, b3 = st.columns(3)
    b1.button("Select all", key=f"all_{key}", on_click=set_all, args=(True,), use_container_width=True)
    b2.button("Clear", key=f"none_{key}", on_click=set_all, args=(False,), use_container_width=True)
    b3.button("All except references", key=f"ref_{key}", on_click=references_off, use_container_width=True)

    chosen: list[int] = []
    with st.container(height=320, border=True):
        for s, k in zip(secs, keys):
            title = s.title if len(s.title) <= 90 else s.title[:89] + "…"
            if st.checkbox(f"{title}  ·  ≈{s.tokens:,} tokens", key=k):
                chosen.append(s.index)

    total = sum(s.tokens for s in secs)
    picked = sum(s.tokens for s in secs if s.index in set(chosen))
    st.markdown(f"**{len(chosen)} of {len(secs)} parts selected · ≈{picked:,} of {total:,} tokens**")
    text = sections.join(secs, chosen) if chosen else ""
    base = r["markdown_filename"].rsplit(".", 1)[0] + "-selected"
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Save selected (.md)", text, file_name=base + ".md", mime="text/markdown",
                       key=f"selmd_{key}", type="primary", disabled=not chosen, use_container_width=True)
    used = sections.assets_used(text, assets) if (chosen and assets) else {}
    if used:
        d2.download_button("⬇️ Save selected + images (.zip)", _zip(base + ".md", text, used),
                           file_name=base + ".zip", mime="application/zip", key=f"selzip_{key}",
                           disabled=not chosen, use_container_width=True)




def compare_view(r: dict, key: str) -> None:
    data, name = r.get("_orig"), r["filename"]
    if not data or not compare.supported(name):
        st.info("The side-by-side check is available for PDF, Word, PowerPoint, Excel, CSV and plain text files.")
        return
    rk = f"cmp_{key}"
    if rk not in st.session_state:
        pages = tuple(r["page_range"]) if r.get("page_range") else None
        with st.spinner("Reading the original file again"):
            st.session_state[rk] = compare.compare(data, name, r["markdown"], pages)
    rep = st.session_state[rk]
    units = rep.units
    miss_total = rep.total - rep.found
    line = f"{rep.coverage * 100:.1f}% of the original's {rep.total:,} words are in the Markdown ({miss_total:,} not found)."
    if rep.total == 0:
        st.info("The original has no text that can be read this way (a scanned file, for example).")
    elif rep.coverage >= 0.99:
        st.success("Matches. " + line)
    elif rep.coverage >= 0.95:
        st.warning("Small differences. " + line)
    else:
        st.error("Clear differences. " + line)
    if not units:
        return
    st.markdown('<span class="chip add">yellow</span> in the Markdown but not found in the original &nbsp; '
                '<span class="chip miss">red</span> in the original but not found in the Markdown (Text tab, right) &nbsp; '
                'Headings, picture descriptions and OCR text added by the converter are not marked.',
                unsafe_allow_html=True)
    if (r.get("stats") or {}).get("headers_footers_removed"):
        st.caption("Repeated page headers, footers and page numbers are removed on purpose, so they appear as not found.")

    def weak(u):
        return u.coverage < 0.98 and u.words > 0

    sk, ok = f"cmpsel_{key}", f"cmponly_{key}"
    only = False
    if len(units) > 1 and any(weak(u) for u in units):
        only = st.checkbox("Only the pages with differences", key=ok)
    shown = [i for i, u in enumerate(units) if (weak(u) or not only)] or list(range(len(units)))
    if sk not in st.session_state or st.session_state[sk] not in shown:
        st.session_state[sk] = min(shown, key=lambda i: units[i].coverage) if any(weak(u) for u in units) else shown[0]

    def step(delta):
        pos = shown.index(st.session_state[sk]) + delta
        st.session_state[sk] = shown[max(0, min(len(shown) - 1, pos))]

    n1, n2, n3 = st.columns([1, 4, 1], vertical_alignment="bottom")
    n1.button("◀ Previous", key=f"prev_{key}", on_click=step, args=(-1,), use_container_width=True)
    n3.button("Next ▶", key=f"next_{key}", on_click=step, args=(1,), use_container_width=True)

    def label(i):
        u = units[i]
        return f"{u.label} · {u.coverage * 100:.0f}% found" + ("  ⚠" if weak(u) else "")

    n2.selectbox("Show", shown, format_func=label, key=sk)
    u = units[st.session_state[sk]]

    left, right = st.columns(2, gap="medium")
    with left:
        st.markdown('<div class="pane-title">Markdown (extracted)</div>', unsafe_allow_html=True)
        with st.container(height=620, border=True):
            if u.markdown_html.strip():
                st.markdown(f'<div class="cmp-text">{u.markdown_html}</div>', unsafe_allow_html=True)
            else:
                st.caption("No Markdown text belongs to this page. It may hold only a picture, or its text was placed "
                           "on a neighbouring page.")
    with right:
        st.markdown('<div class="pane-title">Original file</div>', unsafe_allow_html=True)
        pk = f"origpdf_{key}"
        if pk not in st.session_state:
            with st.spinner("Drawing the original pages"):
                st.session_state[pk] = compare.as_pdf(data, name) or b""
        pdf = st.session_state[pk]
        number = u.number
        with st.container(height=620, border=True):
            if pdf and not number:                          # Word: no page numbers in the text, so the page is picked
                total = compare.pdf_page_count(pdf)
                number = st.number_input("Page of the original", min_value=1, max_value=max(total, 1), value=1,
                                         key=f"pgpick_{key}") if total else 0
            png = compare.pdf_page_png(pdf, int(number)) if (pdf and number) else None
            if png:
                t_img, t_txt = st.tabs(["Page picture", "Text"])
                with t_img:
                    st.image(png)
                with t_txt:
                    st.markdown(f'<div class="cmp-text">{u.original_html}</div>', unsafe_allow_html=True)
            else:
                if name.lower().endswith((".pptx", ".docx")):
                    st.caption("The page picture needs LibreOffice (sudo apt install libreoffice-impress "
                               "libreoffice-writer). The text of the original is shown instead.")
                st.markdown(f'<div class="cmp-text">{u.original_html}</div>', unsafe_allow_html=True)
    with st.expander(f"Words not found in the Markdown (whole file: {miss_total:,})"):
        st.write(", ".join(f"{w} ×{n}" if n > 1 else w for w, n in rep.missing) if rep.missing else "None.")
    with st.expander("Words only in the Markdown"):
        st.write(", ".join(f"{w} ×{n}" if n > 1 else w for w, n in rep.added) if rep.added else "None.")
