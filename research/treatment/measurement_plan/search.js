"use strict";
const el = id => document.getElementById(id);
const rows = JSON.parse(el("records").textContent);
const query = el("query"), disease = el("disease"), show = el("show");
const results = el("results"), more = el("more");
const studies = {copd:"COPD", osteo:"Osteoporosis", alz:"Alzheimer’s"};
const size = 8;
let subset = [], count = 0;
function add(parent, type, text, css="") {
  const node = document.createElement(type);
  node.textContent = text;
  if (css) node.className = css;
  parent.append(node);
  return node;
}
function card(row) {
  const box = document.createElement("article");
  const top = add(box,"div","","headline");
  add(top,"h3",row.name);
  add(top,"span",studies[row.disease],"tag");
  add(box,"p",row.status,"status");
  add(box,"p",row.detail);
  if (row.archive) add(box,"p",row.archive,"small");
  if (row.warning) add(box,"p",row.warning,"warning");
  if (row.plan) add(box,"p",row.plan);
  if (row.other) add(box,"p",row.other,"small");
  if (row.input) add(box,"p",row.input,"small");
  const d=add(box,"details","");
  add(d,"summary","Measurements and model choices");
  add(d,"p",row.original);
  for (const note of row.notes) add(d,"p",note,"small");
  const root = row.disease === "copd" ? "https://difflabai.github.io/copd-perturb-gan/" :
    row.disease === "osteo" ? "https://difflabai.github.io/osteoporosis-perturb-gan/" :
    row.disease === "alz" ? "https://difflabai.github.io/alz-perturb-gan/" : null;
  if (root && /^CHEMBL[0-9]+$/.test(row.key)) {
    const a=add(d,"a","Open the original "+studies[row.disease]+" result");
    a.href=root+"#drug-"+encodeURIComponent(row.key);
  }
  add(d,"p",row.key+" · "+row.inchikey,"small");
  return box;
}
function append(takeFocus=false) {
  const first=count;
  for (const row of subset.slice(count,count+size)) {
    const box=card(row);
    results.append(box);
    if (takeFocus && count===first) {
      box.tabIndex=-1;
      box.focus();
    }
    count++;
  }
  el("total").textContent=subset.length ?
    "Showing "+count+" of "+subset.length+(subset.length===1?" comparison.":" comparisons.") :
    "No match here. Try a shorter name or choose Show all.";
  more.hidden=count>=subset.length;
}
function link() {
  const q=new URLSearchParams({show:show.value});
  if(disease.value) q.set("disease",disease.value);
  if(query.value.trim()) q.set("q",query.value.trim());
  return "#find?"+q.toString();
}
function update(change=true) {
  const needle=query.value.trim().toLowerCase();
  subset=rows.filter(r=>(!disease.value || r.disease===disease.value)
       && (show.value==="all" || r.tags.includes(show.value))
       && [r.name,r.key,r.inchikey].some(k=>k.toLowerCase().includes(needle)));
  results.replaceChildren();
  count=0;
  append();
  el("permalink").href=link();
  if (change) history.replaceState(null,"",link());
}
function restore() {
  const hash=location.hash;
  if (hash && !/^#find(?:\?|$)/.test(hash)) return;
  const q=new URLSearchParams(hash.split("?")[1]||"");
  query.value=q.get("q")||"";
  disease.value=q.get("disease")||"";
  if (disease.selectedIndex<0) disease.value="";
  show.value=q.get("show")||(query.value?"all":"both");
  if(show.selectedIndex<0) show.value="all";
  update(false);
  if(hash) el("find").scrollIntoView();
}
el("filters").hidden=false;
more.addEventListener("click",()=>append(true));
query.addEventListener("input",()=>{
  if(query.value.trim()) show.value="all";
  update();
});
for (const select of [show,disease]) select.addEventListener("change",()=>update());
el("reset").addEventListener("click",()=>{
  show.value="all";query.value="";disease.value="";update();query.focus();
});
el("search").addEventListener("submit",e=>{e.preventDefault();update()});
window.addEventListener("hashchange",restore);
update(false);
restore();
