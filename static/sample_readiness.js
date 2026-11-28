/* Scope: confirmed camera crops; installed validation is intentionally separate. */
(() => {
 'use strict';
 function calculate(rows=[]) {
  const counts=rows.map(row=>Number(row.count)).filter(n=>Number.isFinite(n)&&n>0);
  const total=counts.reduce((a,b)=>a+b,0),balance=counts.length>1?Math.min(...counts)/Math.max(...counts):null,volume=Math.min(1,total/500);
  return {total,classes:counts.length,balance,score:Math.round(balance===null?100*volume:80*volume+20*Math.min(1,balance/.25)),level:total<20?'Foundation':total<100?'Developing':'Samples collected'};
 }
 function render(data) {
  const $=id=>document.getElementById(id);if(!$('maturity-score'))return;
  const r=calculate(data.confirmed_class_counts||[]);
  $('maturity-score').textContent=r.score;$('maturity-progress').value=r.score;$('maturity-level').textContent=r.level;
  $('maturity-samples').textContent=r.total.toLocaleString();$('maturity-classes').textContent=r.classes;
  $('maturity-balance').textContent=r.classes===1?'Not applicable':r.balance===null?'—':`${new Intl.NumberFormat(undefined,{maximumSignificantDigits:3}).format(r.balance*100)}% min / max`;
  const rows=(data.confirmed_class_counts||[]).filter(row=>Number.isFinite(Number(row.count))&&Number(row.count)>0).sort((a,b)=>Number(a.count)-Number(b.count));
  $('maturity-balance').title=r.classes>1?`${rows[0].label}: ${Number(rows[0].count).toLocaleString()} crops ÷ ${rows[rows.length-1].label}: ${Number(rows[rows.length-1].count).toLocaleString()} crops × 100. Smallest / largest confirmed class.`:r.classes===1?'Only one confirmed class; balance requires two or more classes.':'Confirm samples to calculate class balance.';
  $('maturity-summary').textContent=(r.classes>1?'Volume: up to 80 points at 500 crops. Balance: up to 20 points at 25% min/max. ':r.classes===1?'Single class: volume only, reaching 100 points at 500 crops. ':'No confirmed classes yet. ')+(r.total<20?'Collect at least 20 confirmed crops in one or more classes.':'Minimum sample count met; check labels and diversity before training.');
  const model=data.trained_model||{},meta=model.metadata||{};
  const metric=Object.entries(meta.metrics||{}).find(([key,value])=>key.toLowerCase().includes('map50-95')&&typeof value==='number'&&Number.isFinite(value));
  $('maturity-map').textContent=model.installed&&metric?metric[1].toFixed(3):'Not available';
  const source=meta.dataset_source||meta.dataset_id||'Dataset not recorded';
  $('installed-validation-context').textContent=model.installed?`Model: ${model.path||'active best.pt'} · Dataset/source: ${source} · Run: ${meta.run_id||'Not recorded'} · Trained: ${meta.trained_at||'Not recorded'}`:'No installed custom model. Validation results are unavailable.';
 }
 window.VaosSampleReadiness={calculate,render};
})();
