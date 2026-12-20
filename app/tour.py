"""Content of the interactive user guide: tasks, their steps, and small mock-ups of the screens.

A mock-up is plain HTML (no blank lines, so Streamlit's Markdown renderer keeps it as HTML) with the part to use
outlined by a pulsing ring (``hl``) and a short label. Wording is impersonal, as everywhere in the app."""
from __future__ import annotations

CSS = """
<style>
.mk { position: relative; border: 1px solid var(--line); border-radius: 18px; background: var(--card); padding: 1.1rem 1.2rem; font-size: .93rem; color: var(--ink);
      box-shadow: 0 10px 26px var(--shadow); }
.mk .cap { font-size: .72rem; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); font-weight: 700; margin-bottom: .6rem; }
.mk .row { display: flex; align-items: center; gap: .6rem; flex-wrap: wrap; }
.mk .nav { display: flex; align-items: center; gap: 1rem; padding: .5rem .9rem; border: 1px solid var(--line); border-radius: 14px; background: rgba(255,251,238,.7); }
.mk .nav b { font-family: var(--serif); color: var(--concrete); margin-right: auto; }
.mk .nav span { color: var(--ink); }
.mk .btn { display: inline-block; padding: .45rem .95rem; border-radius: 10px; border: 1px solid var(--line); background: var(--card); font-weight: 600; color: var(--concrete); box-shadow: 0 2px 5px var(--shadow); }
.mk .btn.p { background: linear-gradient(180deg, #2E694B, #1F4A35); color: #FCF4DB; border-color: #1F4A35; }
.mk .drop { border: 1.5px dashed var(--steel); border-radius: 12px; padding: 1.1rem; text-align: center; background: var(--drop); }
.mk .chip2 { display: inline-block; padding: .15rem .65rem; border-radius: 999px; background: rgba(157,184,139,.32); color: var(--concrete); font-size: .82rem; margin: .15rem .2rem 0 0; }
.mk .chk { display: flex; align-items: center; gap: .55rem; padding: .22rem 0; }
.mk .chk i { width: 1.05rem; height: 1.05rem; border-radius: 4px; border: 1.5px solid var(--steel); display: inline-flex; align-items: center; justify-content: center; font-size: .7rem; font-style: normal; flex: none; }
.mk .chk.on i { background: var(--solid); border-color: var(--solid); color: #FCF4DB; }
.mk .inp { display: inline-block; min-width: 7rem; padding: .35rem .7rem; border: 1.5px solid var(--steel); border-radius: 9px; background: var(--card); font-family: ui-monospace, Menlo, Consolas, monospace; }
.mk .prog { height: .6rem; border-radius: 99px; background: var(--line); overflow: hidden; margin: .6rem 0; }
.mk .prog b { display: block; height: 100%; width: 12%; background: linear-gradient(90deg, #2E694B, #9DB88B); border-radius: 99px; animation: fillbar 3s ease-in-out infinite; }
.mk .ok { background: rgba(110,160,120,.2); border: 1px solid rgba(94,154,110,.4); border-radius: 10px; padding: .5rem .8rem; color: var(--concrete); font-weight: 600; }
.mk .met { display: grid; grid-template-columns: repeat(4, 1fr); gap: .5rem; margin: .6rem 0; }
.mk .met div { border: 1px solid var(--line); border-radius: 10px; padding: .35rem .6rem; background: rgba(255,251,238,.6); } .mk .met b { display: block; font-size: 1.1rem; color: var(--concrete); } .mk .met small { color: var(--muted); }
.mk table { width: 100%; border-collapse: collapse; font-size: .86rem; } .mk th { text-align: left; font-size: .7rem; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); padding: .3rem .4rem; border-bottom: 1px solid var(--line); }
.mk td { padding: .4rem; border-bottom: 1px solid var(--line); }
.mk .two { display: grid; grid-template-columns: 1fr 1fr; gap: .7rem; } .mk .pane { border: 1px solid var(--line); border-radius: 10px; padding: .6rem .8rem; background: rgba(255,251,238,.6); line-height: 1.6; }
.mk mark.miss { background: #F2B0B0; color: #3A1C1C; border-radius: 3px; padding: 0 3px; } .mk mark.add { background: #F5D98A; color: #3A2F12; border-radius: 3px; padding: 0 3px; }
.mk .pill { display: inline-block; padding: .4rem 1rem; border-radius: 999px; border: 1.5px solid var(--line); background: var(--card); font-weight: 600; margin: 0 .3rem .3rem 0; }
.mk .pill.on { background: var(--solid); border-color: var(--solid); color: #FCF4DB; }
.mk .bubble { border-radius: 14px; padding: .7rem .9rem; background: rgba(157,184,139,.28); margin-bottom: .5rem; max-width: 85%; } .mk .bubble.me { margin-left: auto; background: var(--solid); color: #FCF4DB; }
.hl { position: relative; outline: 3px solid #E8A33D; outline-offset: 3px; border-radius: 12px; animation: ring 1.6s ease-in-out infinite; }
.hl .tip { position: absolute; top: -1.75rem; right: 0; background: #E8A33D; color: #3A2A10; font-size: .72rem; font-weight: 700; padding: .12rem .5rem; border-radius: 6px; white-space: nowrap; outline: none; }
@keyframes ring { 0%, 100% { outline-color: rgba(232,163,61,.95); } 50% { outline-color: rgba(232,163,61,.25); } }
@keyframes fillbar { 0% { width: 8%; } 80%, 100% { width: 100%; } }
@keyframes mkin { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
.mk { animation: mkin .45s ease both; }
.stepno { display: inline-flex; width: 2.1rem; height: 2.1rem; border-radius: 50%; align-items: center; justify-content: center; background: var(--solid); color: var(--on-solid); font-weight: 700; margin-right: .6rem; }
.steptitle { font-family: var(--serif); font-size: 1.55rem; font-weight: 700; color: var(--concrete); margin: .2rem 0 .6rem; display: flex; align-items: center; }
.donecard { text-align: center; padding: 1.4rem; border-radius: 16px; background: rgba(157,184,139,.28); border: 1px solid var(--line); }
@media (prefers-reduced-motion: reduce) { .mk, .mk *, .hl { animation: none !important; } }
@media (max-width: 700px) { .mk .met { grid-template-columns: 1fr 1fr; } .mk .two { grid-template-columns: 1fr; } }
</style>
"""


