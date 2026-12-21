"""The two result-card tools of the Convert page: choose what to save, and check against the original file.

Kept in a module (not in the page script) so the page file stays short.
"""
from __future__ import annotations

import io
import json
import re
import zipfile

import streamlit as st
import streamlit.components.v1 as components

import ui
from src import compare, preview, sections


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




PAGES_AT_A_TIME = 60
VIEW_HEIGHT = 780

# Runs in a zero-height frame: shows "Page k of N" in the bar that stays at the top of the scrolling area while reading,
# and scrolls to a page after Previous, Next or the Show list. If it cannot run, the page still works.
_SCROLL_JS = """<script>
/* %(stamp)s */
(function () {
  var w = window.parent, d = w.document, label = %(label)s, last = %(last)s, tries = 0;
  function scroller(el) {
    var c = el.parentElement;
    while (c && c !== d.body) {
      var o = w.getComputedStyle(c).overflowY;
      if ((o === "auto" || o === "scroll") && c.scrollHeight > c.clientHeight + 4) return c;
      c = c.parentElement;
    }
    return null;
  }
  function setup() {
    var rs = Array.prototype.slice.call(d.querySelectorAll(".cmp-rowhead"));
    var c = rs.length ? scroller(rs[0]) : null;
    if (!c) { if (tries++ < 50) setTimeout(setup, 100); return; }
    var bar = d.querySelector(".cmp-sticky");
    function update() {
      var top = c.getBoundingClientRect().top + 56, cur = rs[0];
      for (var i = 0; i < rs.length; i++) { if (rs[i].getBoundingClientRect().top <= top) cur = rs[i]; else break; }
      if (bar) bar.innerHTML = "<b>" + cur.querySelector("b").textContent + "</b>" + (last ? " of " + last : "");
    }
    if (c.__cmpFn) c.removeEventListener("scroll", c.__cmpFn);
    c.__cmpFn = update; c.addEventListener("scroll", update); update();
    if (label) {
      for (var j = 0; j < rs.length; j++) {
        if (rs[j].textContent.indexOf(label + " \u00b7") === 0) {
          c.scrollTo({ top: rs[j].getBoundingClientRect().top - c.getBoundingClientRect().top + c.scrollTop - 54, behavior: "smooth" });
          break;
        }
      }
    }
  }
  try { setup(); } catch (e) { }
})();
</script>"""


def _page_pictures(pdf: bytes, numbers: list[int], key: str) -> dict[int, bytes]:
    """JPEG pictures of the wanted pages, drawn once and kept for the session."""
    have = st.session_state.setdefault(f"pgimgs_{key}", {})
    need = [n for n in numbers if n not in have]
    if need and pdf:
        bar = st.progress(0.0, text="Drawing the original pages")

        def report(done, total):
            bar.progress(done / total, text=f"Drawing the original pages ({done} of {total})")

        have.update(compare.pdf_pages_jpeg(pdf, need, on_page=report))
        bar.empty()
    return have


def original_pdf(r: dict, key: str) -> bytes:
    """The original file as a PDF (made once per file with LibreOffice for Word and PowerPoint), or b""."""
    data, name = r.get("_orig"), r["filename"]
    pk = f"origpdf_{key}"
    if pk not in st.session_state:
        if data and name.lower().endswith((".pdf", ".pptx", ".docx")):
            with st.spinner("Preparing the original file for display"):
                st.session_state[pk] = compare.as_pdf(data, name) or b""
        else:
            st.session_state[pk] = b""
    return st.session_state[pk]


