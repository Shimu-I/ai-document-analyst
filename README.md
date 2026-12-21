# AI Document Analyst

> A free tool that runs on a personal computer and turns PDF, Office, image and data files into compact, well-structured Markdown for AI chats. It also reads text from slides saved as pictures (English and Bengali OCR).

<p align="center">
  <a href="https://github.com/Shimu-I/ai-document-analyst/actions/workflows/tests.yml"><img alt="Tests workflow status" src="https://github.com/Shimu-I/ai-document-analyst/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="194 tests" src="https://img.shields.io/badge/tests-194-brightgreen">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-blue">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-green">
</p>

<p align="center"><img src="docs/assets/ui_home.png" alt="Home page of the web app in the light theme: top bar, headline and the tilted slide-to-Markdown window" width="100%"></p>
<p align="center"><sub>Home page of the web app (light theme). Rendered from the page's own HTML and CSS by <code>scripts/make_home_shots.py</code>, with the entrance animation finished. A screenshot of the running app is still to be added.</sub></p>

<p align="center"><img src="docs/assets/ui_home_dim.png" alt="Home page in Dim mode" width="100%"></p>
<p align="center"><sub>The same page in Dim mode.</sub></p>

## Summary

AI chats limit and count tokens. Documents waste them on repeated page headers, JSON braces and padded tables, and slides saved as pictures cannot be copied as text. Asking a chatbot to convert a file spends output tokens and uploads the file to a third party.

This project converts the file locally instead. A converter chosen by file type rebuilds the structure (headings, columns, tables, diagrams, lists), a shared service adds a classification, a summary and a token estimate, and four interfaces sit on top: a Streamlit web app, a Tkinter desktop window, a command line and a FastAPI API.

- **Headline result:** estimated tokens for a generated 40-record JSON file fall from 1,416 (minified) to 716 (-49%). Samples are generated, so real documents will differ.
- **Category:** AI Engineering. **Status:** In progress.

## Key Features

- **Modern, animated interface:** cream, sage and deep-green look with a floating top bar, an animated hero (floating file icons, tilted window that follows the mouse), background art on every page, button-style navigation and a Dim mode.
- **Auto-play:** in the preview of a slide deck, PDF or Word file, a button opens the slides or pages one by one and scrolls along, with a speed slider and a stop button.
- **Page cards in the preview:** a deck, PDF or Word file previews as one card per slide or page, rendered Markdown beside the original.
- **Markdown as text or preview:** in the side-by-side check the left side switches between the marked text and the rendered Markdown.
- **Tabs and a page viewer:** converted files open as browser-style tabs; the side-by-side check scrolls through every page like a PDF viewer, Markdown left and the original page right.
- **New logo:** a deep-green tile with a document and the Markdown mark, used in the top bar, the Home footer and as the browser tab icon.
- **Diagram slides stay organised:** in PPTX, boxes joined by arrows become a flow (`**Client** → **API** → **Service**`), side-by-side columns are read left then right, bold lines become headings, and nothing is dropped.
- **Interactive guide:** a guided tour with step-by-step goals and small pictures of each screen, in its own page.
- **Many formats, one result:** PDF, DOCX, XLSX, PPTX, CSV, images, JSON, YAML, TOML, XML, HTML, notebooks and code.
- **Slides saved as pictures:** OCR text keeps bullets, nesting and headings; English and Bengali (`--lang auto`).
- **Pictures in decks, cleaned up:** icons up to 300 px are skipped, repeated pictures are saved once, OCR noise (stray letters, Bengali fragments in English diagrams) is dropped, and each saved picture gets a one-line description made from its pixels.
- **Choose what to save:** an optional page or slide range before converting, and a *Select & save* tab that lists the sections with token counts, by section or by page number typed freely (for any document, not only papers), so only the parts needed are saved; for a paper the References are left out of the suggestion.
- **Open any past result:** every conversion can be reopened from the Dashboard history on its own Result page, with large section buttons (Preview, Side by side, Select & save, Markdown, Outline, Images).
- **Check against the original:** a side-by-side view with the Markdown on the left and the original file as it looks on the right (page or slide picture), with missing and added words marked and a coverage figure, so a lost or changed word shows at once.
- **With or without pictures:** one conversion gives `name-readme-format.md` (pictures linked) and a no-pictures version that keeps every description.
- **Output named after the source:** `Scrum deck.pptx` becomes `Scrum deck-readme-format.md`, so the result never overwrites the source.
- **PDF layout recovery:** headings from font size, two-column reading order, tables, header and footer removal, OCR for scans.
- **Token tools:** compact mode, splitting by token budget, token estimate.
- **Four interfaces over one service layer:** Streamlit web app, Tkinter desktop window (slide beside its text, linked), CLI, FastAPI.
- **Summaries that cannot invent numbers:** extractive by default; an optional AI summary is rejected if it adds a number missing from the document.

