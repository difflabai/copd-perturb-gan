// A pass must have the same effect everywhere the drug appears in this study.
(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const assume = byId("assume");
  const scenarios = {data: JSON.parse(byId("data").textContent), repeat: JSON.parse(byId("repeat").textContent)};
  let data = scenarios.data;
  const study = byId("study");
  const pair = byId("pair");
  const only = byId("only");
  const phases = {matched: "Latest", response: "Corrected", original: "Original"};
  const records = {data: {}, repeat: {}};
  let perStudy = records.data;
  const make = (tag, label, css) => {
    const el = document.createElement(tag);
    if (label != null) el.textContent = label;
    if (css) el.className = css;
    return el;
  };
  const signed = x => x > 0 ? "+" + x : x < 0 ? "−" + Math.abs(x) : "0";
  const format = ({lo, hi}) => lo === hi ? signed(lo) : signed(lo) + " to " + signed(hi);
  const describe = r => r.method + " vs " + r.against;
  function difference(r, answers) {
    let lo = 0, hi = 0;
    const open = [];
    for (const [sign, indices] of [[1, r.plus], [-1, r.minus]]) {
      for (const i of indices) {
        if (answers[i] === "pass") {
          lo += sign;
          hi += sign;
        } else if (answers[i] === "unknown") {
          lo += Math.min(sign, 0);
          hi += Math.max(sign, 0);
          open.push(i);
        }
      }
    }
    return {lo, hi, open};
  }
  const variable = (r, i) => r.plus.includes(i) ? 1 : r.minus.includes(i) ? -1 : 0;
  const shown = (r, i) => !only.checked || variable(r, i) !== 0;
  const number = (n, word) => n + " " + word + (n === 1 ? "" : "s");
  const line = n => number(n, "other cell line");
  function refresh() {
    const d = study.value;
    const {tests, results} = data[d];
    const {answers, cells, groups, rows, buttons} = perStudy[d];
    const idx = Number(pair.value);
    const r = results[idx];
    const scores = results.map(item => difference(item, answers));
    const {lo, hi, open} = scores[idx];
    const solved = scores.filter(s => !s.open.length).length;
    const assumed = answers.filter(a => a !== "unknown").length;
    const count = tests.filter((_, i) => shown(r, i)).length;
    byId("stat").textContent = phases[r.version] + " · " + describe(r);
    byId("range").textContent = format(scores[idx]);
    let note;
    if (lo === hi) {
      note = lo === 0 ? "The two lists tie." : (lo > 0 ? r.method : r.against) +
        " leads by " + number(Math.abs(lo), "hit") + ".";
    } else if (lo < 0 && hi > 0) {
      note = "Either list could win, or they could tie.";
    } else if (hi === 0 || lo === 0) {
      note = (hi === 0 ? r.against : r.method) + " could win or tie.";
    } else {
      note = (hi < 0 ? r.against : r.method) + " leads in every remaining scenario.";
    }
    byId("explain").textContent = note + (assumed ? " This includes your assumptions." : "");
    if (open.length) {
      const next = open.slice().sort((a, b) => tests[b].affects - tests[a].affects || a-b)[0];
      const t = tests[next];
      byId("suggest").textContent = number(open.length, "unknown result") +
        (open.length === 1 ? " matters" : " matter") + " here. A pass for " + t.name +
        " would give " + (variable(r, next) === 1 ? r.method : r.against) +
        " one hit. This test counts in " + number(t.affects, "comparison") + ".";
    } else {
      byId("suggest").textContent = "No remaining test can change this difference.";
    }
    byId("tested").textContent = assumed + " of " + tests.length;
    byId("settled").textContent = solved + " of " + results.length;
    byId("tbar").style.width = 100 * assumed / tests.length + "%";
    byId("sbar").style.width = 100 * solved / results.length + "%";
    byId("questionTitle").textContent = count ? number(count, "test") + " · " +
      study.selectedOptions[0].textContent : "No missing result affects this comparison";
    for (const [i, item] of cells.entries()) {
      item.box.hidden = !shown(r, i);
      item.select.value = answers[i];
      const sign = variable(r, i);
      item.sign.textContent = sign ? "A pass helps " + (sign === 1 ? r.method : r.against) + "." :
        "No effect on this comparison.";
      item.sign.className = sign ? "sign" : "";
    }
    for (const [stage, {panel, title, ids}] of groups.entries()) {
      const visible = ids.filter(i => shown(r, i));
      panel.hidden = !visible.length;
      const remaining = visible.filter(i => answers[i] === "unknown").length;
      const stageName = assume.value === "repeat" ? ["First 19","Next 36","Added 11","Last 14"] : ["First 19","Next 36","Last 13"];
      title.textContent = stageName[stage] + " · " + remaining + " of " + visible.length + " unknown";
      buttons[stage].disabled = !tests.some((t, i) => t.stage <= stage+1 && answers[i] === "unknown");
    }
    byId("reset").disabled = !assumed;
    byId("matrixTitle").textContent = "All 28 comparisons · " + study.selectedOptions[0].textContent +
      (assumed ? " with your assumptions" : " before assumptions");
    for (const [i, {tr, value, unknown}] of rows.entries()) {
      tr.classList.toggle("current", i === idx);
      value.textContent = format(scores[i]);
      unknown.textContent = scores[i].open.length ? scores[i].open.length + " unknown" : "Settled";
    }
  }
  function setup() {
    const d = study.value;
    const {tests, results} = data[d];
    const prev = perStudy[d];
    const answers = prev ? prev.answers : tests.map(() => "unknown");
    const cells = [], groups = [], rows = [], buttons = [];
    const state = {answers, cells, groups, rows, buttons};
    perStudy[d] = state;
    const matrix = byId("matrix");
    const list = byId("list");
    const actions = byId("actions");
    for (const el of [pair, matrix, list, actions]) el.replaceChildren();
    for (const [code, phase] of Object.entries(phases)) {
      const group = make("optgroup");
      group.label = phase;
      const table = make("table");
      table.createCaption().textContent = phase + " search";
      const header = table.createTHead().insertRow();
      for (const title of ["Two lists", "Hits ahead"]) {
        const th = make("th", title);
        th.scope = "col";
        header.append(th);
      }
      const tbody = table.createTBody();
      results.forEach((r, i) => {
        if (r.version !== code) return;
        group.append(new Option(phase + " · " + describe(r), String(i)));
        const tr = tbody.insertRow();
        const title = tr.insertCell();
        title.textContent = describe(r);
        const score = tr.insertCell();
        const value = make("b"), unknown = make("small");
        score.append(value, unknown);
        rows[i] = {tr, value, unknown};
      });
      matrix.append(table);
      pair.append(group);
    }
    const preferred = d === "alz" ? "Direct ridge" : "Prior ParticleGAN 251";
    state.index = prev ? prev.index : String(results.findIndex(r =>
      r.version === "matched" && r.method === "ParticleGAN 251" && r.against === preferred));
    pair.value = state.index;
    const totals = [];
    const repeats = assume.value === "repeat";
    const nRetest = tests.filter(t => t.retest).length;
    byId("ruleNote").textContent = (repeats ? (nRetest ? "We reopen " + number(nRetest, "test") +
      " in this study. Assume fresh results for these drugs." : "No single miss affects this study, so the test list is unchanged.") :
      "A single previous miss at a required amount rules out a hit.") + " Your entries stay separate for each rule.";
    const stages = repeats ? 4 : 3;
    for (let stage = 1; stage <= stages; stage++) {
      const panel = make("details");
      const title = make("summary");
      const options = make("div", null, "options");
      const ids = [];
      panel.open = true;
      tests.forEach((t, i) => {
        if (t.stage !== stage) return;
        ids.push(i);
        const box = make("div", null, "option");
        const info = make("div");
        const label = make("label", t.name);
        const select = make("select");
        select.id = label.htmlFor = "answer-" + d + "-" + i;
        const details = make("small", t.low + " and " + t.high + " µM · " + line(t.n));
        const impact = make("small", number(t.affects, "comparison") +
          (t.shared && t.latest ? " · All three searches" : t.shared ? " · Both earlier searches" : ""));
        const growth = make("small", "Growth · " + t.growth, t.growth === "Warning" ? "alert" : "");
        const sign = make("small");
        sign.id = "impact-" + d + "-" + i;
        select.setAttribute("aria-describedby", sign.id);
        for (const value of ["Unknown", "Pass", "Miss"]) select.append(new Option(value, value.toLowerCase()));
        select.addEventListener("change", () => { answers[i] = select.value; refresh(); });
        info.append(label);
        if (t.retest) {
          const note = t.pastLow && t.pastHigh ? "One miss at each amount." : t.pastLow ? "One miss at the lower amount." : "One miss at the higher amount.";
          info.append(make("small", "Fresh check · " + note, "alert"));
        }
        info.append(details, impact, growth, sign);
        box.append(info, select);
        options.append(box);
        cells[i] = {box, select, sign};
      });
      groups.push({panel, title, ids});
      panel.append(title, options);
      list.append(panel);
      const n = tests.filter(t => t.stage <= stage).length;
      totals.push(n);
      const preset = make("button", (stage === stages ? "All " : "First ") + n + " miss");
      preset.hidden = !ids.length;
      preset.type = "button";
      preset.id = "through-" + stage;
      preset.addEventListener("click", () => {
        tests.forEach((t, i) => { if (t.stage <= stage && answers[i] === "unknown") answers[i] = "miss"; });
        refresh();
      });
      actions.append(preset);
      buttons.push(preset);
    }
    const all = repeats ? [19,55,66,80] : [19,55,68];
    const counts = totals.map((n,i) => n + " of " + all[i]);
    byId("presets").textContent = "This study accounts for " + counts.slice(0,-1).join(", ") +
      " and " + counts.at(-1) + " tests. " + (repeats && !nRetest ? "The extra 11 are in other studies. " : "") +
      "Try assuming the unknown results are misses.";
    const reset = make("button", "Reset study", "secondary");
    reset.type = "button";
    reset.id = "reset";
    reset.addEventListener("click", () => {answers.fill("unknown"); refresh();});
    actions.append(reset);
    refresh();
  }
  const requested = location.hash.slice(1);
  function scenario(key) {
    assume.value = key;
    data = scenarios[key];
    perStudy = records[key];
  }
  scenario(requested === "recheck" ? "repeat" : "data");
  study.value = Object.hasOwn(data, requested) ? requested : "copd";
  only.checked = false;
  setup();
  assume.addEventListener("change", () => {
    const priorIndex = pair.value;
    scenario(assume.value);
    setup();
    pair.value = priorIndex;
    perStudy[study.value].index = pair.value;
    refresh();
  });
  study.addEventListener("change", setup);
  pair.addEventListener("change", () => {
    perStudy[study.value].index = pair.value;
    refresh();
  });
  only.addEventListener("change", refresh);
  for (const link of ["see", "showAll"]) {
    byId(link).addEventListener("click", () => {byId("all").open = true;});
  }
  for (const name of ["app", "questions", "all"]) byId(name).hidden = false;
  if (location.hash === "#recheck") byId("try").scrollIntoView();
  if (location.hash === "#all") byId("all").open = true;
  if (["#try", "#questions", "#all"].includes(location.hash)) {
    byId(location.hash.slice(1)).scrollIntoView();
  }
})();
