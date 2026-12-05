"""Read a source: a text or Markdown file, a PDF (optional pypdf) or a Wikipedia article."""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

from .text import Doc, split_sections

UA = "litepack/0.1 (https://github.com/PrafullJ0shi/litepack)"
SKIP_SECTIONS = {
    "references", "see also", "external links", "notes", "further reading", "bibliography", "sources",
    "citations", "footnotes", "gallery",
    "सन्दर्भ", "संदर्भ", "इन्हें भी देखें", "बाहरी कड़ियाँ", "टिप्पणी", "टीका टिप्पणी", "सन्दर्भ ग्रन्थ",
}


def _get(url: str, timeout: float = 30.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def from_text(text: str, title: str = "", source: str = "", licence: str = "") -> Doc:
    doc = split_sections(text, title)
    doc.source, doc.licence = source, licence
    return doc


def from_file(path: str, title: str = "") -> Doc:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as e:  # keep the core free of dependencies
            raise SystemExit("PDF input needs pypdf: pip install \"litepack[pdf]\"") from e
        text = "\n\n".join((pg.extract_text() or "") for pg in PdfReader(str(p)).pages)
    else:
        text = p.read_text(encoding="utf-8", errors="replace")
    return from_text(text, title or "", source=p.name)


def wiki_url(title: str, lang: str = "en") -> str:
    return f"https://{lang}.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"


def wiki_text(title: str, lang: str = "en") -> tuple[str, str]:
    """Plain text with == headings == of an article, and its canonical title."""
    q = urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": 1, "redirects": 1,
                                "titles": title, "format": "json", "formatversion": 2})
    data = json.loads(_get(f"https://{lang}.wikipedia.org/w/api.php?{q}"))
    page = data["query"]["pages"][0]
    if page.get("missing") or not page.get("extract"):
        raise LookupError(f"no {lang}.wikipedia article named {title!r}")
    return page["extract"], page["title"]


def drop_back_matter(text: str) -> str:
    out, skip = [], False
    for line in text.split("\n"):
        m = re.match(r"^(={2,6})\s*([^=].*?)\s*\1\s*$", line.strip())
        if m:
            level, name = len(m.group(1)), m.group(2).strip().lower()
            if level == 2:
                skip = name in SKIP_SECTIONS
            elif name in SKIP_SECTIONS:
                skip = True
        if not skip:
            out.append(line)
    return "\n".join(out)


def from_wikipedia(title: str, lang: str = "en") -> Doc:
    text, canonical = wiki_text(title, lang)
    licence = "पाठ विकिपीडिया से, CC BY-SA 4.0" if lang == "hi" else "Text from Wikipedia, CC BY-SA 4.0"
    return from_text(drop_back_matter(text), canonical, source=wiki_url(canonical, lang), licence=licence)


def mobile_page_bytes(title: str, lang: str = "en") -> int:
    """Size of the article's mobile HTML, without images, scripts or styles: a floor for its real weight."""
    return len(_get(f"https://{lang}.m.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"))
