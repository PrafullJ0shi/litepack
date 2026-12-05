"""Split a document into sections, sentences and words (English and Devanagari)."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

WORD = re.compile(r"[^\W\d_](?:[\w\u0900-\u097F]|['’-][^\W\d_])*", re.UNICODE)
# sentence ends: . ? ! and the Devanagari danda, followed by space and a capital, a digit or any Devanagari letter
SENT_END = re.compile(r"(?<=[.?!।])[\"'”’)]*\s+(?=[\"'“‘(]?[A-Z0-9\u0900-\u097F])")
HEADING_MD = re.compile(r"^(#{1,4})\s+(.+?)\s*#*\s*$")
HEADING_WIKI = re.compile(r"^(={2,6})\s*([^=].*?)\s*\1\s*$")
ABBREV = re.compile(r"\b(e\.g|i\.e|etc|vs|Dr|Mr|Mrs|Ms|St|Fig|No|approx|ca)\.$", re.I)

STOP_EN = set("""a an the and or but if then than so of in on at to for from by with without as is are was were be been being
it its this that these those there here which who whom whose what when where why how not no nor can could may might must
shall should will would do does did done has have had having he she they them their his her we our you your i me my also
into over under about after before between during through such each other more most some any all both only own same very
one two first new used use using called known many much often usually however while because since until up down out off""".split())
STOP_HI = set("""का के की है हैं था थे थी और या में से को पर एक यह वह ये वे इस उस इन उन भी तो ही कि जो जब तक लिए होता होती
होते हो गया गई गए कर करता करती करते किया किए किसी कुछ सकता सकती सकते साथ बाद पहले द्वारा अपने अपनी अपना रूप प्रकार""".split())
STOP = STOP_EN | STOP_HI


@dataclass
class Section:
    title: str
    text: str
    sentences: list[str] = field(default_factory=list)


@dataclass
class Doc:
    title: str
    sections: list[Section]
    source: str = ""
    licence: str = ""
    lang: str = "en"

    @property
    def chars(self) -> int:
        return sum(len(s.text) for s in self.sections)


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)        # words hyphenated across PDF lines
    text = re.sub(r"\[\d+\]", "", text)                  # citation markers
    return text


def detect_lang(text: str) -> str:
    deva = sum(1 for c in text if "\u0900" <= c <= "\u097F")
    latin = sum(1 for c in text if c.isascii() and c.isalpha())
    return "hi" if deva > latin else "en"


def words(text: str) -> list[str]:
    return [w.lower() for w in WORD.findall(text)]


def content_words(text: str) -> list[str]:
    return [w for w in words(text) if w not in STOP and len(w) > 2]


def sentences(text: str) -> list[str]:
    out: list[str] = []
    for para in re.split(r"\n\s*\n", text):
        para = " ".join(line.strip() for line in para.splitlines() if line.strip())
        if not para:
            continue
        parts = SENT_END.split(para)
        buf = ""
        for p in parts:
            buf = f"{buf} {p}".strip() if buf else p.strip()
            if ABBREV.search(buf):       # "e.g." is not the end of a sentence
                continue
            out.append(buf)
            buf = ""
        if buf:
            out.append(buf)
    return [s for s in out if len(words(s)) >= 4]


def split_sections(text: str, title: str = "") -> Doc:
    """Sections from Markdown (#) or wiki (==) headings; one section if there are none."""
    text = clean(text)
    secs: list[Section] = []
    cur_title, buf, h1 = "", [], ""
    for line in text.split("\n"):
        m = HEADING_MD.match(line.strip()) or HEADING_WIKI.match(line.strip())
        if m:
            if m.group(1) == "#" and not h1:
                h1 = m.group(2).strip()
            if buf and "".join(buf).strip():
                secs.append(Section(cur_title, "\n".join(buf).strip()))
            cur_title, buf = m.group(2).strip(), []
        else:
            buf.append(line)
    if buf and "".join(buf).strip():
        secs.append(Section(cur_title, "\n".join(buf).strip()))
    title = title or h1
    if not title:
        if secs and not secs[0].title and secs[0].text.split("\n", 1)[0].strip():
            first = secs[0].text.split("\n", 1)[0].strip()
            title = first if len(first) < 90 else ""
        title = title or "Study pack"
    for s in secs:
        s.sentences = sentences(s.text)
        if not s.title or s.title == title:      # the H1 is the pack title, not a section name
            s.title = "Overview"
    secs = [s for s in secs if s.sentences]
    return Doc(title=title, sections=secs, lang=detect_lang(text))