def hl(inner: str, tip: str = "Here") -> str:
    return f'<span class="hl" style="display:inline-block">{inner}<span class="tip">{tip}</span></span>'


def _chk(label: str, on: bool = True, mark: bool = False) -> str:
    box = f'<div class="chk{" on" if on else ""}"><i>{"✓" if on else ""}</i>{label}</div>'
    return hl(box, "Here") if mark else box


def _nav(active: str = "") -> str:
    def item(name: str) -> str:
        return hl(f'<span class="btn p">{name}</span>', "Click") if name == active else f"<span>{name}</span>"
    return ('<div class="nav"><b>Document Analyst</b><span>Home</span><span>User guide</span>' + item("Dashboard") +
            item("Open the app") + '</div>')


def mock(kind: str, mark: str = "") -> str:
    """Small picture of a screen. ``mark`` names the part to outline."""
    m = lambda name: mark == name
    if kind == "nav":
        return '<div class="mk"><div class="cap">Top bar</div>' + _nav("Dashboard" if mark == "Dashboard" else "Open the app") + '</div>'
    if kind == "upload":
        drop = '<div class="drop">⬆ Drag files here, or <b>Browse files</b></div>'
        return ('<div class="mk"><div class="cap">Files</div>' + (hl(drop, "Drop files here") if m("drop") else drop) +
                '<div><span class="chip2">report.pdf · 1.2 MB</span><span class="chip2">slides.pptx · 8.4 MB</span></div></div>')
    if kind == "options":
        body = (_chk("Keep figures, diagrams and equations as images", mark=m("images")) + _chk("Read text inside pictures") +
                _chk("Put the summary at the top") + _chk("Compact mode", mark=m("compact")) + _chk("Keep JSON exact", on=False))
        return '<div class="mk"><div class="cap">Options</div>' + body + '</div>'
    if kind == "pages":
        field = '<span class="inp">3-10</span>'
        return ('<div class="mk"><div class="cap">Options</div><div class="row"><span>Pages or slides to convert</span>' +
                hl(field, "Type a range") + '</div><div style="color:var(--muted);margin-top:.6rem">Examples: 3-10 · 5 · 1,4,7-9 · empty = everything</div></div>')
    if kind == "split":
        return ('<div class="mk"><div class="cap">Options</div>' + _chk("Compact mode", mark=m("compact")) +
                '<div class="row" style="margin-top:.4rem"><span>Split into parts of about</span>' + hl('<span class="inp">6000</span>', "Optional") + '<span>tokens</span></div></div>')
    if kind == "convert":
        btn = '<span class="btn p" style="display:block;text-align:center">Convert</span>'
        return ('<div class="mk"><div class="cap">Files</div>' + (hl(btn, "Click") if m("button") else btn) +
                '<div class="prog"><b></b></div><div style="color:var(--muted)">Reading page 12 of 40 …</div></div>')
    if kind == "card":
        return ('<div class="mk"><div class="cap">Result</div><b style="font-family:var(--serif);font-size:1.15rem">report.pdf</b>'
                '<div class="met"><div><b>Report</b><small>type</small></div><div><b>38</b><small>pages</small></div><div><b>11,240</b><small>tokens</small></div><div><b>0</b><small>notes</small></div></div>'
                '<div class="row"><span class="btn p">⬇ Download .md</span><span class="btn">⬇ .md + images (.zip)</span></div></div>')
    if kind == "view":
        btn = '<span class="btn p" style="display:block;text-align:center">📖 View the converted file</span>'
        return ('<div class="mk"><div class="cap">Files</div><span class="btn p" style="display:block;text-align:center;opacity:.55">Convert</span>'
                '<div class="ok" style="margin:.6rem 0 1.9rem">Converted 2 file(s) in 14 s.</div>' + hl(btn, "Click") + '</div>')
    if kind == "tabs":
        tab = lambda n, on: f'<span style="display:inline-block;padding:.45rem 1.1rem;margin-right:.3rem;border:1px solid var(--line);border-bottom:none;border-radius:12px 12px 0 0;font-weight:600;background:{"var(--card)" if on else "var(--drop)"};{"border-top:3px solid var(--solid);color:var(--concrete)" if on else "color:var(--muted)"}">📄 {n}</span>'
        strip = tab("report.pdf", mark != "second") + tab("slides.pptx", mark == "second") + '<span class="btn" style="margin-left:.6rem;padding:.25rem .8rem">＋ Open file</span>'
        return '<div class="mk"><div class="cap">Result page</div><div style="border-bottom:2px solid var(--line)">' + (hl(strip, "One tab per file") if mark == "strip" else strip) + '</div><div style="margin-top:.7rem;color:var(--muted)">✕ Close this tab · ← Convert · History</div></div>'
    if kind == "downloads":
        a, b, c = '<span class="btn p">⬇ Download .md</span>', '<span class="btn">⬇ .md without pictures</span>', '<span class="btn">⬇ .md + images (.zip)</span>'
        pick = {"md": a, "nopic": b, "zip": c}
        parts = [hl(v, "Here") if m(k) else v for k, v in pick.items()]
        return '<div class="mk"><div class="cap">Downloads</div><div class="row">' + "".join(parts) + '</div></div>'
    if kind == "views":
        names = ["📖 Preview", "↔️ Side by side", "✂️ Select &amp; save", "📝 Markdown", "🗂 Outline", "🖼 Images"]
        out = ""
        for n in names:
            on = mark and mark in n
            pill = f'<span class="pill{" on" if on else ""}">{n}</span>'
            out += hl(pill, "Click") if on else pill
        return '<div class="mk"><div class="cap">Choose what to look at</div>' + out + '</div>'
    if kind == "select":
        rows = _chk("Page 1 · Introduction") + _chk("Page 2") + _chk("Page 3") + _chk("Pages 9–11 · References", on=False, mark=m("refs"))
        field = '<span class="inp">1-8</span>'
        return ('<div class="mk"><div class="cap">Select &amp; save</div>' + rows + '<div class="row" style="margin-top:.5rem"><span>or type numbers</span>' +
                (hl(field, "Editable") if m("typed") else field) + '<span class="btn p">Save selection</span></div></div>')
    if kind == "compare":
        left = '<div class="pane"><b>Markdown</b><br>Revenue grew by <mark class="miss">12 percent</mark> in the second quarter.</div>'
        right = '<div class="pane"><b>Original page</b><br>Revenue grew by 12 percent in the second quarter <mark class="add">(see note 4)</mark>.</div>'
        return ('<div class="mk"><div class="cap">Side by side</div><div class="row" style="margin-bottom:.6rem"><span class="btn">← Previous</span><span class="btn">Next →</span>'
                '<span class="chip2">Page 7 · 98% match</span></div><div class="two">' + left + right + '</div>'
                '<div style="margin-top:.6rem"><mark class="miss">red</mark> = in the original but missing in the Markdown · <mark class="add">yellow</mark> = only in the Markdown</div></div>')
    if kind == "history":
        op = '<span class="btn p" style="padding:.25rem .7rem">📖 Open</span>'
        return ('<div class="mk"><div class="cap">History</div><table><tr><th>When</th><th>File</th><th>Tokens</th><th>Result</th></tr>'
                '<tr><td>12 Dec 10:21</td><td>report.pdf</td><td>11,240</td><td>' + hl(op, "Click") + '</td></tr>'
                '<tr><td>11 Dec 16:02</td><td>notes.docx</td><td>2,310</td><td style="color:var(--muted)">not kept</td></tr></table></div>')
    if kind == "chat":
        return ('<div class="mk"><div class="cap">AI chat</div><div class="bubble me">Summarise the main findings below.<br><code># Report …</code> (the pasted Markdown)</div>'
                '<div class="bubble">The report finds three main results …</div></div>')
    return '<div class="mk"></div>'