## Project Design

<p align="center"><img src="docs/assets/architecture_simple.png" alt="Files go to a converter, then Markdown, analysis and the four interfaces" width="100%"></p>

A converter chosen by file type returns a shared `ConvertedDocument`. `src/analyze/` classifies and summarises it. `src/service.py` serves the web app, CLI and API identically, and `src/slides.py` feeds the desktop window. Detailed diagram: [docs/assets/01_architecture.png](docs/assets/01_architecture.png) and [docs/04](docs/04_system_architecture.md).

### Tech stack

| Layer | Technologies |
| ----- | ------------ |
| Language | Python 3.11+ |
| Document parsing | pdfplumber and pdfminer.six (PDF words, fonts, tables), pypdfium2 (page pictures), python-docx, openpyxl, python-pptx, BeautifulSoup, PyYAML |
| OCR | Tesseract through pytesseract, Pillow (English and Bengali) |
| Web app | Streamlit (multi-page), with custom HTML, CSS and small JavaScript snippets for the animated design |
| Desktop window | Tkinter |
| API and CLI | FastAPI with uvicorn, argparse |
| Optional AI summary | Ollama or any OpenAI-compatible endpoint, Anthropic API |
| Storage | SQLite (conversion history), plain files for saved results |
| Slide and page pictures | LibreOffice (optional, converts Word and PowerPoint to PDF) |
| Testing and CI | pytest and unittest, GitHub Actions, Docker |

### Structure

```text
ai-document-analyst/
├── src/            convert/ (pdf, office, pptx_layout, image, picture_ocr ...), analyze/, llm/, service.py, slides.py, cli.py
├── app/            streamlit_app.py, landing.py, ui.py, brand.py (logo), tour.py, result_tabs.py, views/, assets/, desktop.py
├── api/main.py     FastAPI
├── scripts/        evaluate_fidelity.py, corner_cases.py, make_home_shots.py, clean_update_files.sh, run_desktop.sh
├── tests/          194 tests
├── design-references/  local only (git-ignored): mock-ups, inspiration and original icon files
├── .github/        workflows/tests.yml (runs the tests on every push)
├── data/samples/   generated documents and expected content
├── docs/           16 numbered documents, portfolio case study, deep_dive/, assets/
└── PORTFOLIO.md, CHANGELOG.md, LICENSE
```

## Problems Faced and How They Were Solved

| Problem | What was done |
| ------- | ------------- |
| Plain text extraction loses headings, columns and tables | Parse word positions and font sizes: headings from relative text height, two-column reading order, tables from ruling lines, repeated headers and footers removed |
| Scanned pages and slides saved as pictures have no text | Tesseract OCR with English and Bengali, bullets and nesting rebuilt from box positions, OCR noise (stray letters, fragments) dropped |
| Decks drawn from loose boxes and arrows came out as a pile of one-word lines | Slide layout is read from shape positions: boxes joined by arrows become a flow, columns are read left then right, bold lines become headings (`src/convert/pptx_layout.py`) |
| A converter can silently drop or change a word | A side-by-side check against the original (page or slide picture on one side, Markdown on the other) marks missing and added words and gives a coverage figure |
| Repeated logos and tiny icons flood a deck with pictures | Icons up to 300 px are skipped, identical pictures are saved once, each saved picture gets a one-line description |
| An AI summary could invent numbers | Summaries are extractive by default; an optional AI summary is rejected when it adds a number that is not in the document |
| Long documents exceed a chat's limit | Compact mode, token estimate, splitting by token budget, and a *Select & save* tab to keep only chosen pages or sections |
| The interface looked plain and was hard to navigate | A cream, sage and deep-green design with button-style navigation, tabs for several files, an interactive guide and a Dim mode |

## Results & Improvement over markitdown

Method: the tool and Microsoft `markitdown` (baseline) convert generated sample files; the output is compared with known content in `data/samples/expected/`. Details: [docs/10](docs/10_testing_and_evaluation.md).

