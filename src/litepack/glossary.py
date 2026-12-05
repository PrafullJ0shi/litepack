"""Find defined terms and the sentence that defines each one."""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from .text import STOP, Doc, words

# English: "<term> is a/an/the ...", "<term> are ...", "<term> refers to / means / is defined as"
EN_DEF = re.compile(
    r"^(?:(?:The|A|An)\s+)?(?P<t>[A-Za-z][\w'’-]*(?:\s+[A-Za-z][\w'’-]*){0,3}?)"
    r"(?:\s*\([^)]{1,60}\))?,?\s+"
    r"(?:is|are|was|were)\s+(?:(?:a|an|the|any|one)\s+|defined\s+as\s+|called\s+)"
    r"|^(?:(?:The|A|An)\s+)?(?P<t2>[A-Za-z][\w'’-]*(?:\s+[A-Za-z][\w'’-]*){0,3}?)\s+(?:refers?\s+to|means)\s+")
# Hindi: "<term> एक ... है", "<term> को ... कहते हैं", "<term> ... कहलाता/कहलाती है"
HI_DEF = re.compile(r"^(?P<t>[\u0900-\u097F]+(?:\s+[\u0900-\u097F]+){0,2}?)\s+(?:\([^)]{1,60}\)\s+)?(?:एक|को)\s")
# "... in a process called carbon fixation", "... also known as the light reactions"
EN_CALLED = re.compile(r"\b(?:called|known\s+as|termed)\s+(?:the\s+|a\s+|an\s+)?(?P<t>[A-Za-z][\w-]*(?:\s+[A-Za-z][\w-]*){0,2})")
# "... को प्रकाश संश्लेषण कहते हैं", "... प्रकाश अभिक्रिया कहलाती है"
HI_CALLED = re.compile(r"(?P<t>(?:[\u0900-\u097F]+\s+){0,1}[\u0900-\u097F]+)\s+(?:कहते\s+हैं|कहलाता\s+है|कहलाती\s+है|कहलाते\s+हैं)")
# "जल चक्र (Water cycle) पृथ्वी पर ..." : a Hindi term followed by its English name
HI_PAREN = re.compile(r"^(?P<t>[\u0900-\u097F]+(?:\s+[\u0900-\u097F]+){0,2})\s*\((?:अंग्रेज़ी:\s*|अंग्रेजी:\s*)?[A-Za-z][^)]{0,60}\)")
# "मानसून या पावस, ... हवाओं को कहते हैं" : the term opens a sentence that ends by naming it
HI_OPEN_CALLED = re.compile(r"^(?P<t>[\u0900-\u097F]+(?:\s+[\u0900-\u097F]+)?)(?:\s+या\s+[^,]{1,30})?,.*\s(?:को\s+)?(?:कहते\s+हैं|कहा\s+जाता\s+है)")
BAD_START = {"it", "this", "that", "these", "those", "there", "he", "she", "they", "we", "you", "one", "which",
             "what", "such", "each", "here", "its", "all", "some", "most", "many", "another", "other", "both"}


@dataclass
class Term:
    term: str
    definition: str
    count: int


COLON_DEF = re.compile(r"^(?P<t>[^\W\d_][\w\u0900-\u097F' -]{1,38}?)\s*[:–—]\s+\S")


def _candidate(sentence: str) -> str | None:
    m = COLON_DEF.match(sentence)               # "Evaporation: the change of water into vapour"
    if m and len(m.group("t").split()) <= 4 and m.group("t").split()[0].lower() not in BAD_START:
        return m.group("t").strip()
    m = EN_DEF.match(sentence)
    if m:
        t = (m.group("t") or m.group("t2") or "").strip(" ,")
        first = t.split()[0].lower() if t else ""
        if not t or first in BAD_START or all(w.lower() in STOP for w in t.split()):
            return None
        return t
    for rx in (HI_PAREN, HI_OPEN_CALLED):
        m = rx.match(sentence)
        if m and m.group("t").split()[0] not in STOP:
            return m.group("t").strip()
    m = HI_DEF.match(sentence)
    if m:
        t = m.group("t").strip()
        if t.split()[0] in STOP or all(w in STOP for w in t.split()):
            return None
        return t
    return None


def _called(sentence: str, full: str) -> list[str]:
    """Terms introduced by "called X": keep the longest prefix of X that the text uses at least twice."""
    out = []
    for rx in (EN_CALLED, HI_CALLED):
        for m in rx.finditer(sentence):
            ws = m.group("t").split()
            if rx is HI_CALLED:
                cands = [" ".join(ws[i:]) for i in range(len(ws))]     # Hindi: the term ends at कहते
            else:
                cands = [" ".join(ws[:i]) for i in range(len(ws), 0, -1)]
            for c in cands:
                if c.split()[0].lower() in STOP or c.split()[-1].lower() in STOP:
                    continue
                if full.count(c.lower()) >= 2:
                    out.append(c)
                    break
    return out


def find_terms(doc: Doc, limit: int = 15, min_count: int = 2) -> list[Term]:
    text_words = Counter(words(" ".join(s.text for s in doc.sections)))
    full = " ".join(s.text for s in doc.sections).lower()
    seen: dict[str, Term] = {}
    for sec in doc.sections:
        for s in sec.sentences:
            found = [_candidate(s)] + _called(s, full)
            for t in found:
                if not t:
                    continue
                key = t.lower()
                if key in seen or len(t) > 40 or len(t) < 3:
                    continue
                tw = words(t)
                count = full.count(key) if len(tw) > 1 else text_words.get(key, 0)
                seen[key] = Term(term=t[0].upper() + t[1:] if t[0].islower() else t, definition=s, count=count)
    # a term that the page uses more than once is more useful to learn
    # a term used once is usually a phrase the pattern caught by accident ("Only known exception is ...")
    ranked = sorted((t for t in seen.values() if t.count >= min_count), key=lambda x: (-x.count, len(x.term)))
    return ranked[:limit]
