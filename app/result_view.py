"""One converted file as it is shown on the Convert page (summary card) and on the Result page (full view)."""
from __future__ import annotations

import streamlit as st

import result_tools
import ui
from src import compare, sections, service

SECTIONS = {
    "📖  Preview": "The converted text as it will read, with pictures.",
    "↔️  Side by side": "The Markdown next to the original file, with the differences marked.",
    "✂️  Select & save": "Choose pages or sections and save only those.",
    "📝  Markdown": "The raw .md text, ready to copy.",
    "🗂  Outline": "The headings of the document.",
    "🖼  Images": "The pictures that were saved from the file.",
}


_ICONS = {
    "doc": '<path d="M7 3h7l5 5v13H7z M14 3v5h5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M9.5 13h7M9.5 16.5h7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "words": '<rect x="4" y="4" width="16" height="16" rx="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 16l4-8 4 8M9.4 13.4h5.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "tokens": '<path d="M5 5h14v10H11l-4 4v-4H5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "tables": '<rect x="4" y="5" width="16" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M4 10h16M10 10v9" stroke="currentColor" stroke-width="1.8"/>',
    "figures": '<rect x="4" y="5" width="16" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="9" cy="10" r="1.6" fill="currentColor"/><path d="M5 17l5-4 3 2.5 3-3 3 3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "time": '<circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 7.5V12l3 2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "list": '<path d="M9 7h10M9 12h10M9 17h10" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="5" cy="7" r="1.3" fill="currentColor"/><circle cx="5" cy="12" r="1.3" fill="currentColor"/><circle cx="5" cy="17" r="1.3" fill="currentColor"/>',
    "down": '<path d="M12 4v10m0 0l-4-4m4 4l4-4M5 19h14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
}


def _svg(name: str, size: int = 22) -> str:
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" aria-hidden="true">{_ICONS[name]}</svg>'


def _esc(t) -> str:
    import html
    return html.escape(str(t))


def _bar(icon: str, title: str) -> str:
    return f'<div class="panelbar">{_svg(icon, 20)}<span>{_esc(title)}</span></div>'


