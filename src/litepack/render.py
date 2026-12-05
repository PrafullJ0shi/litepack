"""Render a pack as one HTML file: inline CSS, system fonts, no images, readable without JavaScript."""
from __future__ import annotations

import html
import re
import urllib.parse

LABELS = {
    "en": {"contents": "Contents", "points": "Key points", "glossary": "Glossary", "test": "Self-test",
           "answer": "Show answer", "full": "Full text of this section", "search": "Search this pack",
           "source": "Source", "made": "Made with litepack. Key points are exact sentences from the source.",
           "nores": "No match.", "q": "Question", "overview": "Overview"},
    "hi": {"contents": "विषय सूची", "points": "मुख्य बातें", "glossary": "शब्दावली", "test": "स्वयं जाँचें",
           "answer": "उत्तर देखें", "full": "इस भाग का पूरा पाठ", "search": "इस पैक में खोजें",
           "source": "स्रोत", "made": "litepack से बनाया गया। मुख्य बातें स्रोत के ही वाक्य हैं।",
           "nores": "कुछ नहीं मिला।", "q": "प्रश्न", "overview": "परिचय"},
}

CSS = """:root{--p:#F4F1EA;--i:#1B1B1F;--m:#5D5B56;--r:#D9D5CB;--a:#2B40B0}
@media(prefers-color-scheme:dark){:root{--p:#15161A;--i:#ECEAE4;--m:#A6A39C;--r:#2E3036;--a:#8A9BFF}}
html{background:var(--p);color:var(--i);font:17px/1.55 system-ui,-apple-system,"Segoe UI","Noto Sans","Noto Sans Devanagari",sans-serif}
body{max-width:40em;margin:0 auto;padding:12px 14px 40px}
h1,h2,h3{font-family:Georgia,"Noto Serif","Noto Serif Devanagari",serif;font-weight:600;line-height:1.25}
h1{font-size:1.6em;margin:.4em 0 .2em}h2{font-size:1.25em;margin:1.6em 0 .4em;padding-top:.6em;border-top:1px solid var(--r)}
h3{font-size:1.05em;margin:1.2em 0 .3em}a{color:var(--a)}small,.m{color:var(--m);font-size:.85em}
ul,ol{padding-left:1.2em}li{margin:.35em 0}dt{font-weight:600;margin-top:.6em}dd{margin:0 0 0 1em}
details{margin:.4em 0}summary{color:var(--a);cursor:pointer}
.q{border-bottom:1px solid var(--r);padding:.5em 0}.k{font-weight:600}
input{font:inherit;width:100%;box-sizing:border-box;padding:6px;border:1px solid var(--r);background:transparent;color:inherit}
mark{background:none;color:var(--a);font-weight:600}"""

# tiny BM25 search over list items and paragraphs; the pack reads fine if this never runs
JS = """(function(){var f=document.getElementById('sf');if(!f)return;f.hidden=false;
var N=[].slice.call(document.querySelectorAll('main ul li,main p,main dd')).filter(function(n){return !n.closest('.q,nav,form')&&!n.classList.contains('m')}),T=N.map(function(n){return t(n.textContent)}),df={},L=0;
function t(s){return s.toLowerCase().match(/[\\p{L}\\p{M}]+/gu)||[]}
T.forEach(function(w){L+=w.length;var u={};w.forEach(function(x){if(!u[x]){u[x]=1;df[x]=(df[x]||0)+1}})});L/=T.length||1;
var o=document.getElementById('sr'),i=document.getElementById('si');
i.oninput=function(){var q=t(i.value),r=[];o.innerHTML='';if(!q.length)return;
T.forEach(function(w,k){var s=0;q.forEach(function(x){var c=0;w.forEach(function(y){if(y.indexOf(x)===0)c++});
if(c){var id=Math.log(1+(T.length-(df[x]||0)+.5)/((df[x]||0)+.5));s+=id*c*2.2/(c+1.2*(.25+.75*w.length/L))}});if(s)r.push([s,k])});
r.sort(function(a,b){return b[0]-a[0]});if(!r.length){o.textContent=f.dataset.n;return}
r.slice(0,5).forEach(function(x){var n=N[x[1]],li=document.createElement('li'),a=document.createElement('a');
if(!n.id)n.id='n'+x[1];a.href='#'+n.id;a.textContent=n.textContent.slice(0,160);a.onclick=function(){var d=n.closest('details');if(d)d.open=true};
li.appendChild(a);o.appendChild(li)})}})();"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def slug(s: str, i: int) -> str:
    base = re.sub(r"[^\w\u0900-\u097F]+", "-", s.lower()).strip("-")[:40]
    return f"s{i}-{base}" if base else f"s{i}"


def render(pack) -> str:
    d = pack.doc
    lang = d.lang if d.lang in LABELS else "en"
    L = LABELS[lang]
    out = [f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>{esc(d.title)}</title><style>{CSS}</style></head><body><main>',
           f"<h1>{esc(d.title)}</h1>"]
    if d.source:
        src = f'<a href="{esc(d.source)}">{esc(urllib.parse.unquote(d.source))}</a>' if d.source.startswith("http") else esc(d.source)
        out.append(f'<p class="m">{L["source"]}: {src}{(". " + esc(d.licence)) if d.licence else ""}</p>')
    out.append(f'<form id="sf" hidden data-n="{esc(L["nores"])}" onsubmit="return false">'
               f'<label class="m" for="si">{L["search"]}</label><input id="si" type="search"><ol id="sr"></ol></form>')
    for s in pack.sections:
        if s.title == "Overview":
            s.title = L["overview"]
    ids = [slug(s.title, i) for i, s in enumerate(pack.sections)]
    toc = "".join(f'<li><a href="#{i}">{esc(s.title)}</a></li>' for i, s in zip(ids, pack.sections))
    extra = ""
    if pack.terms:
        extra += f'<li><a href="#glossary">{L["glossary"]}</a></li>'
    if pack.questions:
        extra += f'<li><a href="#test">{L["test"]}</a></li>'
    out.append(f'<nav><h2>{L["contents"]}</h2><ol>{toc}{extra}</ol></nav>')
    for sid, s in zip(ids, pack.sections):
        out.append(f'<h2 id="{sid}">{esc(s.title)}</h2>')
        if s.points:
            out.append("<ul>" + "".join(f"<li>{esc(p)}</li>" for p in s.points) + "</ul>")
        if pack.full_text and s.paragraphs and (len(s.paragraphs) > 1 or s.paragraphs[0] not in s.points):
            body = "".join(f"<p>{esc(' '.join(p.split()))}</p>" for p in s.paragraphs)
            out.append(f'<details><summary>{L["full"]}</summary>{body}</details>')
    if pack.terms:
        out.append(f'<h2 id="glossary">{L["glossary"]}</h2><dl>')
        out.extend(f"<dt>{esc(t.term)}</dt><dd>{esc(t.definition)}</dd>" for t in pack.terms)
        out.append("</dl>")
    if pack.questions:
        out.append(f'<h2 id="test">{L["test"]}</h2>')
        for n, q in enumerate(pack.questions, 1):
            opts = ""
            if q.options:
                opts = "<ol type=a>" + "".join(f"<li>{esc(o)}</li>" for o in q.options) + "</ol>"
            out.append(f'<div class="q"><p><span class="k">{n}.</span> {esc(q.prompt)}</p>{opts}'
                       f'<details><summary>{L["answer"]}</summary><p><mark>{esc(q.answer)}</mark></p></details></div>')
    out.append(f'<p class="m" style="margin-top:2em">{L["made"]}</p></main><script>{JS}</script></body></html>')
    return "".join(out)
