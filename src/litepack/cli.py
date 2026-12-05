"""litepack: turn notes, a PDF or a Wikipedia article into one small offline study page."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .pack import HARD_LIMIT, build
from .sources import from_file, from_wikipedia


def kb(n: int) -> str:
    return f"{n / 1000:.1f} KB"


def secs(x: float) -> str:
    return "under 1 s" if x < 1 else f"about {x:.0f} s"


def cmd_build(a) -> int:
    if a.wiki:
        doc = from_wikipedia(a.wiki, a.lang)
    elif a.source:
        doc = from_file(a.source, a.title or "")
    else:
        print("give a file or --wiki TITLE", file=sys.stderr)
        return 2
    try:
        pack = build(doc, max_points=a.points, questions=a.questions, full_text=not a.no_full_text,
                     limit=a.limit * 1000)
    except ValueError as e:
        print(f"litepack: {e}", file=sys.stderr)
        return 1
    out = Path(a.out or (Path(a.source).stem if a.source else doc.title.replace(" ", "_")) + ".html")
    out.write_text(pack.html, encoding="utf-8")
    pts = sum(len(s.points) for s in pack.sections)
    print(f"{out}  {doc.title}  ({doc.lang})")
    print(f"  {len(pack.sections)} sections, {pts} key points, {len(pack.terms)} glossary terms, "
          f"{len(pack.questions)} questions, full text {'included' if pack.full_text else 'left out'}")
    print(f"  size {kb(pack.size)}, {kb(pack.gzip_size)} compressed; {secs(pack.seconds_on_2g())} on 2G "
          f"(50 kbit/s), {secs(pack.seconds_on_2g(False))} uncompressed")
    for n in pack.notes:
        print(f"  note: {n}")
    return 0 if pack.size <= a.limit * 1000 else 1


def cmd_eval(a) -> int:
    from .evals import run
    run(a.cases, a.out)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="litepack", description=__doc__.split("\n")[0])
    p.add_argument("--version", action="version", version=f"litepack {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="make a study pack")
    b.add_argument("source", nargs="?", help="a .txt, .md or .pdf file")
    b.add_argument("--wiki", metavar="TITLE", help="use a Wikipedia article instead of a file")
    b.add_argument("--lang", default="en", help="Wikipedia language code (en, hi, ...); default en")
    b.add_argument("--title", help="pack title (default: first heading)")
    b.add_argument("-o", "--out", help="output .html file")
    b.add_argument("--points", type=int, default=6, help="most key points per section (default 6)")
    b.add_argument("--questions", type=int, default=10, help="most self-test questions (default 10)")
    b.add_argument("--no-full-text", action="store_true", help="key points, glossary and test only")
    b.add_argument("--limit", type=int, default=HARD_LIMIT // 1000, help="size limit in KB (default 200)")
    b.set_defaults(func=cmd_build)
    e = sub.add_parser("eval", help="measure packs on the article set in evals/cases.json")
    e.add_argument("--cases", default="evals/cases.json")
    e.add_argument("--out", default="evals/results.json")
    e.set_defaults(func=cmd_eval)
    return p


def main(argv: list[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return a.func(a)
    except LookupError as e:
        print(f"litepack: {e}", file=sys.stderr)
        return 1
    except OSError as e:  # includes network errors
        print(f"litepack: could not read the source: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
