# litepack: design

## Problem
A student on a shared, low-end phone with a 2G or patchy connection, and often a small data pack, cannot easily study from a 40-page PDF or a long web chapter. The PDF is too heavy, it is hard to read on a small screen, and it gives no way to check what they have understood.

## User
A school or first-year college student who revises from notes or open textbook chapters on a cheap Android phone or a feature-phone browser (KaiOS, Opera Mini), in English or Hindi.

## What it does
`litepack build SOURCE -o pack.html` turns a text, Markdown or PDF file, or a Wikipedia article, into **one HTML file** that:
- is small: the target is under 60 KB and the hard limit 200 KB, gzip size reported;
- works offline and needs no JavaScript to read: contents, key points per section, a glossary, and a self-test whose answers sit in `<details>`;
- has an optional search box, tiny inline JavaScript that is skipped on browsers without it;
- handles Devanagari (Hindi) text as well as English.

Every key point is an exact sentence from the source, so nothing is invented. No model is used.

## How
1. **Read**: plain text, Markdown headings, PDF via `pypdf` (optional extra), and Wikipedia through its REST API (plain text plus section titles, CC BY-SA, credited in the pack).
2. **Split**: sections by headings, sentences by `.?!` and `।`, words with a Unicode-aware regex.
3. **Rank**: TF-IDF sentence centrality inside each section (cosine similarity to the section centroid), with a position prior, and the top *k* kept in source order.
4. **Glossary**: terms that are frequent here but rare in a general word list, each with the first sentence that defines it (patterns like "X is", "X are", "X refers to", and "X ... है").
5. **Self-test**: cloze questions made from key sentences that contain a glossary term, keeping only sentences where the blanked term appears once; the answer goes in `<details>`.
6. **Render**: one HTML file with inline CSS (system fonts only, so no font download), no images, a light/dark scheme, and a size report.

## Measuring it
`litepack eval` runs on a fixed set of Wikipedia articles (English and Hindi) and reports:
- pack size against the article's mobile HTML size, without images; images would only add to the saving;
- estimated download time at 2G speed (50 kbit/s);
- how many cloze questions pass the checks, and how many key points are verbatim (100% by construction, but tested);
- section coverage: the share of source sections with at least one key point.

Ten packs are also read through by hand, and the results are written in docs/EVALS.md with the failures.

## Web page
A static page on GitHub Pages: sample packs to open or download, and a builder that runs the same Python package in the browser with Pyodide (paste text and get a pack). Paper and ink palette, one accent `#2B40B0`, Source Serif 4 and IBM Plex Sans on the site (the packs themselves use system fonts), 1px rules, and ledger tables.

## Non-goals
Not a summariser that writes new text. Not a quiz bank with graded scores. No accounts, and no tracking.

## Prior work
The search ranking idea (BM25) comes from my earlier project asknotes (github.com/PrafullJ0shi/asknotes). No code is copied; litepack has its own small BM25 in JavaScript inside the pack.