_AUTOPLAY_JS = """<script>
(function() {
  var P = window.parent, D = P.document, run = %(run)s, secs = %(secs)s;
  if (P.__apTimer) { P.clearInterval(P.__apTimer); P.__apTimer = null; }
  var old = D.getElementById('ap-panel'); if (old) old.remove();
  if (!run) return;
  if (!D.getElementById('ap-style')) {
    var st = D.createElement('style'); st.id = 'ap-style';
    st.textContent = '#ap-panel{position:fixed;left:14px;top:50%%;transform:translateY(-50%%);z-index:99999;width:92px;padding:12px 8px 14px;'
      + 'border-radius:26px;background:linear-gradient(180deg,#2E694B,#1F4A35);color:#FFFBEE;text-align:center;'
      + 'font:700 13px/1.2 system-ui,sans-serif;box-shadow:0 12px 30px rgba(0,0,0,.38),inset 0 1px 0 rgba(255,255,255,.3);}'
      + '#ap-panel .lab{font-size:10px;letter-spacing:.14em;opacity:.85;margin-bottom:8px;}'
      + '#ap-stop{width:100%%;border:1px solid rgba(255,255,255,.6);border-radius:999px;padding:9px 0;cursor:pointer;color:#fff;font:800 14px system-ui,sans-serif;'
      + 'background:linear-gradient(180deg,#F7A99B 0%%,#D8584A 50%%,#C5473A 52%%,#D8584A 100%%);box-shadow:inset 0 2px 0 rgba(255,255,255,.55),0 6px 14px rgba(0,0,0,.3);}'
      + '#ap-stop:hover{filter:brightness(1.08);}'
      + '#ap-track{position:relative;width:8px;height:150px;margin:0 auto;background:rgba(255,255,255,.22);border-radius:6px;}'
      + '#ap-top{position:absolute;left:50%%;top:-9px;transform:translateX(-50%%);width:2px;height:10px;background:#F6D9BD;}'
      + '#ap-fill{position:absolute;left:0;top:0;width:100%%;height:0;background:linear-gradient(180deg,#F6D9BD,#FFF6D6);border-radius:6px;transition:height .6s ease;}'
      + '#ap-head{position:absolute;left:50%%;top:0;transform:translate(-50%%,-2px);font-size:30px;line-height:30px;color:#FFF6D6;transition:top .6s ease;'
      + 'animation:apdown 1s ease-in-out infinite;text-shadow:0 2px 6px rgba(0,0,0,.4);}'
      + '#ap-txt{margin-top:22px;font-size:15px;}'
      + '@keyframes apdown{0%%,100%%{margin-top:-4px}50%%{margin-top:6px}}'
      + '@media (max-width:900px){#ap-panel{width:70px;left:6px}}';
    D.head.appendChild(st);
  }
  var panel = D.createElement('div'); panel.id = 'ap-panel';
  panel.innerHTML = '<div class="lab">AUTO-PLAY</div><button id="ap-stop">&#9208; Stop</button>'
    + '<div id="ap-track"><div id="ap-top"></div><div id="ap-fill"></div><div id="ap-head">&#8595;</div></div><div id="ap-txt">Playing</div>';
  D.body.appendChild(panel);
  function stopButton() { return D.querySelector('[class*="st-key-apstop_"] button'); }
  function endPlay() {                       // let the page know, so its Stop button turns back into Play
    P.clearInterval(P.__apTimer); P.__apTimer = null;
    var b = D.getElementById('ap-panel'); if (b) b.remove();
    var sb = stopButton(); if (sb) sb.click();
  }
  D.getElementById('ap-stop').onclick = function() { var sb = stopButton(); if (sb) sb.click(); else endPlay(); };
  function cards() { return Array.prototype.slice.call(D.querySelectorAll('.st-key-prevcards [data-testid="stExpander"] details')); }
  function label(i, n) {
    var t = D.getElementById('ap-txt'); if (t) t.textContent = (i + 1) + ' / ' + n;
    var share = n > 1 ? i / (n - 1) : 1, h = 150 * share;
    var f = D.getElementById('ap-fill'); if (f) f.style.height = h + 'px';
    var hd = D.getElementById('ap-head'); if (hd) hd.style.top = h + 'px';
  }
  function scroller(el) {                    // the element that really scrolls (Streamlit's main area)
    var n = el.parentElement;
    while (n && n !== D.body) { var o = P.getComputedStyle(n).overflowY; if ((o === 'auto' || o === 'scroll') && n.scrollHeight > n.clientHeight) return n; n = n.parentElement; }
    return D.scrollingElement || D.documentElement;
  }
  function place(el, smooth) {               // bring the top of this card to just under the page header
    var sc = scroller(el), box = sc === D.scrollingElement || sc === D.documentElement ? {top: 0} : sc.getBoundingClientRect();
    var y = sc.scrollTop + el.getBoundingClientRect().top - box.top - 78;
    sc.scrollTo({top: Math.max(0, y), behavior: smooth ? 'smooth' : 'auto'});
  }
  function show(i) {
    var all = cards();
    if (i >= all.length) { return false; }
    all.forEach(function(d, k) { if ((k === i) !== d.open) { var s = d.querySelector('summary'); if (s) s.click(); } });
    var t = all[i];                          // the cards above change height first; scroll after the layout settled, then correct once more
    setTimeout(function() { place(t, true); }, 380);
    setTimeout(function() { place(t, false); }, 1300);
    label(i, all.length);
    return true;
  }
  var all = cards(), cur = 0;
  all.forEach(function(d, k) { if (d.open) cur = k; });
  if (all.length && (cur >= all.length - 1 || !all[cur].open)) { cur = 0; show(0); } else { label(cur, all.length); }
  P.__apTimer = P.setInterval(function() {
    cur += 1;
    if (!show(cur)) { endPlay(); }
  }, secs * 1000);
})();
</script>"""


