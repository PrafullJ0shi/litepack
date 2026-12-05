"""Fill-in-the-blank questions from key sentences, with multiple-choice options from the glossary."""
from __future__ import annotations

import random
import re
from dataclasses import dataclass

from .glossary import Term

BLANK = "_____"


@dataclass
class Question:
    prompt: str
    answer: str
    options: list[str]
    source: str      # the original sentence


def _occurrences(term: str, sentence: str) -> list[re.Match]:
    return list(re.finditer(r"(?<![\w\u0900-\u097F])" + re.escape(term) + r"(?![\w\u0900-\u097F])", sentence, re.I))


def make(key_points: list[str], terms: list[Term], limit: int = 10, seed: int = 7) -> list[Question]:
    rng = random.Random(seed)
    names = [t.term for t in terms]
    out: list[Question] = []
    used_sentences: set[str] = set()
    for t in terms:
        for s in [t.definition] + key_points:
            if s in used_sentences:
                continue
            occ = _occurrences(t.term, s)
            if len(occ) != 1:           # blanking a term that appears twice gives the answer away
                continue
            m = occ[0]
            prompt = s[: m.start()] + BLANK + s[m.end():]
            if len(prompt.split()) < 6 or t.term.lower() in prompt.lower():
                continue                # "acids" left in the prompt would give "Acid" away
            others = [n for n in names if n.lower() != t.term.lower() and not _occurrences(n, prompt)]
            options = rng.sample(others, k=min(3, len(others))) + [t.term] if len(others) >= 2 else []
            rng.shuffle(options)
            out.append(Question(prompt=prompt, answer=t.term, options=options, source=s))
            used_sentences.add(s)
            break
        if len(out) >= limit:
            break
    return out
