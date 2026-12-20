# 06 - Implementation Details

The important algorithms, with the numbers used in the code and the reasons behind them. File names point to where each idea lives. Constants can change; the code is the final source.

## 1. Token estimate (`src/convert/base.py`)

```python
def estimate_tokens(text):
    ascii_chars = sum(1 for c in text if ord(c) < 128)
    other = len(text) - ascii_chars
    return max(1, round(ascii_chars / 4 + other / 1.5))
```

- English text averages about 4 characters per token, so ASCII characters are divided by 4.
- Bangla, Arabic and CJK text splits into many more tokens, so other characters are divided by 1.5.
- It is a **planning estimate**. A real tokenizer gives different numbers for each model.

## 2. PDF layout (`src/convert/pdf.py`)

A PDF stores *where each letter is drawn*, not paragraphs. The converter rebuilds structure from geometry.

```mermaid
flowchart LR
    w["words with x, y,<br/>font size"] --> r["rows"] --> c["columns"] --> k["row kinds"] --> j["paragraphs"] --> h["strip<br/>headers/footers"]
```

| Step | Rule | Reason |
|---|---|---|
| Rows | Two words are in the same row when their vertical centres differ by at most `0.55 x` the larger font size | Tolerates superscripts and slightly raised words |
| Spaces | A gap wider than `0.12 x` font size between words is a space | Joins letters that were drawn one by one |
| Columns | A vertical strip with almost no words, near the page middle, over enough rows, is a gutter. Left column is read first | Avoids mixing lines of two columns |
| Headings | Font size at least `body x 1.15 + 0.3`, up to 200 characters. Sizes are ranked to give `#`, `##`, `###`; short all-bold lines also count | Headings are bigger or bolder than body text |
| Lists | Lines starting with bullets or numbers; indent gives nesting | Keeps list structure |
| Code | Monospace font blocks become fenced code | Keeps spacing |
| Joining | Wrapped lines join into one paragraph; words split by a hyphen at a line end are rejoined; ligatures (ﬁ) and soft hyphens are cleaned | Reads as normal text |
| Headers and footers | Lines in the top or bottom 8% of the page whose text (digits ignored) repeats on at least half the pages, in documents of 3+ pages; bare page numbers in 2+ pages | Removes tokens that repeat on every page |
| Scanned pages | Fewer than 20 characters on a page: render at 250 dpi, run OCR | Pages without a text layer |
| Margin stamps | Vertical text such as an arXiv stamp moves to the end of the page with a note | Keeps it out of the middle of a paragraph |

**Tables.** First, ruled tables found by pdfplumber (using lines). Second, "rule-only" tables, where horizontal rules separate rows but vertical lines are missing. A table is placed in the text at its vertical position, and its words are removed from the text flow so nothing is duplicated.

## 3. Figures and display equations (`src/convert/pdf_special.py`)

Text extraction cannot rebuild a diagram or a typeset formula, so these regions are cropped from the rendered page and saved as PNG.

**Figures**

1. Raster images of at least 40 x 30 points that are not almost the whole page.
2. Vector drawings: lines, curves and rectangles outside tables are clustered (objects closer than 12 points join). A cluster with at least 6 objects is a figure.
3. Short labels just outside the box (axis names, tick numbers) are added. Captions starting with "Figure" or "Table" stay as text.
4. A region with more than 60 words is a background, not a figure, and stays text.

**Equations**

1. Each text row is cut into segments where the gap between words is more than 1.6 x font size. This keeps two columns apart.
2. A segment is a formula when **either** at least 25% of its characters are in a maths font (names such as `cmmi`, `cmsy`, `cmex`, `stix`, `cambria math`) **or** it has two or more maths symbols (∑ ∫ ≤ ≥ Greek letters), and in both cases it has little prose (fewer than 4 words of 4+ letters). A third rule accepts one symbol plus `=` or `<`, `>` in a short prose-free segment.
3. Nearby short segments with no long words (numerator, denominator, limits, "(1)") are added to the box, up to three passes.
4. The box is cropped at 170 dpi, scaled to at most 1600 pixels wide, saved. At most 80 images per document.

The words inside each region become the image's alt text, so a text-only chat still gets them.

## 4. Word equations (`src/convert/omml.py`)

Word stores an equation as a tree of `m:` elements. Each element has a LaTeX form:

| Word element | LaTeX |
|---|---|
| `m:f` fraction | `\frac{num}{den}` (`\binom` when there is no bar) |
| `m:sSup`, `m:sSub`, `m:sSubSup` | `x^{2}`, `x_{i}`, `x_{i}^{2}` |
| `m:rad` | `\sqrt{x}` or `\sqrt[n]{x}` |
| `m:nary` | `\sum_{a}^{b} ...`, `\int ...` |
| `m:d` | `\left( ... \right)` |
| `m:m` matrix | `\begin{matrix} ... \end{matrix}` |
| Greek letters and operators | mapped by a table (`α` to `\alpha`) |
| Unknown element | the text of its children, so nothing is lost |