_SPEEDS = {"Very slow": 20, "Slow": 12, "Normal": 7, "Fast": 4, "Very fast": 2}


def preview_cards(r: dict, md: str, key: str, assets: dict[str, bytes], show_orig: bool) -> bool:
    """Page-by-page preview: a card per slide or page (rendered Markdown left, the original right) with a play button
    that opens them one after another. Returns False when the file has no pages, so the caller shows the plain preview."""
    name = r["filename"].lower()
    head, slides = preview.split_slides(md)
    word, pdf = "Slide", b""
    if slides:
        if r.get("_orig") and name.endswith(".pptx"):
            pdf = original_pdf(r, key)
    elif r.get("_orig") and name.endswith((".pdf", ".docx")):
        pdf = original_pdf(r, key)
        units = comparison(r, key, pdf).units if (pdf or name.endswith(".pdf")) else []
        if len(units) < 2:
            return False
        word, head = "Page", ""
        slides = [(u.number or i, "", u.markdown.strip()) for i, u in enumerate(units, 1)]
    else:
        return False
    low_word = word.lower()
    pics_on = bool(pdf) and st.toggle(f"Show the original {low_word} beside the text", value=True, key=f"slidepics_{key}")
    lk = f"prevlimit_{key}"
    ak = f"autoplay_{key}"
    playing = bool(st.session_state.get(ak))
    with st.container(key="autoplay"):
        c1, c2, c3 = st.columns([1.2, 2.2, 2.6], vertical_alignment="center")
        if playing:
            c1.button("⏸  Stop", key=f"apstop_{key}", use_container_width=True,
                      on_click=lambda: st.session_state.__setitem__(ak, False))
        else:
            def start():
                st.session_state[ak] = True
                st.session_state[lk] = len(slides)          # every card must be on the page to be shown in turn
            c1.button(f"▶  Play {low_word}s", key=f"apgo_{key}", type="primary", use_container_width=True, on_click=start)
        speed = c2.select_slider(f"Speed: time on each {low_word}", options=list(_SPEEDS), value="Normal", key=f"apspeed_{key}")
        secs = _SPEEDS[speed]
        c3.caption(f"Press Play: the {low_word}s open one after another and the page follows each one from its top. "
                   "Stop at any time; a speed change applies at once.")
    limit = st.session_state.get(lk, 12)
    shown = slides[:limit]
    pics = _page_pictures(pdf, [n for n, _, _ in shown], key) if pics_on else {}
    if head.strip():
        ui.render_markdown(head, assets, show_original=show_orig)
    with st.container(key="prevcards"):
        for idx, (n, title, body) in enumerate(shown):
            with st.expander(f"{word} {n}: {title}" if title else f"{word} {n}", expanded=idx == 0):
                if pics_on and pics.get(n):
                    left, right = st.columns(2, gap="medium")
                else:
                    left, right = st.container(), None
                with left:
                    if body:
                        ui.render_markdown(body, assets, show_original=show_orig)
                    else:
                        st.caption(f"This {low_word} has no text of its own.")
                if right is not None:
                    right.image(pics[n], use_container_width=True)
    with st.container(key="apfx"):
        components.html(_AUTOPLAY_JS % {"run": "true" if playing else "false", "secs": secs}, height=0)
    if len(slides) > limit:
        st.button(f"Show the next {min(12, len(slides) - limit)} {low_word}s ({len(slides) - limit} more)", key=f"prevmore_{key}",
                  use_container_width=True, on_click=lambda: st.session_state.__setitem__(lk, limit + 12))
    return True


