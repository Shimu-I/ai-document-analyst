# 16 - Portfolio Case Study

**Local document-to-Markdown converter with OCR for slides saved as pictures**

**Headline Result:** Estimated tokens for a generated 40-record JSON file fell from 1,416 (minified) to 716 (-49%).
**Primary Category:** AI Engineering | **Secondary:** Software Engineering, Backend Development
**Nature:** Personal Project | **Status:** In Progress

## Tech Stack & Demo
- **Language:** Python 3.11+
- **ML / AI:** Tesseract OCR, pdfplumber; optional Ollama summaries
- **Data & Storage:** SQLite
- **Deployment & Tooling:** Streamlit, Tkinter, FastAPI, Docker, unittest/pytest
- **Demo:** [Home page picture](assets/ui_home.png)

## 01. Overview
Built a local Python tool converting PDF, Office, image and data files to compact Markdown for AI chats, cutting estimated tokens 49% on a sample.

## 02. Problem
Chat tools limit tokens, yet documents carry repeated headers, padded tables and picture-only slides. Chatbot conversion spends output tokens and uploads private files.

## 03. Solution
A converter chosen by file type rebuilds structure from word positions or OCR boxes. A shared service adds classification, summary and token estimates for a web app, desktop window, CLI and API.

## 04. My Contribution
- Defined features and directed development with an AI assistant (Claude), which wrote the code.
- Ran, reviewed and published the project from a personal machine.

## 05. Technical Decisions
- Chose Tesseract over cloud OCR because it is free, offline and private.
- Chose word-position parsing over plain text extraction to recover columns, headings and tables.
- Chose extractive summaries over AI-only because they cannot invent numbers.
- Chose one shared service over per-interface logic so outputs match.

## 06. Data & Evaluation
Generated sample files (PDF, Word, Excel, PowerPoint, scan) with expected content. Metrics: word recall, reading order, headings. Baseline: Microsoft markitdown. No train/test split; rules were tuned on these samples.

## 07. Results
| Metric | Baseline | Final |
| ------ | -------- | ----- |
| Reading order, 3 PDFs | 52–93% | 100% |
| Headings recovered | 0 of 22 | 22 of 22 |
| Scanned PDF word recall | 0% | 99.1% |

## 08. Challenges & Limitations
- OCR misread bullets as letters or dropped them; fixed by a misread list and bullet inference from line shape.
- Samples are generated, so real-document scores will be lower.

## 09. Links
- GitHub: https://github.com/Shimu-I/ai-document-analyst
- Documentation: [docs/README.md](README.md)

---
Previous: [15 Contributors and License](15_contributors_and_license.md) · Back to [index](README.md)
