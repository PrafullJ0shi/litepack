// Runs the litepack Python package in Pyodide, off the main thread.
importScripts("https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js");
let ready = null;

async function boot() {
  postMessage({ type: "status", text: "Loading Python (about 8 MB, once)..." });
  const py = await loadPyodide();
  const names = (await (await fetch("py/files.txt")).text()).trim().split("\n");
  py.FS.mkdirTree("/home/pyodide/litepack");
  for (const n of names) {
    py.FS.writeFile("/home/pyodide/litepack/" + n, await (await fetch("py/litepack/" + n)).text());
  }
  py.runPython(`
import sys, json
sys.path.insert(0, "/home/pyodide")
from litepack.sources import from_text
from litepack.pack import build

def run(text, title):
    p = build(from_text(text, title))
    return json.dumps({"html": p.html, "size": p.size, "gzip": p.gzip_size, "s2g": p.seconds_on_2g(),
        "sections": len(p.sections), "points": sum(len(s.points) for s in p.sections),
        "terms": len(p.terms), "questions": len(p.questions), "lang": p.doc.lang, "notes": p.notes})
`);
  postMessage({ type: "status", text: "Ready." });
  return py;
}

onmessage = async (e) => {
  try {
    ready = ready || boot();
    const py = await ready;
    const out = py.globals.get("run")(e.data.text, e.data.title || "");
    postMessage({ type: "result", data: JSON.parse(out) });
  } catch (err) {
    postMessage({ type: "error", text: String(err.message || err).split("\n").slice(-2).join(" ") });
  }
};
