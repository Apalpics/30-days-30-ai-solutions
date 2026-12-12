const $ = (id) => document.getElementById(id);
const NAMES = { "so-en": ["Somali", "English"], "en-so": ["English", "Somali"] };
let direction = "so-en";
let phrases = [];

function setDirection(dir) {
  direction = dir;
  const [src, tgt] = NAMES[dir];
  $("src-label").textContent = src;
  $("tgt-label").textContent = tgt;
  $("text").placeholder = dir === "so-en" ? "Qor jumlad… (type a Somali sentence)" : "Type an English sentence…";
  renderPhrases();
}

function renderPhrases() {
  const [srcKey, tgtKey] = direction === "so-en" ? ["so", "en"] : ["en", "so"];
  $("phrases").replaceChildren(...phrases.slice(0, 8).map((p) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.innerHTML = `${p[srcKey]}<small>${p[tgtKey]}</small>`;
    b.onclick = () => { $("text").value = p[srcKey]; updateCount(); translate(); };
    li.append(b);
    return li;
  }));
}

function renderGlossary(terms, filter = "") {
  const f = filter.trim().toLowerCase();
  const rows = terms.filter((t) => !f || t.so.includes(f) || t.en.toLowerCase().includes(f));
  $("glossary").replaceChildren(...rows.map((t) => {
    const tr = document.createElement("tr");
    tr.title = t.note || "";
    tr.innerHTML = `<td>${t.so}</td><td>${t.en}</td>`;
    return tr;
  }));
  $("gcount").textContent = `(${terms.length})`;
}

function updateCount() { $("count").textContent = `${$("text").value.length} / 2000`; }

async function translate() {
  const text = $("text").value.trim();
  if (!text) return;
  $("go").disabled = true;
  $("error").hidden = true;
  try {
    const res = await fetch("/api/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, direction }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Translation failed");
    $("translation").textContent = data.translation || "—";
    $("explanation").textContent = data.explanation;
    $("terms").replaceChildren(...data.glossary.map((g) => {
      const li = document.createElement("li");
      li.textContent = `${g.source} → ${g.target}`;
      if (g.note) li.title = g.note;
      return li;
    }));
    $("terms-wrap").hidden = data.glossary.length === 0;
    $("result").hidden = false;
  } catch (err) {
    $("error").textContent = err.message;
    $("error").hidden = false;
  } finally {
    $("go").disabled = false;
  }
}

async function init() {
  const [status, terms, ph] = await Promise.all(
    ["/api/status", "/api/glossary", "/api/phrases"].map((u) => fetch(u).then((r) => r.json()))
  );
  const badge = $("mode");
  badge.textContent = status.mode === "ai" ? "AI mode · Claude" : "Demo mode · offline";
  badge.className = `badge ${status.mode}`;
  phrases = ph;
  renderGlossary(terms);
  $("filter").oninput = (e) => renderGlossary(terms, e.target.value);
  setDirection("so-en");
}

$("form").onsubmit = (e) => { e.preventDefault(); translate(); };
$("text").oninput = updateCount;
$("text").onkeydown = (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) translate(); };
$("swap").onclick = () => {
  const out = $("translation").textContent;
  setDirection(direction === "so-en" ? "en-so" : "so-en");
  if (out && out !== "—" && !$("result").hidden) { $("text").value = out; updateCount(); }
};
init();
