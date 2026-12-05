"""Write docs/EVALS.md and docs/packs/index.json from evals/results.json."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
R = json.loads((root / "evals" / "results.json").read_text("utf-8"))
rows = R["rows"]


def kb(n):
    return f"{n / 1000:.0f} KB"


def agg(lang):
    rs = [r for r in rows if r["lang"] == lang]
    ratio = sorted(r["mobile_html_bytes"] / r["pack_bytes"] for r in rs)
    return {
        "n": len(rs),
        "median_pack": sorted(r["pack_bytes"] for r in rs)[len(rs) // 2],
        "median_gzip": sorted(r["pack_gzip"] for r in rs)[len(rs) // 2],
        "median_page": sorted(r["mobile_html_bytes"] for r in rs)[len(rs) // 2],
        "median_ratio": ratio[len(ratio) // 2],
        "max_2g": max(r["seconds_2g"] for r in rs),
        "points": sum(r["key_points"] for r in rs), "verbatim": sum(r["verbatim"] for r in rs),
        "terms": sum(r["terms"] for r in rs), "no_terms": sum(1 for r in rs if r["terms"] == 0),
        "q": sum(r["questions"] for r in rs), "q_ok": sum(r["questions_pass_checks"] for r in rs),
        "cov": sum(r["sections_with_points"] for r in rs), "secs": sum(r["sections"] for r in rs),
    }


E, H = agg("en"), agg("hi")
L = ["# Evaluation", "",
     f"{len(rows)} Wikipedia articles on school topics, {E['n']} in English and {H['n']} in Hindi, listed in "
     "`evals/cases.json`. The article text is snapshotted in `evals/sources/` so the numbers can be reproduced with "
     "`litepack eval`. The packs it writes are in `docs/packs/`.", "",
     "The page size is the article's mobile Wikipedia HTML **without** images, scripts or styles, so the "
     "real saving is larger than shown. Times assume a 50 kbit/s 2G connection.", "",
     "| Measure | English | Hindi |", "|---|---:|---:|",
     f"| Median pack size (compressed) | {kb(E['median_pack'])} ({kb(E['median_gzip'])}) | {kb(H['median_pack'])} ({kb(H['median_gzip'])}) |",
     f"| Median mobile article HTML, no images | {kb(E['median_page'])} | {kb(H['median_page'])} |",
     f"| Median times smaller (page HTML / pack, both uncompressed) | {E['median_ratio']:.0f}x | {H['median_ratio']:.0f}x |",
     f"| Slowest pack on 2G | {E['max_2g']:.0f} s | {H['max_2g']:.0f} s |",
     f"| Key points that are exact source sentences | {E['verbatim']}/{E['points']} | {H['verbatim']}/{H['points']} |",
     f"| Sections with at least one key point | {E['cov']}/{E['secs']} | {H['cov']}/{H['secs']} |",
     f"| Glossary terms found | {E['terms']} | {H['terms']} |",
     f"| Articles with no glossary terms | {E['no_terms']} | {H['no_terms']} |",
     f"| Questions passing the automatic checks | {E['q_ok']}/{E['q']} | {H['q_ok']}/{H['q']} |", "",
     "The automatic checks are: exactly one blank, the answer not visible elsewhere in the prompt, and the answer "
     "among the options. They show that a question is well formed, not that it is a good question.", "",
     "## Honest notes", "",
     "- **Hindi is weaker.** The glossary relies on definition patterns (\"X एक ... है\", \"... को X कहते हैं\", "
     "\"X (English name)\"). Hindi Wikipedia articles are shorter and phrase definitions in more ways, so fewer terms and "
     "questions are found. Some Hindi packs have no self-test at all.",
     "- Key points are chosen by word overlap, not understanding. In long, list-like sections the picked sentences can "
     "read as disconnected facts.",
     "- English glossary terms are sometimes too broad (\"Leaves\", \"Oxygen\") because the article defines them "
     "in passing.",
     "- The packs were read by hand on a 360 px wide screen (see the hand-check notes below). The checks are mine, not "
     "an independent reviewer's.", "",
     "## Per article", "",
     "| Article | Lang | Pack | Compressed | Page HTML | 2G | Points | Terms | Questions |",
     "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
for r in rows:
    L.append(f"| [{r['title']}](packs/{r['id']}.html) | {r['lang']} | {kb(r['pack_bytes'])} | {kb(r['pack_gzip'])} | "
             f"{kb(r['mobile_html_bytes'])} | {r['seconds_2g']:.0f} s | {r['key_points']} | {r['terms']} | {r['questions']} |")
notes = root / "evals" / "handcheck.md"
if notes.exists():
    L += ["", notes.read_text("utf-8").strip()]
(root / "docs" / "EVALS.md").write_text("\n".join(L) + "\n", "utf-8")
idx = [{"id": r["id"], "title": r["title"], "lang": r["lang"], "kb": round(r["pack_bytes"] / 1000),
        "gzip_kb": round(r["pack_gzip"] / 1000), "page_kb": round(r["mobile_html_bytes"] / 1000),
        "terms": r["terms"], "questions": r["questions"]} for r in rows]
(root / "docs" / "packs" / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1) + "\n", "utf-8")
print("ok")
