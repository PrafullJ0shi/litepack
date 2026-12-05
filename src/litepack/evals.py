"""Measure packs on a fixed set of Wikipedia articles: size, 2G time, coverage and question checks."""
from __future__ import annotations

import json
import time
from pathlib import Path

from .pack import build
from .quiz import BLANK
from .sources import drop_back_matter, from_text, mobile_page_bytes, wiki_text, wiki_url


def check(pack) -> dict:
    src_sents = {s for sec in pack.doc.sections for s in sec.sentences}
    pts = [p for s in pack.sections for p in s.points]
    q_ok = sum(1 for q in pack.questions
               if q.prompt.count(BLANK) == 1 and q.answer.lower() not in q.prompt.lower()
               and (not q.options or q.answer in q.options))
    return {
        "key_points": len(pts),
        "verbatim": sum(1 for p in pts if p in src_sents),
        "sections": len(pack.sections),
        "sections_with_points": sum(1 for s in pack.sections if s.points),
        "terms": len(pack.terms),
        "questions": len(pack.questions),
        "questions_pass_checks": q_ok,
    }


def run(cases_path: str, out: str | None, packs_dir: str = "docs/packs", sources_dir: str = "evals/sources") -> dict:
    cases = json.loads(Path(cases_path).read_text("utf-8"))
    Path(packs_dir).mkdir(parents=True, exist_ok=True)
    Path(sources_dir).mkdir(parents=True, exist_ok=True)
    rows = []
    for c in cases:
        snap = Path(sources_dir) / f"{c['id']}.txt"
        if snap.exists():                       # reuse the snapshot so results are reproducible
            canonical, text = snap.read_text("utf-8").split("\n", 1)
        else:
            text, canonical = wiki_text(c["title"], c["lang"])
            snap.write_text(canonical + "\n" + text, "utf-8")
            time.sleep(1)
        licence = "पाठ विकिपीडिया से, CC BY-SA 4.0" if c["lang"] == "hi" else "Text from Wikipedia, CC BY-SA 4.0"
        doc = from_text(drop_back_matter(text), canonical, source=wiki_url(canonical, c["lang"]), licence=licence)
        pack = build(doc)
        (Path(packs_dir) / f"{c['id']}.html").write_text(pack.html, "utf-8")
        page = c.get("mobile_bytes") or mobile_page_bytes(canonical, c["lang"])
        row = {"id": c["id"], "title": canonical, "lang": c["lang"], "source_chars": doc.chars,
               "pack_bytes": pack.size, "pack_gzip": pack.gzip_size, "full_text": pack.full_text,
               "mobile_html_bytes": page, "seconds_2g": round(pack.seconds_on_2g(), 1),
               "seconds_2g_uncompressed": round(pack.seconds_on_2g(False), 1)} | check(pack)
        c["mobile_bytes"] = page
        rows.append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)
    Path(cases_path).write_text(json.dumps(cases, indent=1, ensure_ascii=False) + "\n", "utf-8")
    res = {"cases": len(rows), "rows": rows}
    if out:
        Path(out).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", "utf-8")
    return res