Inline equations become `$...$`, display equations `$$...$$`.

## 5. Image OCR (`src/convert/image.py`)

| Step | Detail | Reason |
|---|---|---|
| Orientation | EXIF rotation applied | Phone photos are often stored sideways |
| Transparency | Flatten onto white | A transparent PNG would turn black |
| Dark mode | If the mean grey level is below 110, invert | OCR expects dark text on light |
| Size | Enlarge below 1400 px, shrink above 5000 px | Tesseract works best around this range |
| Mode | Try page mode 3; if mean confidence is under 90 or few words, also try modes 6 and 4 and keep the best | Different layouts suit different modes |
| Layout | Words grouped into lines; a line is joined to the previous one only when it reaches the right edge (88% of the widest line) and does not look like a label | Prevents merging separate lines |
| Headings | Line height at least 1.45 x body height and 12 words or fewer | Larger text is a heading |
| Confidence | Mean word confidence; a note names words below 60 | Tells where to check |
| Frames | At most 20 frames of a GIF or TIFF | Keeps time bounded |

### 5a. Pictures inside decks and documents (`src/convert/assets.py`, `picture_ocr.py`, `office.py`)

| Step | Rule | Why |
|---|---|---|
| Icon test | A picture no larger than 300 px on both sides is an icon (`is_icon`). It is neither saved nor read; the notes say "N small icon(s) were skipped" | A 256 px icon never holds readable text, and 79 of them in one deck used up the 80-picture and 60-OCR limits |
| Slide layout | `pptx_layout.py` groups the shapes of a slide by position: zones side by side, rows of filled boxes written as flows (arrowheads of the lines between them give →, ← or ↔; text on a line stays with it), short labels bold, captions italic, text boxes keep groups, bold headings and bullets | Decks drawn from loose boxes and lines would otherwise read as one-word paragraphs |
| Repeated pictures | PPTX pictures are matched by MD5 of their bytes; a repeat reuses the saved file and the same lines | A logo on every slide would otherwise be saved many times |
| OCR noise filter (`clean_words`) | Drop words at or below confidence 30, one-character words (except digits and a confident "a", "A", "I"), two-character words under 80, three-character words under 60, and words with under 60% letters. When at least 60% of the remaining words are Latin, drop Bengali words under 80 | Photos, jersey prints and diagram shapes were read as stray letters and Bengali fragments. Combining marks count as letters, so real Bengali words survive |
| Picture description (`describe_picture`) | One sentence from the pixels: kind (photo, screenshot with text, or flat-colour diagram, from the share of distinct colours), size, two main colours, slide number and title; the author's own alt text is added when present | Gives a text-only reader a hint about the picture. It cannot say what a diagram means |

The description is printed in italics under the image link: `*Picture description (made automatically from the pixels): ...*`. It is only added for pictures that are saved (images on).

### 5b. Choosing what to keep (`src/sections.py`, `service.parse_pages`)

- **Page range.** `pages=(first, last)` reaches `convert_pdf` and `convert_pptx`, which skip other pages or slides before any work (so OCR and tables on skipped pages cost nothing). Slide and page numbers stay the original numbers. Other formats ignore it and a note says so. `parse_pages("3-10")` accepts `3-10` or `5`.
- **Sections.** `split_sections()` cuts the Markdown at the shallowest heading level that occurs at least twice (headings inside code fences are ignored). Text before the first such heading is "Start of the document". Deeper headings stay inside their section. A section whose title is References, Bibliography, Works cited or Literature cited (with or without a number) starts unticked. `join()` glues the chosen sections; `assets_used()` finds the image files they link.
- **Pages after conversion.** `compare.align()` cuts the Markdown into the original's pages or slides (slides by their `## Slide N` heading, PDF pages by word overlap in reading order). `parse_page_list()` reads `1-5, 8` (also `;` and an en dash, and ignores numbers outside the file); `compress()` writes a list back. `first_reference_part()` finds the page with a References heading, and `references_start_page()` tells whether it opens the page; the suggested list stops before such a page and keeps a page where the references start lower down.
- **No-pictures variant.** `strip_pictures()` removes the `![...](assets/...)` lines only; description lines and quoted picture text stay. For PowerPoint, the description line is written even when images are off (`Picture (not saved) description`).

### 5c. Check against the original (`src/compare.py`)