def comparison(r: dict, key: str, pdf: bytes):
    """The word-by-word comparison of the Markdown with the original, made once per file and kept."""
    rk = f"cmp_{key}"
    if rk not in st.session_state:
        data, name = r.get("_orig"), r["filename"]
        pages = tuple(r["page_range"]) if r.get("page_range") else None
        with st.spinner("Reading the original file again"):
            if name.lower().endswith(".docx") and pdf:         # Word has no page numbers of its own: use the drawn pages
                st.session_state[rk] = compare.compare(pdf, "original.pdf", r["markdown"], None)
            else:
                st.session_state[rk] = compare.compare(data, name, r["markdown"], pages)
    return st.session_state[rk]


def compare_view(r: dict, key: str) -> None:
    """Markdown on the left, the original on the right, page by page in one scrolling area (like a PDF viewer)."""
    data, name = r.get("_orig"), r["filename"]
    if not data or not compare.supported(name):
        st.info("The side-by-side check is available for PDF, Word, PowerPoint, Excel, CSV and plain text files.")
        return
    low = name.lower()
    pdf = original_pdf(r, key)
    rep = comparison(r, key, pdf)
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
                '<span class="chip miss">red</span> in the original but not found in the Markdown (Text view of the original) &nbsp; '
                'Headings, picture descriptions and OCR text added by the converter are not marked.',
                unsafe_allow_html=True)
    if (r.get("stats") or {}).get("headers_footers_removed"):
        st.caption("Repeated page headers, footers and page numbers are removed on purpose, so they appear as not found.")

    def weak(u):
        return u.coverage < 0.98 and u.words > 0

    has_pics = bool(pdf) and all(u.number for u in units)
    o0, o1, o2 = st.columns([1.1, 1, 1.1], vertical_alignment="center")
    as_preview = o0.radio("Show the Markdown as", ["Text (marked)", "Preview"], horizontal=True,
                          key=f"cmpmd_{key}", help="Text marks the words that differ; Preview shows the Markdown "
                          "the way it looks once rendered (headings, lists, tables, pictures).") == "Preview"
    only = False
    if len(units) > 1 and any(weak(u) for u in units):
        only = o1.checkbox("Only the pages with differences", key=f"cmponly_{key}")
    as_picture = True
    if has_pics:
        as_picture = o2.radio("Show the original as", ["Page picture", "Text"], horizontal=True, key=f"cmpview_{key}") == "Page picture"
    shown = [i for i, u in enumerate(units) if (weak(u) or not only)] or list(range(len(units)))

    sk, jk, lk = f"cmpsel_{key}", f"cmpjump_{key}", f"cmplimit_{key}"
    if sk not in st.session_state or st.session_state[sk] not in shown:
        st.session_state[sk] = shown[0]

    def ask_jump():
        st.session_state[jk] = True

    def step(delta):
        pos = shown.index(st.session_state[sk]) + delta
        st.session_state[sk] = shown[max(0, min(len(shown) - 1, pos))]
        st.session_state[jk] = True

    n1, n2, n3 = st.columns([1, 4, 1], vertical_alignment="bottom")
    n1.button("◀ Previous", key=f"prev_{key}", on_click=step, args=(-1,), use_container_width=True)
    n3.button("Next ▶", key=f"next_{key}", on_click=step, args=(1,), use_container_width=True)

    def label(i):
        u = units[i]
        return f"{u.label} · {u.coverage * 100:.0f}% found" + ("  ⚠" if weak(u) else "")

    n2.selectbox("Go to", shown, format_func=label, key=sk, on_change=ask_jump)
    current = st.session_state[sk]
    pos = shown.index(current)
    limit = max(st.session_state.get(lk, PAGES_AT_A_TIME), pos + 10)
    st.session_state[lk] = limit
    visible = shown[:limit]

    pics = _page_pictures(pdf, [units[i].number for i in visible], key) if (has_pics and as_picture) else {}

    h1, h2 = st.columns(2, gap="medium")
    h1.markdown(f'<div class="pane-title">Markdown ({"preview" if as_preview else "extracted"})</div>', unsafe_allow_html=True)
    h2.markdown('<div class="pane-title">Original file</div>', unsafe_allow_html=True)
    with st.container(height=VIEW_HEIGHT, border=True, key="cmpscroll"):
        st.markdown(f'<div class="cmp-sticky">{len(shown)} {"page" if len(shown) == 1 else "pages"} · scroll to read</div>',
                    unsafe_allow_html=True)
        for i in visible:
            u = units[i]
            pct = "picture only" if u.words == 0 else f"{u.coverage * 100:.0f}% found"
            st.markdown(f'<div class="cmp-rowhead{" weak" if weak(u) else ""}"><b>{u.label}</b> · {pct}</div>', unsafe_allow_html=True)
            left, right = st.columns(2, gap="medium")
            with left:
                if as_preview and u.markdown.strip():
                    with st.container(key=f"cmprender_{key}_{i}"):
                        ui.render_markdown(u.markdown, r.get("_assets") or {})
                elif u.markdown_html.strip():
                    st.markdown(f'<div class="cmp-text">{u.markdown_html}</div>', unsafe_allow_html=True)
                else:
                    st.caption("No Markdown text belongs to this page. It may hold only a picture, or its text was "
                               "placed on a neighbouring page.")
            with right:
                if as_picture and pics.get(u.number):
                    st.image(pics[u.number], use_container_width=True)
                else:
                    st.markdown(f'<div class="cmp-text">{u.original_html}</div>', unsafe_allow_html=True)
    if len(shown) > limit:
        st.button(f"Load the next {min(PAGES_AT_A_TIME, len(shown) - limit)} pages ({len(shown) - limit} more)",
                  key=f"more_{key}", use_container_width=True,
                  on_click=lambda: st.session_state.__setitem__(lk, limit + PAGES_AT_A_TIME))
    if low.endswith((".pptx", ".docx")) and not pdf:
        st.caption("The page pictures need LibreOffice (sudo apt install libreoffice-impress libreoffice-writer). "
                   "The text of the original is shown instead.")

    target = units[current].label if st.session_state.pop(jk, False) else ""
    first = units[0]
    last = f"{units[-1].number}" if first.number else ""
    stamp = f"{key}-{len(visible)}-{as_picture}-{only}-{as_preview}"
    with st.container(key="cmpfx"):
        components.html(_SCROLL_JS % {"stamp": stamp, "label": json.dumps(target), "last": json.dumps(last)}, height=0)
    with st.expander(f"Words not found in the Markdown (whole file: {miss_total:,})"):
        st.write(", ".join(f"{w} ×{n}" if n > 1 else w for w, n in rep.missing) if rep.missing else "None.")
    with st.expander("Words only in the Markdown"):
        st.write(", ".join(f"{w} ×{n}" if n > 1 else w for w, n in rep.added) if rep.added else "None.")
