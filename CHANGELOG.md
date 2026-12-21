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
| v31 | Three new tools: a page or slide range before converting (`--pages`), a Select & save tab (sections with token counts, References unticked) and a Compare with original tab (side by side, missing and added words marked); a no-pictures download that keeps the descriptions; PowerPoint pictures are described even with images off; fix for a soft line break that glued two words; 22 new tests (167) |
| v32 | Select & save also works by typed page or slide numbers for PDF and PowerPoint (any document, not only papers); the suggested list stops before the References page and can be edited freely; 5 new tests (172) |
| v33 | Compare tab layout as asked: Markdown on the left, the original file as it looks on the right (page picture for PDF, slide picture for PowerPoint and chosen page for Word through LibreOffice), original text in a second tab; 1 new test (173) |
| v34 | Convert page: the progress bar, spinner, result banner and error messages now appear directly under the Convert button instead of at the bottom of the page |
| v35 | Side by side reworked: opens by itself (no button), tab moved to second place and tabs enlarged, Previous/Next buttons, only-pages-with-differences filter, equal-height panes (Markdown left, original right), colour key; page matching rewritten with word alignment so repeated words no longer leave pages empty; 1 new test (174) |
| v36 | Result page: the Convert page shows a summary card with an Open full view button; the full view (large section buttons) has its own page; every Dashboard history row has an Open button; results are kept on disk (`src/store.py`, switch in Advanced) and removed with the history; 5 new tests (179) |
| v37 | New look: cream, sage and deep-green theme for all pages (light and dim); Home page rebuilt after the supplied design (floating top bar, hero with file icons and window, feature strip, about, feature cards, steps with numbers card, manual with call-to-action card, wave footer); the supplied background images are used as compressed files in `app/assets/` (wide, tablet, phone and footer versions); tabs are now rounded buttons |
| v38 | Home hero is animated: icons drop in and float, the tilted window rises, the Markdown lines appear one by one, a light sweeps over the slide; the visual follows the mouse a little and the entrance replays when the hero scrolls back into view (small script through `st.components`); sections fade in on scroll; cards lift on hover; all buttons restyled (raised surface, gradient primary, lift and pressed states, round theme button); motion is off with the reduced-motion setting |
| v39 | Background art on the inner pages (Convert, Result, Dashboard, Guide, Documentation): the supplied artwork behind the top of the page and the dark wave at the end; hidden in Dim mode (dark footer only) and when printing |
| v40 | Footer wave fixed: the image was cut by a straight fade across the top of the dark part; it is now cropped higher so the whole curve shows, and scaled to the footer box |
| v41 | README brought up to date: new look in the features list, new Home pictures (light and Dim, rendered by `scripts/make_home_shots.py`, which replaces the outdated `make_home_dim.py`) |
| v42 | Interactive user guide as its own page (`/how-to-use`): choose a goal, follow numbered steps with screen mock-ups and a pulsing outline on the part to use, Previous/Next, button to open the real page; the old Guide is now *Options reference*; Home links to the tour; 3 new tests (182) |
| v43 | Side by side is one continuous scrolling area like a PDF viewer (a row per page with its number, Markdown left, original page right, bar *Page k of N*, Previous/Next/Go to kept and jumping to the page, 60 pages at a time, Word files drawn page by page through LibreOffice); the Convert page ends with a *View the converted file* button; the Result page opens files as browser-style tabs (close, open another from the history); guide and docs updated; 9 new tests (188) |
| v44 | New logo: a deep-green tile with a document and the Markdown mark (M and a down arrow); used in the top bar (turns slightly on hover), the Home footer and as the browser tab icon (`app/brand.py`, `app/assets/logo.png`) |
| v45 | PPTX slides made of loose shapes are read by geometry (`src/convert/pptx_layout.py`): boxes joined by arrows become a flow with the arrow direction and text on the arrow kept, columns read left then right, bold first lines become headings, labels and captions are marked, typed bullets become Markdown bullets, the slide-number placeholder is dropped. The *View the converted file* button is large, glowing and animated (pulse ring, shimmer, hop, nudging arrow; off with reduced motion). README lists the logo and new files |
| v46 | The *View the converted file* button leaves the Files card: a centred pill-shaped button under both columns, same animation |
| v47 | Side by side: a *Show the Markdown as* switch (Text with marked differences / rendered Preview per page). Result page restyled: check badge by the title, file card, number tiles with round icons, Summary and Download panels with dark-green title bars |
| v48 | Preview of a PowerPoint file is slide by slide: a card per slide (open and close with the arrow, serif title, accent edge), the rendered Markdown on the left and the original slide picture on the right (switch to hide it, 12 slides at a time). The *Choose what to look at* label is a dark tab on a soft panel |
| v49 | GitHub Actions workflow runs the tests on every push; update files (`apply_update_*.sh`, zips, `.update_*`) are ignored by git; `scripts/clean_update_files.sh` removes them; README badge and structure brought up to date |
| v50 | The *View the converted file* button moves up: right under the Files card, in the empty space beside the options, so it is seen as soon as the conversion ends |
| v51 | Result page subtitle reworded; the Download panel always offers `.md`, `.md` without pictures, `.md` + images (when there are pictures), plain text `.txt` and a summary-only `.md` |
| v52 | README Home pictures redrawn with the new logo; `scripts/make_home_shots.py` fixed (it broke when the logo module was added) |
| v53 | Root README rewritten in the order Home pictures, Summary, Features, Project Design, Problems solved, Results against markitdown, Setup, Usage, Failure cases, Limitations, Future work, Links; the old top picture (`preview.png`) and `scripts/make_preview.py` removed |
| v54 | Preview: *Play slides* button opens the slides one after another and scrolls to each, with a seconds-per-slide slider and Stop (nothing moves until the button is pressed). Result tabs: a visible tab rail, each tab with its own ✕, the open tab raised; round dots on the section buttons hidden in every Streamlit version |
| v55 | Page cards and the *Play* button also for PDF and Word files (they were only for PowerPoint); the tab rail is compact (tabs no longer stretch); Summary and Download panels no longer touch their title bars |
| v56 | Result subtitle shows *<file> extracted successfully*; *Open file* moved out of the tab strip; the Play bar is a green panel with a glossy, pulsing Play button and a red Stop; while playing, a floating arrow with the slide count shows on the side; README has a Tech stack section |

Versions v1 to v6 were delivered as separate files earlier; this list was written afterwards from the project history.
