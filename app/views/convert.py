"""Convert: files and the Convert button on top, the options below, on one page. The finished files open on the Result page (one browser-style tab per file)."""
import os
import time

import streamlit as st

import result_tabs
import ui
from src import history, precheck, service, store
from src.convert import ACCEPTED

ui.page_title("Convert", "Add files, pick options, and download clean Markdown.", hero="icon_convert.webp")
health = service.health()


def log_ok(result, size, original, keep):
    """Record the run; keep the result on disk so it can be opened again. Never blocks a conversion."""
    try:
        rid = history.record_success(result, size)
        result["_id"] = rid
        if keep:
            store.save(rid, result, original)
    except Exception:
        pass


def log_error(name, message, size, seconds):
    try:
        history.record_error(name, message, size, seconds)
    except Exception:
        pass


# ------------------------------------------------------------------ workspace
# One page, top to bottom: the files and the Convert button, the result notice with the View button, then the options.
# The boxes are created in this order, but the options are filled first because the file checks depend on one of them.
files_box = st.container(border=True)
view_slot = st.container(key="viewbar")
st.markdown('<div class="pagehead sub"><h2>Options</h2><p>Choose how each file is converted.</p></div>', unsafe_allow_html=True)
col_a, col_b = st.columns(2, gap="large")
out_card = col_a.container(border=True, key="optcard_output")
adv_card = col_a.container(border=True, key="optcard_advanced")
part_card = col_b.container(border=True, key="optcard_part")
notes_card = col_b.container(border=True, key="optcard_notes")

with out_card:
    ui.card_title("image", "Output")
    keep_images = st.checkbox("Keep figures, diagrams and equations as images", value=True,
                              help="Saved as PNG files linked from the Markdown, with their text as alt text. "
                                   "Word equations also appear as LaTeX text.")
    pic_ocr = st.checkbox("Read text inside pictures (slides saved as images)", value=True,
                          help="Runs OCR on pictures in PowerPoint, Word and PDF files. Useful when slides are screenshots. Text appears as quoted lines under the picture. Slower for large decks.")
    include_summary = st.checkbox("Put the summary at the top of the .md file", value=False)
    page_markers = st.checkbox("Mark page breaks in PDFs", value=False)
    ui.card_deco("image")

with part_card:
    ui.card_title("part", "Part of the file")
    page_text = st.text_input("Pages or slides to convert", value="", placeholder="all, or for example 3-10",
                              help="PDF and PowerPoint only. Leave empty for the whole file. "
                                   "Use it to cut the last pages of a paper, such as the references.")
    st.markdown('<div class="sect">Save tokens</div>', unsafe_allow_html=True)
    compact = st.checkbox("Compact mode", value=True,
                          help="Tighter tables, no comments or empty values. Text and numbers are unchanged.")
    exact_json = st.checkbox("Keep JSON exact (minified)", value=False)
    max_tokens = st.number_input("Split into parts of about N tokens (0 = one file)", min_value=0,
                                 max_value=200000, value=0, step=1000)
    ui.card_deco("part")

with adv_card:
    ui.card_title("toggle", "Advanced")
    keep_headers = st.checkbox("Keep repeated headers and footers (PDF)", value=False)
    force_ocr = st.checkbox("Force OCR for PDFs", value=False, help="For PDFs whose text layer is garbled.")
    ocr_lang = st.text_input("OCR language", value=os.getenv("OCR_LANG", "auto"),
                             help="auto reads English, and Bengali too when its language pack is installed. Or type codes such as eng, ben, eng+ben.")
    keep_results = st.checkbox("Keep results so they can be opened again from the Dashboard", value=True,
                               help="Saves the converted text, pictures and a copy of the file in a folder on this computer. "
                                    "Clearing the history deletes them.")
    use_llm = st.checkbox("Use an AI model for the summary", value=False, disabled=not health["llm_configured"])
    ui.card_deco("toggle")

with notes_card:
    ui.card_title("info", "Notes")
    if health["llm_configured"]:
        st.write("An AI model is configured. Tick *Use an AI model for the summary* to let it write the summary.")
    else:
        st.write("No AI model configured; the free built-in summary is used.")
    st.write("Everything runs on this computer. Files are not uploaded anywhere.")
    ui.card_deco("info")

