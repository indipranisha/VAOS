(() => {
 'use strict';
 const $=id=>document.getElementById(id),form=$('storage-settings-form');if(!form)return;
 const GIB=1024**3,limit=$('storage-sample-limit'),budget=$('storage-budget'),save=$('storage-save'),status=$('storage-settings-status');
 let snapshot=null,busy=false,dirty=false,measurementsAvailable=false,lastUsage='';
 const gib=bytes=>(bytes/GIB).toLocaleString(undefined,{maximumFractionDigits:2});
 async function request(method='GET',body){const r=await fetch('/api/admin/storage-settings',{method,credentials:'same-origin',cache:'no-store',headers:body?{'Content-Type':'application/json'}:{},body:body?JSON.stringify(body):undefined,signal:AbortSignal.timeout(60000)});let d={};try{d=await r.json();}catch{}if(!r.ok){const running=$('storage-settings').dataset?.runningVersion;throw Error(r.status===404?`Storage settings require the updated VAOS backend${running?' (running v'+running+')':''}. Restart after active training finishes, then select Refresh usage.`:typeof d.detail==='string'?d.detail:'Storage measurements are unavailable.');}return d;}
 function validate(){
  if(!snapshot||!measurementsAvailable){save.disabled=true;return false;}
  const n=Number(limit.value),bytes=Math.floor(Number(budget.value)*GIB);let error='';
  const projected=snapshot.used_bytes+Math.max(0,n-snapshot.sample_count)*snapshot.estimated_bytes_per_sample;
  if(!limit.value||!Number.isInteger(n)||n<1||n>2147483647)error='Enter a whole-number sample limit.';
  else if(n<snapshot.sample_count)error=`The limit cannot be below the ${snapshot.sample_count.toLocaleString()} samples currently stored.`;
  else if(!budget.value||!Number.isFinite(bytes)||bytes<=0)error='Enter a positive storage budget.';
  else if(snapshot.free_bytes<=0)error='The data volume is full. Free space before saving.';
  else if(bytes>snapshot.maximum_budget_bytes)error=`Budget exceeds the 75% free-space ceiling (${gib(snapshot.maximum_budget_bytes)} GiB).`;
  else if(bytes<snapshot.used_bytes)error='The budget is below existing application data usage.';
  else if(projected>bytes)error='The requested sample limit would exceed the application storage budget.';
  $('storage-projection').textContent=error||`Projected application data at this sample limit: ${gib(projected)} GiB of ${gib(bytes)} GiB. Storage is rechecked when saving.`;
  $('storage-projection').classList.toggle('error',!!error);limit.setCustomValidity(n<snapshot.sample_count?'Below current stored sample count.':'');save.disabled=busy||!!error;return !error;
 }
 function show(d,replace=true){
  const fields=['sample_count','sample_limit','used_bytes','free_bytes','maximum_budget_bytes','budget_bytes','estimated_bytes_per_sample'];
  if(!d||fields.some(key=>typeof d[key]!=='number'||!Number.isFinite(d[key])||d[key]<0))throw Error('The backend returned incomplete storage measurements. Refresh usage to retry.');
  measurementsAvailable=true;snapshot=d;limit.min=String(Math.max(1,d.sample_count));budget.max=String(Math.floor(d.maximum_budget_bytes/GIB*100)/100);if(replace){limit.value=d.sample_limit;budget.value=(Math.floor(d.budget_bytes/GIB*100)/100).toFixed(2);dirty=false;}
  $('storage-usage').textContent=`${d.sample_count.toLocaleString()} stored samples · application data ${gib(d.used_bytes)} GiB · free disk ${gib(d.free_bytes)} GiB · maximum budget ${gib(d.maximum_budget_bytes)} GiB (75% of free).`;
  lastUsage=$('storage-usage').textContent;limit.disabled=false;budget.disabled=false;validate();}
 function failure(error){
  measurementsAvailable=false;
  const message=['TimeoutError','AbortError'].includes(error.name)?'Storage measurement timed out. Select Refresh usage to retry.':error.message||'Could not measure storage. Select Refresh usage to retry.';
  $('storage-usage').textContent=lastUsage?`Last successful measurement (stale): ${lastUsage}`:`Storage measurement unavailable. ${message}`;
  $('storage-usage').classList.add('error');status.textContent=message;status.classList.add('error');
  $('storage-projection').textContent='Saving is disabled until current storage measurements are available.';
  limit.disabled=true;budget.disabled=true;save.disabled=true;
 }
 async function load(){
  if(busy)return;busy=true;measurementsAvailable=false;save.disabled=true;$('storage-refresh').disabled=true;
  $('storage-usage').textContent=lastUsage?`Refreshing usage… Last successful measurement: ${lastUsage}`:'Measuring storage…';
  $('storage-usage').classList.remove('error');status.classList.remove('error');
  status.textContent='Scanning application data. Large datasets can take up to 60 seconds.';
  try{const d=await request();show(d,!dirty);status.textContent=dirty?'Usage refreshed. Your unsaved values were retained.':'';}
  catch(error){failure(error);}
  finally{busy=false;$('storage-refresh').disabled=false;validate();}
 }

 for(const input of [limit,budget])input.addEventListener('input',()=>{dirty=true;validate();});
 $('storage-refresh').addEventListener('click',load);
 form.addEventListener('submit',async event=>{event.preventDefault();if(!validate()||busy)return;busy=true;save.disabled=true;status.textContent='Checking disk capacity and saving…';status.classList.remove('error');try{const d=await request('POST',{sample_limit:Number(limit.value),budget_bytes:Math.floor(Number(budget.value)*GIB)});show(d.settings);status.textContent=d.message;}catch(e){failure(e);}finally{busy=false;validate();}});
 // Hidden Control Room copies of Settings must not scan the dataset tree.
 if(document.body.classList.contains('settings-page'))load();
})();