| Step | Rule |
|---|---|
| Original text | Read again by a plain extractor: PDF pages (`pdfplumber`, same word spacing as the converter), PowerPoint slides (text boxes, tables, groups, notes), Word (paragraphs and table cells), Excel sheets, CSV and text. No OCR |
| Words | `[\w\u0980-\u09ff]+`, lower-cased. Counted as multisets |
| Missing / added | `original - markdown` and `markdown - original`. The converter's own lines (slide headings, picture links and descriptions, quoted OCR text, `<br>`, table rules) are left out of "added"; quoted notes and picture text still count as found |
| Split words | A word split by the extractor (`remain` + `ing`) or glued by it counts as equal to the whole word (`_reconcile`) |
| Original view | `as_pdf()` gives the PDF itself, or a LibreOffice export for PowerPoint and Word; `pdf_page_png()` draws one page. PowerPoint slide N is PDF page N; for Word the page is picked by the person |
| Matching parts | PowerPoint: by the `## Slide N` heading. PDF: the two word streams are lined up with `difflib.SequenceMatcher` and each block goes to the page that most of its matched words sit on (a block with no match stays on the previous page) Other files: one part |
| Output | Coverage (found / original words), missing and added word lists, and per page or slide HTML with `<mark class="miss">` (original) and `<mark class="add">` (Markdown) |

It finds lost or changed text. It cannot judge layout or reading order, and repeated headers and footers that are removed on purpose show up as missing (the page says so). Running it on the Scrum deck found a real converter fault (a soft line break gluing two words), now fixed.

### 5d. Keeping and reopening results (`src/store.py`, `app/views/viewer.py`)

`history.record_success()` returns the new record id. `store.save(id, result, original)` writes `result.json` (the result without private keys), the saved pictures and, up to 30 MB, a copy of the upload into `<history db stem>_results/<id>/`. `store.load(id)` rebuilds the result dict (with `_assets`, `_orig`, `_id`) so the same view code serves a fresh and an old result. `history.clear()` also calls `store.clear()`. The Convert page ends with a **View the converted file** button, which sets `st.session_state["open_ids"]` (the tokens of the run) and switches to `views/viewer.py` (URL `/result`). The Result page keeps the open files as a list of tokens (`app/result_tabs.py`: add, close, short names, forgetting the cached work of a closed file) and shows them as browser-style tabs (a styled `st.radio`, so only the active file is drawn). Loaded results are cached for a few files in the session. The side-by-side view (`result_tools.compare_view`) draws every page as a row inside one `st.container(height=...)`: the Markdown cut per page on the left, a JPEG of the original page on the right (`compare.pdf_pages_jpeg`, the PDF opened once, 60 pages at a time). Previous, Next and the Go to list set a flag that makes a zero-height script frame scroll the area to the page header and keep the sticky *Page k of N* bar up to date; without the script everything else still works. The Dashboard row button is a plain link to `/result?id=<id>` (first load of a session only; later changes of the *Conversion* list win over the query string). `app/result_view.py` holds the shared summary card and the section buttons (a styled `st.radio`, so only the chosen section is rendered).

### 5e. Home page look (`app/landing.py`)

The page is built from flat HTML strings. The hero is a full-width block pulled up behind the top bar (negative margin) so its background art starts at the top edge. Four compressed WebP files in `app/assets/` are embedded as data URIs (wide hero for desktop, tall hero below 1000 px, phone hero below 560 px, and the wave of the footer), so no extra files or network access are needed. All colours come from the tokens at the top of `app/ui.py`; Dim mode replaces the tokens and turns the art off.

Inner pages get the same art through `ui.page_art()` (hero image behind the top, absolutely positioned inside the page container) and `ui.page_foot()` (wave at the end), both called from `app/streamlit_app.py` for every page except Home.

Motion is plain CSS (keyframes for the entrance, the floating icons, the sweep over the slide and the line-by-line Markdown; `animation-timeline: view()` for fade-in on scroll in browsers that support it) and is disabled by `prefers-reduced-motion`. A tiny script in a zero-height `st.components.html` frame sets `--mx` and `--my` from the mouse position (parallax) and restarts the entrance when the hero returns to view; if the script cannot run, the page still works.

## 6. Data files (`src/convert/structured.py`)

- A list of at least 2 records is a table when the keys overlap by at least 50% and there are at most 30 columns. Each key is written once instead of once per record. This is where most tokens are saved.
- Everything else becomes `key: value` lines indented by depth, down to 12 levels; deeper content becomes compact inline JSON.
- Compact mode drops empty values and reports how many characters were removed.
- XML with entity declarations is refused (protects against entity-expansion attacks).
- Notebooks keep Markdown cells, code, and the first 40 lines of text output; embedded images are dropped.
- HTML: navigation, footers, scripts, styles and link addresses are removed.
- `json_mode="minified"` keeps exact JSON and only removes whitespace.

## 7. Compact mode and splitting (`src/convert/compact.py`)

Compact mode is idempotent (running it twice changes nothing) and never touches code blocks. It removes table padding and alignment rows, HTML comments, repeated spaces and extra blank lines.

