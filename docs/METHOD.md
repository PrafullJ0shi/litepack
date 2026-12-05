# Method

## Sentences and sections
Text is normalised (NFC), hyphenation across PDF lines is joined, and citation markers like `[12]` are removed.
Sections come from Markdown `#` or wiki `==` headings. Sentences end at `.`, `?`, `!` or `।` followed by a space
and a capital letter, a digit or a Devanagari letter. Common abbreviations ("e.g.", "i.e.", "Dr.") do not end a
sentence. Sentences with fewer than four words are dropped.

## Key points
Each sentence becomes a TF-IDF vector over content words (English and Hindi stop words removed). IDF is computed
over the whole document. A sentence's score is its cosine similarity to the sum of its section's vectors, multiplied by:
- 0.6 if it has fewer than 8 or more than 40 words;
- 1 + 0.3 / (1 + position), a small boost for the opening sentences;
- 0.7 if it starts with a word that refers back ("This", "These", "However", "यह", "इस").

Sentences that look like equations or tables are excluded (they contain `→ = ⇌ { } |`, or fewer than 80% letters and spaces).
The top *k* are kept, where *k* is 20% of the section's sentences, between 2 and 6 (1 for very short sections).
A sentence whose cosine similarity to one already chosen is above 0.6 is skipped. The kept sentences are shown in
their original order.

## Glossary
A sentence defines a term if it matches one of these patterns:
- English: `X is/are a|an|the ...`, `X refers to ...`, `X means ...`, `... called/known as X`, `X: ...`
- Hindi: `X एक ... है`, `X को ...`, `X (English name) ...`, `X, ... कहते हैं`, `... X कहते हैं/कहलाता है`

Terms that start with a pronoun or a stop word are rejected. A term is kept only if the document uses it at least
twice. Terms are ordered by how often they appear, at most 15.

## Self-test
For each term, the defining sentence or a key point that contains the term exactly once (as a whole word) becomes
the prompt, with the term replaced by a blank. Prompts are dropped if they are shorter than six words or if the
term still appears inside another word ("acids" for "Acid"). Options are three other glossary terms that do not
appear in the prompt, plus the answer, shuffled with a fixed seed so packs are reproducible.

## Size
The pack is one UTF-8 HTML file with inline CSS (about 1.5 KB) and an inline search script (about 1 KB). If it
passes the size limit (200 KB by default), the full section texts are removed and a note is printed. 2G time is the
compressed size at 50 kbit/s. The uncompressed time is printed too, for packs shared as files.