with files_box:
    st.subheader("Files")
    uploads = st.file_uploader("Drag files here or browse", accept_multiple_files=True,
                               type=[e.lstrip(".") for e in ACCEPTED], label_visibility="collapsed")
    st.caption(f"Up to {health['max_upload_mb']} MB per file. PDF, Word, Excel, PowerPoint, images, CSV, JSON, HTML, notebooks, code and more.")
    bad: set[str] = set()
    for up in uploads or []:
        issue = precheck.check_upload(up.name, up.size, health["max_upload_mb"], health["accepted_types"], pic_ocr)
        if issue and issue[0] == "error":
            bad.add(up.file_id if hasattr(up, "file_id") else up.name)
            st.error(issue[1])
        elif issue:
            st.warning(issue[1])
    good = [u for u in (uploads or []) if (u.file_id if hasattr(u, "file_id") else u.name) not in bad]
    if not uploads:
        st.info("Add files to begin. When the conversion is done, a button under Convert opens the files.")
    if good:
        label = f"⟳  Convert {len(good)} file(s)  →"
    else:
        label = "⟳  Convert  →"
    run = st.button(label, type="primary", disabled=not good, use_container_width=True)
    status_slot = st.container()          # progress, spinner, result banner and errors appear right under the button

# ------------------------------------------------------------------ run
pages = None
page_error = ""
try:
    pages = service.parse_pages(page_text)
except service.ServiceError as e:
    page_error = e.message
if run and page_error:
    with status_slot:
        st.error(f"Pages or slides: {page_error}")
if run and good and not page_error:
    st.session_state["run_id"] = st.session_state.get("run_id", 0) + 1       # new run: new keys for the tools
    results, errors = [], []
    with status_slot:
        bar = st.progress(0.0, text="Starting")
    t_all = time.perf_counter()
    for i, up in enumerate(good):
        bar.progress(i / len(good), text=f"Converting {up.name} ({i + 1} of {len(good)})")
        data = up.getvalue()
        t0 = time.perf_counter()
        spin = (f"Reading {up.name}. Pictures and scans are read with OCR, which can take a while."
                if pic_ocr else f"Reading {up.name}")
        try:
            with status_slot, st.spinner(spin):
                r = service.process(data, up.name, page_markers=page_markers, strip_repeated=not keep_headers,
                                    force_ocr=force_ocr, use_llm=True if use_llm else False, compact=compact,
                                    json_mode="minified" if exact_json else "readable",
                                    ocr_lang=ocr_lang.strip() or None, max_tokens=int(max_tokens) or None,
                                    assets=keep_images, ocr_pictures=pic_ocr, pages=pages)
            r["_orig"] = data                       # for the side-by-side check (a private key, never sent as JSON)
            results.append(r)
            log_ok(r, len(data), data, keep_results)
        except service.ServiceError as e:
            errors.append((up.name, e.message, precheck.advice(e.status, e.message)))
            log_error(up.name, e.message, len(data), time.perf_counter() - t0)
        except Exception as e:                    # anything unexpected must not stop the other files
            msg = f"unexpected problem: {type(e).__name__}: {e}"
            errors.append((up.name, msg, precheck.advice(500, msg)))
            log_error(up.name, msg, len(data), time.perf_counter() - t0)
    bar.empty()
    for i in range(len(st.session_state.get("results", []))):            # drop the cached work of the replaced results
        result_tabs.forget(st.session_state, f"vs{i}")
    st.session_state["tabs"] = [t for t in st.session_state.get("tabs", []) if isinstance(t, int)]
    st.session_state["results"], st.session_state["errors"] = results, errors
    st.session_state["include_summary"] = include_summary
    st.session_state["ran"] = (len(results), len(errors), time.perf_counter() - t_all)

# ------------------------------------------------------------------ results
def view_results(tokens):
    """Open the Result page with these files as tabs."""
    st.session_state["open_ids"] = tokens
    st.switch_page("views/viewer.py")


ran = st.session_state.get("ran")
results = st.session_state.get("results", [])
inc = st.session_state.get("include_summary", False)
with status_slot:
    if ran and ran[0]:
        st.success(f"Converted {ran[0]} file(s) in {ui.human_time(ran[2])}." + (f" {ran[1]} failed." if ran[1] else ""))
        saved = store.ids()
        tokens = [r.get("_id") if r.get("_id") in saved else f"s{i}" for i, r in enumerate(results)]
        one = len(tokens) == 1
        if len(results) > 1:
            st.download_button("⬇️ Download everything (.zip)", service.zip_results(results, inc),
                               file_name="markdown_files.zip", mime="application/zip", use_container_width=True)
    for name, msg, tip in st.session_state.get("errors", []):
        st.error(f"**{name}**: {msg}\n\n{tip}")

if ran and ran[0]:
    # the call to action sits right under the Files card (outside it), above the options
    with view_slot:
        if st.button("📖  View the converted file" if one else f"📖  View the {len(tokens)} converted files",
                     key="view_results", type="primary", use_container_width=True):
            view_results(tokens)
