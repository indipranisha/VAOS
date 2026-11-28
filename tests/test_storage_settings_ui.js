'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
function setup({missing=false,free=100*1024**3}={}){
 const mode={missing,offline:false,timeout:false,incomplete:false};
 const elements={};const node=()=>({value:'',disabled:true,events:{},textContent:'',classList:{add(){},remove(){},toggle(){}},addEventListener(k,f){this.events[k]=f},setCustomValidity(v){this.validity=v}});
 const get=id=>elements[id]||(elements[id]=node());let posts=0;
 const d={sample_count:50000,sample_limit:50000,budget_bytes:50*1024**3,maximum_budget_bytes:free*.75,free_bytes:free,used_bytes:10*1024**3,estimated_bytes_per_sample:256*1024};
 const fetch=async(url,o)=>{if(o.method==='POST')posts++;if(mode.offline)throw Error('Network unavailable');if(mode.timeout){const e=Error('aborted');e.name='TimeoutError';throw e;}return {ok:!mode.missing,status:mode.missing?404:200,json:async()=>mode.incomplete?{}:o.method==='POST'?{settings:d,message:'Saved'}:d}};
 vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../static/storage_settings.js'),'utf8'),{document:{getElementById:get,body:{classList:{contains:()=>true}}},fetch,AbortSignal});
 return {get,mode,ready:()=>new Promise(setImmediate),posts:()=>posts};
}
test('limits below current count, above disk ceiling or projected budget cannot save',async()=>{
 const f=setup();await f.ready();assert.equal(f.get('storage-save').disabled,false);
 f.get('storage-sample-limit').value='49999';f.get('storage-sample-limit').events.input();assert.equal(f.get('storage-save').disabled,true);assert.match(f.get('storage-projection').textContent,/below/);
 f.get('storage-sample-limit').value='50000';f.get('storage-budget').value='76';f.get('storage-budget').events.input();assert.equal(f.get('storage-save').disabled,true);assert.match(f.get('storage-projection').textContent,/75%/);
 f.get('storage-budget').value='11';f.get('storage-sample-limit').value='1000000';f.get('storage-sample-limit').events.input();assert.equal(f.get('storage-save').disabled,true);assert.match(f.get('storage-projection').textContent,/sample limit would exceed/);
 await f.get('storage-settings-form').events.submit({preventDefault(){}});assert.equal(f.posts(),0);
});
test('full disk and unsupported backend keep Save disabled with an explanation',async()=>{
 const f=setup({free:0});await f.ready();assert.equal(f.get('storage-save').disabled,true);assert.match(f.get('storage-projection').textContent,/full/);
 const old=setup({missing:true});await old.ready();assert.equal(old.get('storage-save').disabled,true);assert.match(old.get('storage-settings-status').textContent,/updated VAOS backend/);
});

test('missing backend replaces Measuring text and refresh recovers without reloading',async()=>{
 const f=setup({missing:true});await f.ready();assert.match(f.get('storage-usage').textContent,/Storage measurement unavailable.*updated VAOS backend/);assert.equal(f.get('storage-save').disabled,true);assert.equal(f.get('storage-refresh').disabled,false);assert.equal(f.get('storage-sample-limit').disabled,true);
 f.mode.missing=false;await f.get('storage-refresh').events.click();assert.match(f.get('storage-usage').textContent,/50,000 stored samples/);assert.equal(f.get('storage-save').disabled,false);assert.equal(f.get('storage-sample-limit').disabled,false);
});
test('network, timeout and incomplete measurement failures end loading and disable Save',async()=>{
 for(const flag of ['offline','timeout','incomplete']){
  const f=setup();await f.ready();f.mode[flag]=true;await f.get('storage-refresh').events.click();assert.match(f.get('storage-usage').textContent,/stale/);assert.equal(f.get('storage-save').disabled,true);assert.equal(f.get('storage-refresh').disabled,false);assert.match(f.get('storage-projection').textContent,/Saving is disabled/);
  if(flag==='timeout')assert.match(f.get('storage-settings-status').textContent,/timed out/);
 }
});
