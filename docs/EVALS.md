# Evaluation

16 Wikipedia articles on school topics, 8 in English and 8 in Hindi, listed in `evals/cases.json`. The article text is snapshotted in `evals/sources/` so the numbers can be reproduced with `litepack eval`. The packs it writes are in `docs/packs/`.

The page size is the article's mobile Wikipedia HTML **without** images, scripts or styles, so the real saving is larger than shown. Times assume a 50 kbit/s 2G connection.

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

The automatic checks are: exactly one blank, the answer not visible elsewhere in the prompt, and the answer among the options. They show that a question is well formed, not that it is a good question.

## Honest notes

- **Hindi is weaker.** The glossary relies on definition patterns ("X एक ... है", "... को X कहते हैं", "X (English name)"). Hindi Wikipedia articles are shorter and phrase definitions in more ways, so fewer terms and questions are found. Some Hindi packs have no self-test at all.
- Key points are chosen by word overlap, not understanding. In long, list-like sections the picked sentences can read as disconnected facts.
- English glossary terms are sometimes too broad ("Leaves", "Oxygen") because the article defines them in passing.
- The packs were read by hand on a 360 px wide screen (see the hand-check notes below). The checks are mine, not an independent reviewer's.

## Per article

| Article | Lang | Pack | Compressed | Page HTML | 2G | Points | Terms | Questions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [Photosynthesis](packs/photosynthesis-en.html) | en | 77 KB | 21 KB | 981 KB | 3 s | 70 | 15 | 10 |
| [Cell (biology)](packs/cell-en.html) | en | 69 KB | 18 KB | 1034 KB | 3 s | 89 | 15 | 10 |
| [Water cycle](packs/water-cycle-en.html) | en | 32 KB | 10 KB | 416 KB | 2 s | 27 | 10 | 10 |
| [Electricity](packs/electricity-en.html) | en | 65 KB | 19 KB | 696 KB | 3 s | 56 | 15 | 10 |
| [Acid](packs/acid-en.html) | en | 57 KB | 15 KB | 369 KB | 2 s | 62 | 15 | 10 |
| [Fraction](packs/fraction-en.html) | en | 70 KB | 19 KB | 690 KB | 3 s | 71 | 15 | 10 |
| [Monsoon](packs/monsoon-en.html) | en | 35 KB | 11 KB | 458 KB | 2 s | 35 | 5 | 4 |
| [Constitution of India](packs/constitution-of-india-en.html) | en | 73 KB | 20 KB | 1060 KB | 3 s | 77 | 12 | 10 |
| [प्रकाश-संश्लेषण](packs/photosynthesis-hi.html) | hi | 71 KB | 11 KB | 319 KB | 2 s | 35 | 5 | 5 |
| [कोशिका](packs/cell-hi.html) | hi | 60 KB | 11 KB | 248 KB | 2 s | 35 | 11 | 8 |
| [जल चक्र](packs/water-cycle-hi.html) | hi | 11 KB | 3 KB | 135 KB | 0 s | 5 | 0 | 0 |
| [विद्युत](packs/electricity-hi.html) | hi | 35 KB | 8 KB | 178 KB | 1 s | 9 | 2 | 1 |
| [अम्ल](packs/acid-hi.html) | hi | 33 KB | 7 KB | 188 KB | 1 s | 15 | 5 | 4 |
| [मानसून](packs/monsoon-hi.html) | hi | 27 KB | 6 KB | 209 KB | 1 s | 15 | 1 | 1 |
| [भारत का संविधान](packs/constitution-of-india-hi.html) | hi | 91 KB | 14 KB | 368 KB | 2 s | 43 | 2 | 2 |
| [सौर मण्डल](packs/solar-system-hi.html) | hi | 53 KB | 10 KB | 387 KB | 2 s | 31 | 8 | 8 |

## Hand-check notes

I read three packs on a 360 px wide screen (headless Chromium) on 5 Dec 2026.

- **Water cycle (en):** the key points in "Overall process" follow the cycle in order, and the source's
  own "Condensation: ..." definitions came through as key points and glossary entries. Before a fix, one key point
  began "Two other ways that water gets into the atmosphere...", which makes no sense on its own. Sentences
  that lean on the previous one ("This", "These", "Two other", "यह", "इस") are now ranked lower.
- **Cell (biology) (en):** the glossary is useful (nucleus, ribosomes, endoplasmic reticulum, mitosis). Some
  questions are definitional and easy; one ribosome question asks about a detail from a long sentence.
- **कोशिका (hi):** the key points read well and keep the English names in brackets as the source does. The
  glossary misses most organelles because the article names them in headings, not in definition sentences.

Not checked by hand: the other 13 packs.
