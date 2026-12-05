// litepack page: sample pack table, and a builder that runs the Python package in a worker.
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const LANG = { en: "English", hi: "Hindi" };
  const SAMPLE = "# Water cycle\n\nEvaporation: the change of liquid water into water vapour when the sun heats it.\nCondensation: water vapour cooling down and turning into tiny drops that form clouds.\nPrecipitation: water falling from clouds as rain, snow or hail when the drops get heavy.\n\n## Why it matters\n\nEvaporation from the oceans supplies most of the water vapour in the air. Condensation releases heat into the atmosphere and helps drive storms. Precipitation refills rivers, lakes and groundwater that people use every day.\n\nTranspiration is the release of water vapour from the leaves of plants. Plants return a large share of rain to the air through transpiration in summer.\n\n## जल चक्र\n\nजल चक्र (Water cycle) पृथ्वी पर जल के एक रूप से दूसरे रूप में बदलने की लगातार चलने वाली प्रक्रिया है। सूर्य की गर्मी से समुद्र का पानी भाप बनकर ऊपर उठता है। ऊपर जाकर भाप ठंडी होती है और बादल बनते हैं। जल चक्र के कारण ही नदियों और कुओं में फिर से पानी भरता है।\n";

  fetch("packs/index.json").then((r) => r.json()).then((rows) => {
    $("packs").tBodies[0].innerHTML = rows.map((r) =>
      `<tr><td><a href="packs/${r.id}.html">${r.title}</a></td><td>${LANG[r.lang] || r.lang}</td>` +
      `<td>${r.kb} KB</td><td class="hide-s">${r.page_kb} KB</td><td class="hide-s">${r.terms}</td><td>${r.questions}</td></tr>`).join("");
  }).catch(() => { $("packs").tBodies[0].innerHTML = "<tr><td colspan=6>Could not load the list.</td></tr>"; });

  const worker = new Worker("worker.js");
  let url = null;
  worker.onmessage = (e) => {
    const m = e.data;
    if (m.type === "status") { $("status").textContent = m.text; return; }
    $("go").disabled = false;
    if (m.type === "error") { $("status").innerHTML = `<span class="bad">Could not make a pack: ${m.text.replace(/</g, "&lt;")}</span>`; return; }
    const d = m.data;
    $("status").textContent = "Done.";
    $("report").textContent = `${d.sections} sections, ${d.points} key points, ${d.terms} glossary terms, ${d.questions} questions (${LANG[d.lang] || d.lang}). ` +
      `${(d.size / 1000).toFixed(1)} KB, ${(d.gzip / 1000).toFixed(1)} KB compressed, about ${Math.max(1, Math.round(d.s2g))} s on 2G.` +
      (d.notes.length ? " " + d.notes.join(" ") : "");
    if (url) URL.revokeObjectURL(url);
    url = URL.createObjectURL(new Blob([d.html], { type: "text/html" }));
    $("dl").href = url;
    $("dl").download = (($("title").value || "pack").replace(/[^\w\u0900-\u097F-]+/g, "-")) + ".html";
    $("preview").srcdoc = d.html;
    $("out").hidden = false;
  };
  $("go").onclick = () => {
    const text = $("text").value;
    if (!text.trim()) { $("status").textContent = "Paste some notes first."; return; }
    $("go").disabled = true;
    $("status").textContent = "Working...";
    worker.postMessage({ text, title: $("title").value });
  };
  $("sample").onclick = () => { $("text").value = SAMPLE; $("title").value = "Water cycle"; };
  $("file").onchange = async (e) => {
    const f = e.target.files[0]; if (!f) return;
    $("text").value = await f.text();
    if (!$("title").value) $("title").value = f.name.replace(/\.[^.]+$/, "");
  };
})();
