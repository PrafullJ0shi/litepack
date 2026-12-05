"""Build a study pack from a document."""
from __future__ import annotations

import gzip
from dataclasses import dataclass, field

from .glossary import Term, find_terms
from .quiz import Question, make
from .rank import budget, idf_table, key_points
from .text import Doc

KBPS_2G = 50  # a usable 2G (EDGE) connection, kilobits per second
HARD_LIMIT = 200_000


@dataclass
class PackSection:
    title: str
    points: list[str]
    paragraphs: list[str]


@dataclass
class Pack:
    doc: Doc
    sections: list[PackSection]
    terms: list[Term]
    questions: list[Question]
    full_text: bool = True
    html: str = ""
    notes: list[str] = field(default_factory=list)

    @property
    def size(self) -> int:
        return len(self.html.encode("utf-8"))

    @property
    def gzip_size(self) -> int:
        return len(gzip.compress(self.html.encode("utf-8"), 9))

    def seconds_on_2g(self, compressed: bool = True) -> float:
        n = self.gzip_size if compressed else self.size
        return n * 8 / (KBPS_2G * 1000)


def build(doc: Doc, ratio: float = 0.2, max_points: int = 6, questions: int = 10,
          full_text: bool = True, limit: int = HARD_LIMIT) -> Pack:
    from .render import render  # local import keeps render optional for tests of the core

    if not doc.sections:
        raise ValueError("no readable sentences found in the source")
    idf = idf_table(doc)
    secs = []
    for s in doc.sections:
        k = budget(len(s.sentences), ratio, lo=1 if len(s.sentences) < 4 else 2, hi=max_points)
        paras = [p.strip() for p in s.text.split("\n\n") if p.strip()]
        secs.append(PackSection(s.title, key_points(s.sentences, idf, k), paras))
    terms = find_terms(doc)
    pts = [p for s in secs for p in s.points]
    qs = make(pts, terms, limit=questions)
    pack = Pack(doc, secs, terms, qs, full_text=full_text)
    pack.html = render(pack)
    if full_text and pack.size > limit:
        pack.full_text = False
        pack.html = render(pack)
        pack.notes.append(f"Full text left out to stay under {limit // 1000} KB; key points, glossary and self-test kept.")
    if pack.size > limit:
        pack.notes.append(f"Pack is {pack.size // 1000} KB, over the {limit // 1000} KB limit; split the source into smaller parts.")
    return pack