# (title, points, mock kind, part to outline, page to open, label of that button)
Step = tuple[str, list[str], str, str, str, str]

TASKS: list[dict] = [
    {"id": "convert", "label": "📄  Convert a file", "blurb": "From a PDF, deck or scan to a Markdown file.", "steps": [
        ("Open the app", ["Use **Open the app** in the top bar. The Convert page opens."], "nav", "Open the app", "views/convert.py", "Go to Convert"),
        ("Add the files", ["Drag files into the box, or choose **Browse files**.", "Several files can be added at once. The size limit is shown under the box."], "upload", "drop", "views/convert.py", "Go to Convert"),
        ("Check the options", ["The defaults suit most documents: pictures kept, compact mode on, no splitting.",
                               "Keep figures as images is worth leaving on when charts or equations matter."], "options", "images", "views/convert.py", "Go to Convert"),
        ("Press Convert", ["Progress appears directly under the button, then a green message when the files are done."], "convert", "button", "views/convert.py", "Go to Convert"),
        ("View the files", ["A button appears right under the green message: **View the converted file**.", "It opens the Result page with one tab for each converted file."], "view", "", "views/convert.py", "Go to Convert"),
        ("Switch between files", ["Tabs work like in a browser: a click switches file, **✕ Close this tab** closes one, **＋ Open file** adds a file from the history."], "tabs", "strip", "views/viewer.py", "Open the Result page"),
        ("Read the result", ["The top shows the type, a short summary, the numbers and any notes about what could not be carried over.",
                             "Large buttons choose Preview, Side by side, Select & save, Markdown, Outline or Images."], "card", "", "views/viewer.py", "Open the Result page"),
        ("Download", ["**Download .md** is the text with pictures linked.", "**.md without pictures** keeps the descriptions but leaves the images out.",
                      "**.md + images (.zip)** adds the saved pictures."], "downloads", "md", "views/convert.py", "Go to Convert")]},
    {"id": "pages", "label": "✂️  Only some pages or slides", "blurb": "Leave out references, appendices or title slides.", "steps": [
        ("Option 1: before converting", ["On the Convert page, type a range in **Pages or slides to convert**, for example `3-10`.",
                                         "Only those pages are read, which also saves time."], "pages", "", "views/convert.py", "Go to Convert"),
        ("Option 2: after converting", ["Convert everything, then press **View the converted file**.", "Choose **Select & save**."], "views", "Select", "views/convert.py", "Go to Convert"),
        ("Pick the pages", ["Tick or untick pages, or type numbers such as `1-8, 12`.",
                            "For papers, the References part is off by default and can be switched on again."], "select", "refs", "views/viewer.py", "Open the Result page"),
        ("Save only the selection", ["**Save selection** downloads just the chosen parts as one Markdown file."], "select", "typed", "views/viewer.py", "Open the Result page")]},
    {"id": "check", "label": "↔️  Check against the original", "blurb": "Find anything that did not convert faithfully.", "steps": [
        ("Convert the file", ["Convert as usual, then press **View the converted file** under the button."], "view", "", "views/convert.py", "Go to Convert"),
        ("Choose Side by side", ["The comparison opens by itself when the original can be shown.", "It is one long scrolling area, like a PDF viewer: every page is a row with its number, Markdown on the left, the original page on the right."], "views", "Side", "views/viewer.py", "Open the Result page"),
        ("Read the marks", ["**Red** words are in the original but missing from the Markdown.", "**Yellow** words appear only in the Markdown.",
                            "**Previous**, **Next** and the **Go to** list jump to a page; *Only the pages with differences* hides the rest."], "compare", "", "views/viewer.py", "Open the Result page")]},
    {"id": "history", "label": "🕘  Open an earlier result", "blurb": "Read a past conversion again, even after a restart.", "steps": [
        ("Open the Dashboard", ["Choose **Dashboard** in the top bar."], "nav", "Dashboard", "views/dashboard.py", "Go to Dashboard"),
        ("Find the row", ["The History table lists every conversion. Rows with **📖 Open** were kept.", "*not kept* means the option to keep results was switched off for that run."], "history", "", "views/dashboard.py", "Go to Dashboard"),
        ("Use the Result page", ["The Result page opens with the same section buttons as right after converting."], "views", "Preview", "views/viewer.py", "Open the Result page")]},
    {"id": "chat", "label": "💬  Use it in an AI chat", "blurb": "Fewer tokens, better answers.", "steps": [
        ("Keep compact mode on", ["Compact mode removes padding and empty values."], "options", "compact", "views/convert.py", "Go to Convert"),
        ("Split long documents", ["Set a split size (3,000 to 8,000 tokens is common) and paste one part at a time."], "split", "compact", "views/convert.py", "Go to Convert"),
        ("Paste the Markdown", ["Paste the text into the chat instead of attaching the original file.", "Attach an image only when the picture itself matters. Alt text and LaTeX are already in the Markdown."], "chat", "", "views/convert.py", "Go to Convert")]},
]