def summary_card(r: dict, key: str, inc: bool, on_open=None) -> None:
    """Title, numbers, summary, downloads and notes. ``on_open`` adds a big 'Open full view' button."""
    an, s = r["analysis"], r["stats"]
    assets = r.get("_assets") or {}
    sub = _esc(an["one_line"]) + (f" · {_esc(an['title'])}" if an["title"] else "")
    st.markdown(f'<div class="filecard"><div class="fileicon">{_svg("doc", 34)}</div>'
                f'<div><div class="filename">{_esc(r["filename"])}</div><div class="filesub">{sub}</div></div></div>',
                unsafe_allow_html=True)
    delta = ""
    if s.get("source_tokens"):
        delta = f'<small>{(s["estimated_tokens"] - s["source_tokens"]) / s["source_tokens"]:+.0%} vs raw file</small>'
    last = ("OCR confidence", f"{s['ocr_confidence']:.0f}%") if s.get("ocr_confidence") is not None else (
        "Time", ui.human_time(r.get("elapsed") or s["seconds"]))
    tiles = [("words", "Words", f"{s['words']:,}", ""),
             ("tokens", "≈ Tokens", f"{s['estimated_tokens']:,}", delta),
             ("tables", "Tables", str(s["tables"]), ""),
             ("figures", "Figures · Equations", f"{s.get('figures', 0)} · {s.get('formulas', 0)}", ""),
             ("time", last[0], last[1], "")]
    st.markdown('<div class="stattiles">' + "".join(
        f'<div class="stattile"><span class="ico">{_svg(i)}</span><div><div class="lab">{l}</div>'
        f'<div class="val">{v}</div>{d}</div></div>' for i, l, v, d in tiles) + '</div>', unsafe_allow_html=True)
    if s.get("image_tokens_est"):
        st.caption(f"Sending the image itself would cost roughly {s['image_tokens_est']:,} tokens "
                   "(width × height / 750). The text is only a good substitute when the picture is mostly text.")
    sumcol, actcol = st.columns([1.7, 1], gap="large")
    files = service.output_files(r, inc)
    md = "\n\n".join(text for _, text in files)
    with sumcol:
        with st.container(key=f"sumpanel_{key}", border=False):
            st.markdown(_bar("list", "Summary"), unsafe_allow_html=True)
            st.write(an["summary"])
            for p in an.get("key_points") or []:
                st.write(f"- {p}")
            st.caption(f"Method: {an['method']} · type confidence: {an['confidence']}"
                       + (f" · cues: {', '.join(an['cues'])}" if an["cues"] else ""))
    with actcol:
        with st.container(key=f"dlpanel_{key}", border=False):
            st.markdown(_bar("down", "Download"), unsafe_allow_html=True)
            if on_open is not None:
                if st.button("📖 Open full view", key=f"open_{key}", type="primary", use_container_width=True):
                    on_open()
            first = on_open is None
            if len(files) == 1:
                st.download_button("⬇️ Download .md", md, file_name=files[0][0], mime="text/markdown",
                                   key=f"dl_{key}", type="primary" if first else "secondary", use_container_width=True)
                stem = files[0][0].rsplit(".", 1)[0]
                st.download_button("🖼️ .md without pictures (descriptions kept)", sections.strip_pictures(md),
                                   file_name=stem + "-no-pictures.md", mime="text/markdown",
                                   key=f"dlnp_{key}", use_container_width=True)
                if assets:
                    st.download_button("🗜️ .md + images (.zip)", service.zip_results([r], inc),
                                       file_name=stem + ".zip", mime="application/zip",
                                       key=f"dli_{key}", use_container_width=True)
                st.download_button("📝 Plain text (.txt, no Markdown symbols)", compare.md_plain(md, keep_expected=True),
                                   file_name=stem + ".txt", mime="text/plain", key=f"dltxt_{key}", use_container_width=True)
                summary = f"# {r['filename']}\n\n{an['summary']}\n\n" + "\n".join(f"- {p}" for p in an.get("key_points") or [])
                st.download_button("📋 Summary only (.md)", summary.strip() + "\n", file_name=stem + "-summary.md",
                                   mime="text/markdown", key=f"dlsum_{key}", use_container_width=True)
            else:
                st.info(f"Split into {len(files)} parts of about {r['max_tokens']:,} tokens each.")
                st.download_button(f"⬇️ {len(files)} parts (.zip)", service.zip_results([r], inc),
                                   file_name=files[0][0].rsplit("_part", 1)[0] + "_parts.zip", mime="application/zip",
                                   key=f"dlz_{key}", type="primary" if first else "secondary", use_container_width=True)
            if r["warnings"]:
                with st.expander(f"Notes ({len(r['warnings'])})"):
                    for w in r["warnings"]:
                        st.markdown(f"- {w}")


def full_view(r: dict, key: str, inc: bool) -> None:
    """The section buttons and the chosen section."""
    an = r["analysis"]
    assets = r.get("_assets") or {}
    files = service.output_files(r, inc)
    md = "\n\n".join(text for _, text in files)
    names = [n for n in SECTIONS if assets or "Images" not in n]
    with st.container(key="viewnav"):
        st.markdown('<div class="sect">Choose what to look at</div>', unsafe_allow_html=True)
        pick = st.radio("Section", names, horizontal=True, label_visibility="collapsed", key=f"sec_{key}")
        st.caption(SECTIONS[pick])
    label = pick.split("  ", 1)[1]
    if label == "Preview":
        has_pic_text = bool(assets) and "\n> " in md
        show_orig = (st.toggle("Show original pictures beside the text", key=f"orig_{key}",
                               help="Off: only the text read from pictures. On: each original next to its text.")
                     if has_pic_text else False)
        if not result_tools.preview_cards(r, md, key, assets, show_orig):
            ui.render_markdown(md, assets, show_original=show_orig)
        if len(md) > 200_000:
            st.caption("The preview shows the first 200,000 characters; the download holds everything.")
    elif label == "Side by side":
        result_tools.compare_view(r, key)
    elif label == "Select & save":
        result_tools.select_and_save(r, md, key, assets)
    elif label == "Markdown":
        st.code(md[:200_000], language="markdown")
    elif label == "Outline":
        st.code("\n".join(an["outline"]) or "(no headings found)", language=None)
    else:
        cols = st.columns(3)
        for n, (name, blob) in enumerate(sorted(assets.items())):
            cols[n % 3].image(blob, caption=name)
