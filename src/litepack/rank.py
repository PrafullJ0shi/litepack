"""Pick the key sentences of a section: TF-IDF centrality with a small position prior."""
from __future__ import annotations

import math
import unicodedata
from collections import Counter

from .text import Doc, content_words


def idf_table(doc: Doc) -> dict[str, float]:
    sents = [set(content_words(s)) for sec in doc.sections for s in sec.sentences]
    n = len(sents) or 1
    df = Counter(w for s in sents for w in s)
    return {w: math.log((1 + n) / (1 + c)) + 1.0 for w, c in df.items()}


def _vec(sentence: str, idf: dict[str, float]) -> dict[str, float]:
    tf = Counter(content_words(sentence))
    return {w: c * idf.get(w, 1.0) for w, c in tf.items()}


def _cos(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(v * b.get(k, 0.0) for k, v in a.items())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


# sentences that lean on the one before them read badly on their own
DANGLING = ("this ", "these ", "those ", "it ", "they ", "such ", "however", "also ", "other ", "two other",
            "in addition", "yet ", "but ", "यह ", "ये ", "इस ", "इसके ", "इसमें ", "इन ", "वह ", "उस ")


def scores(sentences: list[str], idf: dict[str, float]) -> list[float]:
    vecs = [_vec(s, idf) for s in sentences]
    centroid: dict[str, float] = {}
    for v in vecs:
        for k, x in v.items():
            centroid[k] = centroid.get(k, 0.0) + x
    out = []
    for i, (s, v) in enumerate(zip(sentences, vecs)):
        n = len(s.split())
        length = 1.0 if 8 <= n <= 40 else 0.6          # very short or very long sentences read badly alone
        position = 1.0 + 0.3 / (1 + i)                  # opening sentences often state the topic
        alone = 0.7 if s.lower().startswith(DANGLING) else 1.0
        out.append(_cos(v, centroid) * length * position * alone)
    return out


def readable(sentence: str) -> bool:
    """Drop equations, tables and other text that makes no sense read aloud as a sentence."""
    if any(c in sentence for c in "→=⇌∑∫{}|"):
        return False
    letters = sum(1 for c in sentence if c.isalpha() or c.isspace() or unicodedata.category(c)[0] == "M")
    return letters / max(1, len(sentence)) > 0.8


def key_points(sentences: list[str], idf: dict[str, float], k: int) -> list[str]:
    """Top-k sentences, returned in their original order, without near-duplicates."""
    sentences = [s for s in sentences if readable(s)]
    if len(sentences) <= k:
        return list(sentences)
    sc = scores(sentences, idf)
    order = sorted(range(len(sentences)), key=lambda i: -sc[i])
    chosen: list[int] = []
    for i in order:
        v = _vec(sentences[i], idf)
        if any(_cos(v, _vec(sentences[j], idf)) > 0.6 for j in chosen):
            continue
        chosen.append(i)
        if len(chosen) == k:
            break
    return [sentences[i] for i in sorted(chosen)]


def budget(n_sentences: int, ratio: float = 0.2, lo: int = 2, hi: int = 6) -> int:
    return max(lo, min(hi, round(n_sentences * ratio)))
