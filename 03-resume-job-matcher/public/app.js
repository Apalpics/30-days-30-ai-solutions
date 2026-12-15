const $ = (id) => document.getElementById(id);

function chips(el, items, cls, prefSet) {
  el.replaceChildren();
  if (!items.length) {
    const span = document.createElement("span");
    span.className = "empty";
    span.textContent = "None";
    el.append(span);
    return;
  }
  for (const item of items) {
    const span = document.createElement("span");
    span.className = `chip ${cls}${prefSet && prefSet.has(item) ? " pref" : ""}`;
    span.textContent = item;
    el.append(span);
  }
}

function colourFor(score) {
  if (score >= 75) return "var(--good)";
  if (score >= 50) return "var(--brand)";
  return "var(--warn)";
}

function render(r) {
  $("result").hidden = false;
  $("score").textContent = r.score;
  $("ring").style.setProperty("--pct", r.score);
  $("ring").style.setProperty("--col", colourFor(r.score));
  $("verdict").textContent = r.verdict;
  $("title").textContent = r.jobTitle;
  $("summary").textContent = r.summary;
  const note = [r.experienceNote, r.warning].filter(Boolean).join(" ");
  $("note").hidden = !note;
  $("note").textContent = note;

  const pref = new Set(r.matchedPreferred);
  chips($("matched"), [...r.matchedRequired, ...r.matchedPreferred], "good", pref);
  chips($("missingReq"), r.missingRequired, "bad");
  chips($("missingPref"), r.missingPreferred, "warn");
  chips($("extra"), r.extraSkills, "");

  const list = $("bullets");
  list.replaceChildren();
  for (const b of r.bullets) {
    const li = document.createElement("li");
    for (const [cls, text] of [["before", b.original], ["after", b.suggestion], ["why", b.why]]) {
      const p = document.createElement("p");
      p.className = cls;
      p.textContent = text;
      li.append(p);
    }
    list.append(li);
  }
  if (!r.bullets.length) list.innerHTML = '<li class="empty">Your bullets already read well.</li>';
}

async function match() {
  const button = $("match");
  $("error").hidden = true;
  button.disabled = true;
  button.textContent = "Matching…";
  try {
    const res = await fetch("/api/match", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ cv: $("cv").value, jd: $("jd").value }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Something went wrong.");
    render(data);
    $("result").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (err) {
    $("error").textContent = err.message;
    $("error").hidden = false;
  } finally {
    button.disabled = false;
    button.textContent = "Match";
  }
}

async function loadSample() {
  const data = await (await fetch("/api/sample")).json();
  $("cv").value = data.cv;
  $("jd").value = data.jd;
}

async function init() {
  const { mode } = await (await fetch("/api/status")).json();
  const badge = $("mode");
  badge.textContent = mode === "ai" ? "AI mode (Claude)" : "Offline mode";
  badge.classList.toggle("ai", mode === "ai");
  $("match").addEventListener("click", match);
  $("sample").addEventListener("click", loadSample);
}

init();
