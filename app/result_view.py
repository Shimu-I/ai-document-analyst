"""One converted file as it is shown on the Convert page (summary card) and on the Result page (full view)."""
from __future__ import annotations

import streamlit as st

import result_tools
import ui
from src import sections, service

SECTIONS = {
    "📖  Preview": "The converted text as it will read, with pictures.",
    "↔️  Side by side": "The Markdown next to the original file, with the differences marked.",
    "✂️  Select & save": "Choose pages or sections and save only those.",
    "📝  Markdown": "The raw .md text, ready to copy.",
    "🗂  Outline": "The headings of the document.",
    "🖼  Images": "The pictures that were saved from the file.",
}


def summary_card(r: dict, key: str, inc: bool, on_open=None) -> None:
    """Title, numbers, summary, downloads and notes. ``on_open`` adds a big 'Open full view' button."""
    an, s = r["analysis"], r["stats"]
    assets = r.get("_assets") or {}
    with st.container(border=True):
        st.markdown(f"### {r['filename']}")
        st.markdown(f"**{an['one_line']}**" + (f" · *{an['title']}*" if an["title"] else ""))
        m = st.columns(5)
        m[0].metric("Words", f"{s['words']:,}")
        delta = None
        if s.get("source_tokens"):
            delta = f"{(s['estimated_tokens'] - s['source_tokens']) / s['source_tokens']:+.0%} vs raw file"
        m[1].metric("≈ Tokens", f"{s['estimated_tokens']:,}", delta=delta, delta_color="inverse",
                    help="Estimate: about 4 characters per token for English. Real counts differ by AI tool.")
        m[2].metric("Tables", s["tables"])
        m[3].metric("Figures · Equations", f"{s.get('figures', 0)} · {s.get('formulas', 0)}")
        m[4].metric("OCR confidence" if s.get("ocr_confidence") is not None else "Time",
                    f"{s['ocr_confidence']:.0f}%" if s.get("ocr_confidence") is not None
                    else ui.human_time(r.get("elapsed") or s["seconds"]))
        if s.get("image_tokens_est"):
            st.caption(f"Sending the image itself would cost roughly {s['image_tokens_est']:,} tokens "
                       "(width × height / 750). The text is only a good substitute when the picture is mostly text.")
        sumcol, actcol = st.columns([1.7, 1], gap="large")
        files = service.output_files(r, inc)
        md = "\n\n".join(text for _, text in files)
        with sumcol:
            st.markdown('<div class="sect">Summary</div>', unsafe_allow_html=True)
            st.write(an["summary"])
            for p in an.get("key_points") or []:
                st.write(f"- {p}")
            st.caption(f"Method: {an['method']} · type confidence: {an['confidence']}"
                       + (f" · cues: {', '.join(an['cues'])}" if an["cues"] else ""))
        with actcol:
            if on_open is not None:
                st.markdown('<div class="sect">Read it</div>', unsafe_allow_html=True)
                if st.button("📖 Open full view", key=f"open_{key}", type="primary", use_container_width=True,
                             help="Preview, side by side with the original, select and save, raw Markdown."):
                    on_open()
            st.markdown('<div class="sect">Download</div>', unsafe_allow_html=True)
            first = on_open is None
            if len(files) == 1:
                st.download_button("⬇️ Download .md", md, file_name=files[0][0], mime="text/markdown",
                                   key=f"dl_{key}", type="primary" if first else "secondary", use_container_width=True)
                if assets:
                    st.download_button("⬇️ .md without pictures (descriptions kept)", sections.strip_pictures(md),
                                       file_name=files[0][0].rsplit(".", 1)[0] + "-no-pictures.md", mime="text/markdown",
                                       key=f"dlnp_{key}", use_container_width=True)
                    st.download_button("⬇️ .md + images (.zip)", service.zip_results([r], inc),
                                       file_name=files[0][0].rsplit(".", 1)[0] + ".zip", mime="application/zip",
                                       key=f"dli_{key}", use_container_width=True)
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