| Metric | Baseline (markitdown) | This project |
| ------ | --------------------- | ------------ |
| Reading order, 3 sample PDFs | 52% to 93% | 100% |
| Headings recovered, 3 sample PDFs | 0 of 22 | 22 of 22 |
| Word recall, scanned PDF | 0% (no OCR) | 99.1% |
| Estimated tokens, 40-record JSON | 1,416 (minified) | 716 |
| Automated checks | n/a | 194 tests and 49 corner cases pass |

Caveats: samples are small and generated, and the rules were tuned on them. Savings against a chatbot's own file reader were not measured.

## Installation & Setup

Prerequisites: Python 3.11+ and the Tesseract program.

```bash
git clone https://github.com/Shimu-I/ai-document-analyst.git
cd ai-document-analyst
sudo apt install -y python3 python3-venv tesseract-ocr     # macOS: brew install python tesseract
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Optional: `tesseract-ocr-ben` (Bengali), `python3-tk` (desktop window), `libreoffice-impress` (PowerPoint and Word read as slides). Docker: `docker compose up --build`. More: [docs/07](docs/07_installation_and_setup.md).

## Usage

```bash
streamlit run app/streamlit_app.py                    # web app at http://localhost:8501
bash scripts/run_desktop.sh                           # desktop window
python -m src.cli report.pdf --compact -o markdown/   # convert one file (writes report-readme-format.md)
python -m src.cli deck.pptx --pictures-ocr -o out/    # read text inside slide pictures
python -m src.cli scan.png --stdout --lang auto       # OCR to the terminal
uvicorn api.main:app                                  # API docs at http://localhost:8000/docs
```

Each run returns Markdown plus document type, summary, outline, token estimate and warnings. All flags: [docs/08](docs/08_user_guide.md).

## Reproduce Results

```bash
python -m unittest discover -s tests -t .      # expected: Ran 194 tests ... OK (skipped depends on installed programs)
python scripts/corner_cases.py                 # expected: 49 passed, 0 failed
python scripts/evaluate_fidelity.py            # fidelity table (markitdown column appears if it is installed)
```

No random components, so no seed. Tests take about 10 to 25 seconds on the build machine. The same checks run on GitHub for every push (`.github/workflows/tests.yml`, Python 3.11 and 3.12).

## Failure Cases

| Input | What goes wrong | Why |
| ----- | --------------- | --- |
| Scanned page with small print | Names and numbers can be misread | OCR confidence drops; doubtful words are reported |
| Sans-serif capital "I" (as in "AI") | Can be read as a lowercase "l" ("Al") | The two letters look the same in many fonts |
| Slide title only slightly larger than its bullets | Title can come out as a bullet, not a heading | Headings are chosen by relative text height |
| PDF table without ruling lines | Columns run together as plain text | No lines to detect cell borders |
| PDF equation | Saved as an image, not LaTeX | Equations are detected by fonts and symbols only |
| Word header, footnote, text box | Not included (a warning is shown) | Extra XML parts are not read yet |

## Limitations

- Evaluated on generated samples only; no real-document set and no real tokenizer.
- The desktop window and Bengali reading were checked mostly on generated input; real-machine runs may show small problems.
- Diagram reading follows horizontal rows of boxes; vertical flows are listed without arrows.
- Page and slide pictures of Word and PowerPoint files need LibreOffice.
- No login or rate limit: not for public exposure as it is.

## Future Work

- A real-document evaluation set and a real tokenizer for the token figures.
- A free hosted demo and screenshots of the running app.
- Borderless tables, vertical flow arrows, a password for the API.
- Full list: [docs/12](docs/12_future_improvements.md).

## Links, References and Credits

- **Documentation:** [all 16 documents](docs/README.md) · [portfolio case study](PORTFOLIO.md) · [changelog](CHANGELOG.md) · [references](docs/14_references_and_acknowledgements.md)
- **Baseline for comparison:** [markitdown](https://github.com/microsoft/markitdown) (Microsoft)
- **Tools used:** [Tesseract](https://github.com/tesseract-ocr/tesseract), [pdfplumber](https://github.com/jsvine/pdfplumber), [python-pptx](https://github.com/scanny/python-pptx), [Streamlit](https://streamlit.io), [FastAPI](https://fastapi.tiangolo.com)
- **Contributors:** **Shimu-I** ([@Shimu-I](https://github.com/Shimu-I)): project owner; idea, direction, review, testing on a real machine, publishing. **Claude** (AI assistant by Anthropic): wrote and tested code and documents under the owner's direction.

## License

MIT, see [LICENSE](LICENSE).
