<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img alt="litepack: one small offline study page from notes or Wikipedia" src="docs/assets/banner-light.png" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="pytest: 12 passed" src="https://img.shields.io/badge/pytest-12%20passed-2B40B0">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-2B40B0">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-none-2B40B0">
  <a href="docs/EVALS.md"><img alt="Evaluated on 16 articles" src="https://img.shields.io/badge/evaluated-16%20articles-2B40B0"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2B40B0"></a>
</p>

# litepack: small offline study pages from notes, a PDF or Wikipedia

**litepack** turns a chapter of notes, a PDF or a Wikipedia article into **one HTML file** that a student can keep on
a cheap phone and read offline. Each section gets its key points, and the pack adds a glossary and a self-test.
The 16 sample packs are 11 to 91 KB (3 to 21 KB compressed) and each loads in under 4 seconds on 2G, and needs no JavaScript to
read. It works in English and Hindi.

Every key point is an exact sentence from the source. No language model is used, so the pack cannot invent a fact.

**Try it:** [prafullj0shi.github.io/litepack](https://prafullj0shi.github.io/litepack/). Open a sample pack, or
paste your own notes and download the pack.

![The litepack page: sample packs with their sizes next to the article page size](docs/assets/page-samples.png)

<p>
  <img alt="A pack on a phone: key points of one section" src="docs/assets/pack-mobile-light.png" width="24%">
  <img alt="Self-test with options and a Show answer box" src="docs/assets/pack-self-test.png" width="24%">
  <img alt="A Hindi pack" src="docs/assets/pack-hindi.png" width="24%">
  <img alt="Dark theme" src="docs/assets/pack-mobile-dark.png" width="24%">
</p>

## Why

Many students revise on a shared, low-end phone with a small data pack and a patchy connection. A textbook PDF is
heavy and hard to read at that screen size, and a full web article with images can be a megabyte or more.
litepack keeps the words that matter, drops everything else, and adds a way to check yourself.

## What you get in a pack

- **Contents** and, for each section, **key points**: the sentences closest to what the section is about, in their original order.
- **Full text** of each section, folded away under a "Full text" link (dropped automatically if the pack would pass 200 KB).
- **Glossary**: terms the text defines ("X is a ...", "X: ...", "X एक ... है", "... को X कहते हैं") and uses at least twice.
- **Self-test**: fill-in-the-blank questions with four options, and the answer under "Show answer".
- **Search**: a tiny inline search box, shown only on browsers that run JavaScript.
- System fonts only, no images, light and dark themes, Hindi labels for Hindi text.

## Results

Measured on 16 Wikipedia articles on school topics (8 English, 8 Hindi) with `litepack eval`:

| Measure | English | Hindi |
|---|---:|---:|
| Median pack size (compressed) | 69 KB (19 KB) | 53 KB (10 KB) |
| Median mobile article HTML, no images | 696 KB | 248 KB |
| Median times smaller (page HTML / pack, both uncompressed) | 13x | 6x |
| Slowest pack on 2G | 3 s | 2 s |
| Key points that are exact source sentences | 487/487 | 188/188 |
| Sections with at least one key point | 201/201 | 79/79 |
| Glossary terms found | 102 | 34 |
| Articles with no glossary terms | 0 | 1 |
| Questions passing the automatic checks | 74/74 | 29/29 |

The Hindi glossary and self-test are noticeably weaker than the English ones; see the honest notes and the
per-article table in [docs/EVALS.md](docs/EVALS.md).

## Install (Windows, macOS, Linux)

Python 3.10 or newer. On Windows, in PowerShell:

```powershell
git clone https://github.com/PrafullJ0shi/litepack.git
cd litepack
py -m venv .venv
.venv\Scripts\activate
pip install -e .
# for PDF input as well:
pip install -e ".[pdf]"
```

On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`. The core has no dependencies.

## Use

```text
litepack build notes.md -o chapter3.html
litepack build chapter.pdf --title "Chapter 3: Acids and bases"
litepack build --wiki "Water cycle"
litepack build --wiki "प्रकाश संश्लेषण" --lang hi --no-full-text
litepack eval
```

Example:

```text
$ litepack build --wiki "Water cycle" -o water-cycle.html
water-cycle.html  Water cycle  (en)
  10 sections, 27 key points, 10 glossary terms, 10 questions, full text included
  size 31.6 KB, 9.5 KB compressed; about 2 s on 2G (50 kbit/s), about 5 s uncompressed
```

Options: `--points` (most key points per section, default 6), `--questions` (default 10), `--no-full-text`,
`--limit` (size limit in KB, default 200). Share the file however you like: WhatsApp, Bluetooth, a USB stick, or a
school website.

## How it works

1. **Read** text or Markdown (`#` headings become sections), a PDF through `pypdf`, or a Wikipedia article through
   its API, without the reference sections.
2. **Split** the text into sentences on `. ? !` and the Hindi danda `।`, keeping abbreviations such as "e.g." together.
3. **Rank** each section's sentences by TF-IDF similarity to the section as a whole. Short, very long, equation-like
   and dangling sentences ("This ...", "यह ...") are ranked lower, and near-duplicates are skipped.
4. **Glossary and questions** come from definition patterns. A question is kept only if the blanked term appears
   exactly once in the sentence and nowhere else in another form.
5. **Render** to one HTML file with inline CSS and a tiny BM25 search script.

Design notes: [DESIGN.md](DESIGN.md). Method and limits: [docs/METHOD.md](docs/METHOD.md).

## Tests

```powershell
pip install -e ".[dev]"
pytest -q
```

12 tests cover sentence splitting in English and Hindi, verbatim key points, the glossary patterns, question checks,
the size limit and output that works without JavaScript. A GitHub Actions workflow for Windows and Ubuntu is in [ci/](ci/).

## Limits

- Key points are picked statistically, not understood. In list-like sections they can read as unconnected facts.
- Hindi definitions take many forms; the glossary finds fewer terms in Hindi.
- PDF text extraction depends on the PDF. Scanned pages without a text layer give nothing.
- The packs are as accurate as the source. Wikipedia text is CC BY-SA and the pack says so.

## Project files

[CHANGELOG.md](CHANGELOG.md) · [docs/ROADMAP.md](docs/ROADMAP.md) · [docs/EVALS.md](docs/EVALS.md) · [DESIGN.md](DESIGN.md)

## Credits

Built by Prafull Joshi with AI-assisted coding. The idea of BM25 search over a student's own notes comes from my
earlier project [asknotes](https://github.com/PrafullJ0shi/asknotes); no code is shared. The sample packs use text
from Wikipedia under CC BY-SA 4.0. The web page runs Python in the browser with [Pyodide](https://pyodide.org).
Code under the MIT licence.
