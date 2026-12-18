// Use the same locked comparison regardless of which medicine is selected first.
(() => {
  const data = JSON.parse(el("pair-records").textContent);
  const study = el("pair-study"), drug = el("pair-drug"), other = el("pair-other");
  const box = el("pair-result");
  function list(select, keys, key) {
    const names = data[study.value].names;
    select.replaceChildren();
    for (const k of keys.sort((a,b) => names[a][0].localeCompare(names[b][0]))) {
      select.add(new Option(names[k][0], k));
    }
    if (keys.includes(key)) select.value = key;
  }
  function compare(save=true) {
    const {names, pairs, lines, methods, cutoff} = data[study.value];
    const [a,b]=[drug.value, other.value].sort();
    const [lo,hi,refs,earlier,result,ia,ib,fa,fb,rep,wa,wb,shared,...orders] = pairs[a+"|"+b];
    const [left,right] = [names[a][0],names[b][0]];
    const pick = x => x>0 ? left : x<0 ? right : "Tie";
    const measured = key => {
      const passed = key===a ? fa : fb;
      const warning = key===a ? wa : wb;
      const growth = warning===2 ? "Growth warning" : warning===1 ? "Growth check met" : "Growth data insufficient";
      return (passed ? "Passed" : "Fell short") + " · " + growth;
    };
    box.replaceChildren();
    add(box,"p",earlier?"Previously comparable":"New comparison","tag");
    add(box,"h3",result ? pick(result)+" had the stronger gene response." : "The measured responses tied.");
    add(box,"p",fa && fb ? "Both met the repeat gene test." : fa || fb ? "Only "+(fa?left:right)+" met the repeat gene test." : "Neither met the repeat gene test.","status");
    add(box,"p","We used "+lo+" and "+hi+" µM for both drugs, with "+lines[refs].split("|").length+" other cell lines in common.");
    add(box,"p",rep ? "The first and remaining readings agreed on the order." : "The first and remaining readings gave no consistent order.","small");
    add(box,"p","Which medicine did each model pick?","em");
    const table=add(box,"table","");
    table.setAttribute("aria-label","Which drug each model picked");
    const body=add(table,"tbody","");
    for (let i=0;i<methods.length;i++){
      const row=add(body,"tr","");
      add(row,"th",methods[i]).scope="row";
      add(row,"td",pick(orders[i]));
    }
    const note=add(box,"details","");
    add(note,"summary","Amounts, cells and growth checks");
    for (const k of [drug.value,other.value]) {
      const [name,l,h]=names[k];
      add(note,"p",name+" · "+measured(k),"status");
      add(note,"p","Earlier amounts were "+l+" and "+h+" µM. The weakest gene score here was "+(k===a?ia:ib)+".","small");
    }
    add(note,"p","The score reflects how far the measured gene changes went against the disease pattern. We compare the weakest of four readings for each drug. The weakest score needs to exceed "+cutoff+" in this study.","small");
    add(note,"p","The model inputs came from "+lines[refs].split("|").join(", ")+".","small");
    add(note,"p",shared?"The drugs shared a plate in the target cells at each amount.":"At one or both amounts the drugs were measured on different plates in the target cells.","small");
    add(note,"p","The growth check requires two distinct measurements within our blood estimate and no nearby warning. It cannot establish safety.","small");
    const url="#compare?"+new URLSearchParams({study:study.value,first:drug.value,second:other.value});
    el("pair-link").href=url;
    if (save) history.replaceState(null,"",url);
  }
  function second(key,save=true) {
    const {pairs}=data[study.value];
    const choices=Object.keys(pairs).map(k=>k.split("|")).filter(p=>p.includes(drug.value)).map(([x,y])=>x===drug.value?y:x);
    list(other,choices,key);
    compare(save);
  }
  function loadStudy(first,secondKey,save=true) {
    const {names,example}=data[study.value];
    list(drug,Object.keys(names),first||example[0]);
    second(secondKey||example[1],save);
  }
  function read() {
    if (!/^#compare(?:\?|$)/.test(location.hash)) return;
    const params=new URLSearchParams(location.hash.split("?")[1]||"");
    const d=params.get("study");
    study.value=Object.hasOwn(data,d)?d:"copd";
    loadStudy(params.get("first"),params.get("second"),false);
    el("compare").scrollIntoView();
  }
  study.addEventListener("change",()=>loadStudy());
  drug.addEventListener("change",()=>second(other.value));
  other.addEventListener("change",()=>compare());
  el("pair-picker").hidden=false;
  window.addEventListener("hashchange",read);
  loadStudy(null,null,false);
  read();
})();
