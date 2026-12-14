# Changelog

Each update script (`apply_update_vNN.sh`) contains **everything** from the original project up to that version, so only the **latest** one needs to be run. The script records what was applied in `.update_log` (project folder) and prints it.

| Version | Content |
|---|---|
| v1 | Multi-page web app (Home, Convert, Dashboard, Guide), conversion history, equations / tables / diagrams kept, warm palette |
| v2 | Documentation restructured into 14 numbered documents with Mermaid diagrams; old chapters moved to `docs/deep_dive/` |
| v3 | Text inside pictures read with OCR (slides saved as images), model chip, soft light and Dim themes |
| v4 | Slide layout kept for figure and picture text (bullets, nesting); preview hides pictures that have text, optional original beside text |
| v5 | Type scale (16 / 36 / 30 px), wrapping top bar with in-page links, responsive CSS, upload checks and clearer errors on Convert |
| v6 | New landing layout on Home; chip shows the open-source AI model status; project activity in the footer |
| v7 | Documentation page in the app (sections, contents, search, previous / next, diagram pictures); document 15 Contributors and License |
| v8 | Page content centred on wide screens (it sat at the left edge) |
| v9 | Desktop window (Tkinter) with linked reading of slide and text; English and Bengali OCR (`auto`); slide-by-slide reading for PDF, PowerPoint, Word and images |
| v10 | Desktop documentation (features, install, user guide, limits, troubleshooting), `scripts/run_desktop.sh` launcher, diagram pictures refreshed |
| v11 | Top bar: theme switch no longer wraps, readable "Open the app" button; update message corrected |
| v12 | Top bar items on one line and no longer clipped; Dim mode: readable text on buttons, step circles, stat band and slide picture |
| v13 | Root README reorganised (contents, screenshots of the Home page in light and Dim, quick start, documentation index, current project structure and links) |
| v14 | Owner and Claude named as contributors (README, document 15, portfolio, LICENSE); repository address filled in everywhere |
| v15 | Short recruiter-style root README (template order, preview picture in the root folder); portfolio case study in PORTFOLIO.md and docs/16; `scripts/make_preview.py` |
| v16 | Page scales with the screen (16px at 1280px wide, up to 20px and a 74rem column on large screens); top bar no longer hidden under Streamlit's header; hero Markdown shows one line per bullet |
| v17 | Streamlit's own header, top line and `»` icon hidden; less space above the top bar and below it |
| v18 | Bengali test draws English and bullets with an English font and Bengali words with a Bengali font (it failed on machines whose Bengali font has no Latin letters) |
| v19 | README: project-specific preview picture with readable text, larger architecture diagram, top lines fixed; two OCR limits recorded |
| v20 | Page column follows the window width (94% of the screen) instead of a fixed 74rem cap |
| v21 | Top bar: own panel, bolder links, more space between links on wider screens, current page marked; hero: less empty space, two-line heading |
| v22 | Hero fills the first screen so the About section no longer shows at the bottom; Streamlit's top padding overridden |
| v23 | README shows a real screenshot of the new Home page and a Dim rendering (`scripts/make_home_dim.py`); nav links now share one font weight |
| v24 | Hero height reduced so the "Works with" strip is visible on the first screen and the About section stays below it (tested with the real page's extra top spacing) |
| v25 | Dashboard page crash fixed ("unexpected EOF while parsing" on a real Streamlit); test guards for the cause; test count 134 |
| v26 | Convert page redesigned as a two-column workspace (files and Convert button left, grouped options right, results with summary beside downloads); shared page header with accent bar on all pages |
| v27 | Output files are named `<original name>-readme-format.md`; small icons (up to 300 px) are skipped instead of using up the picture and OCR limits; repeated pictures are saved once; OCR noise filter (stray letters, Bengali fragments in English diagrams); a description line under each saved picture; 7 new tests (141) |
| v28 | Dashboard reorganised: one filter row, ten compact tiles in two rows, History table (wrapping file names, no sideways scroll, latest 15 or all) above the charts, charts last in a 2x2 grid |
| v29 | Smoother page switching: the model-status and GitHub checks run in a background thread (`src/bgcache.py`) instead of blocking the top bar and Home page; heavy modules are loaded once at app start; the old page is no longer faded while the next one loads; 4 new tests (145) |
| v30 | Documentation brought up to date: file name, picture rules and descriptions, background checks, new Convert and Dashboard layouts (README, docs 02, 04, 06, 08, 13, Guide page) |

Versions v1 to v6 were delivered as separate files earlier; this list was written afterwards from the project history.