Splitting by token budget:

```python
units = blocks of the document (very large blocks are cut further)
for unit in units:
    cost = estimate_tokens(unit) + 1
    overflow = current + cost > N and (current >= 0.25 * N or current + cost > 1.15 * N)
    new_section = unit starts with "#" and current > 0.6 * N
    if overflow or new_section:
        close the current part
```

- Parts break **before headings** once they are 60% full, so a section is not cut in the middle when avoidable.
- A part is never closed too early (25% rule), unless a single block would exceed 115%.
- Each part starts with `(part i of n)`, and a table that continues repeats its header row.
- The smallest allowed budget is 200 tokens.

## 8. Document type (`src/analyze/classify.py`)

- Formats decide first: JSON, YAML, TOML, XML, notebook, code and HTML have fixed labels; Excel and CSV are labelled financial, contact list or data by word counts.
- For text documents, each type has weighted regular-expression cues, for example `abstract` (3), `et al` (2), `related work` (2.5) for research papers; `hereinafter` (3), `whereas` (3) for contracts.
- Each cue counts at most **3 times**, so one repeated word cannot decide the result.
- Headings are added once more to the scored text.
- Best score below 4: "General document" with low confidence. Score at least 10 and at least 1.8 x the runner-up: high confidence. Otherwise medium or low.
- The matched cues are returned, so the decision can be inspected.

## 9. Summary (`src/analyze/summarize.py`)

Extractive method:

```python
sentences = split text; keep those with 6 to 70 words
score = sum(word frequency of its meaningful words) / (number of words ** 0.6)
score *= 1.35 if it is one of the first 3 sentences, 1.15 if among the next 5
keep the top 4 and print them in original order
```

- Dividing by `length ** 0.6` stops long sentences from winning only because they are long.
- Early sentences get a bonus because introductions summarise.
- Lists, tables, code and saved image links are removed before scoring.
- For Excel, CSV, data files, code, notebooks and slides, special summaries describe structure (rows, columns, keys, slides).

AI summary (optional):

1. The model sees the first 80% and last 20% of up to 12,000 characters.
2. It must answer in JSON.
3. **Safety check:** every number of 3 or more characters in the answer must appear in the document. Otherwise the answer is discarded, the extractive summary is kept and a note says so.

## 10. Service layer (`src/service.py`)

- One function, `process()`, validates the request, converts, classifies, summarises and returns a plain dictionary. The web app, CLI and API all call it.
- Image bytes travel under the private key `_assets`; `public()` removes it so the rest is JSON-safe.
- `output_files()` applies the token split; `zip_results()` builds the archive and adds `assets/` files once.
- `md_filename()` keeps the original name and adds `-readme-format`: `Scrum, Kanban & Scrumban.pptx` becomes `Scrum, Kanban & Scrumban-readme-format.md`. Parts are `<name>-readme-format_part1.md` and so on. Characters other than letters, digits, spaces and `. , & - ( ) [ ]` become `_`.
- The CLI never overwrites within one run: two inputs with the same stem become `report-readme-format.md` and `report-readme-format_txt.md`.

## 11. History (`src/history.py`)

- SQLite file `~/.ai_document_analyst/history.db` (or `HISTORY_DB`).
- One row per conversion: time, file name, format, type, size, pages, words, tokens, tables, figures, equations, notes count, seconds, success flag, error text.
- The history table stores numbers and names only, never document text. Converted text is kept separately by `src/store.py` (switchable) and removed with the history. A test checks that a secret sentence does not appear in the file.

## 11a. Slow status checks (`src/bgcache.py`)

The top bar chip (is the model running?) and the Home footer (last GitHub push) need the network. `BackgroundValue` runs such a check in a daemon thread and answers at once from the last result: the first call waits at most 0.4 s, then returns a placeholder; after the time-to-live (2 minutes for the model, 15 minutes for GitHub) the old value is served while a new one is fetched. A page therefore never waits for the network.

## 12. Design decisions

| Decision | Reason | Trade-off |
|---|---|---|
| Rules and geometry, not a trained model | Free, fast, explainable | Misses unusual layouts |
| Warnings instead of silent loss | Trust | More text in results |
| Extractive summary by default | Cannot invent facts | Less fluent than AI text |
| Equations in PDFs as images | Reliable and honest | Not LaTeX, not searchable except by alt text |
| Compact mode on by default in the web app only | Web users paste into chats | CLI and API stay exact by default |
| Extension decides the converter | Simple and predictable | A wrong extension gives an error |
| One shared service | No drift between interfaces | Interfaces cannot differ in behaviour |
| History stores only metadata | Privacy | No way to re-open past output |

---
Previous: [05 Internal Workflow](05_internal_workflow.md) · Next: [07 Installation and Setup](07_installation_and_setup.md)
