'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const template=fs.readFileSync(path.join(__dirname,'../templates/index.html'),'utf8');
const source=fs.readFileSync(path.join(__dirname,'../static/daksh.js'),'utf8');
function setup({missing=false,offline=false,secondaryFailure=false,settings=true,postGate=null}={}){
 class Element{
  constructor(){this.events={};this.dataset={};this.children=[];this.disabled=false;this.textContent='';this.value='';this.classList={contains:()=>settings};}
  addEventListener(name,fn){this.events[name]=fn;}replaceChildren(...v){this.children=v;}append(...v){this.children.push(...v);}querySelector(){return new Element();}focus(){}setAttribute(){}
 }
 const nodes=Object.fromEntries([...template.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new Element()]));
 nodes['daksh-settings'].dataset.runningVersion='1.2.6';nodes['daksh-engine-state'].textContent='Checking engine…';
 const mode={missing,offline,secondaryFailure,running:false,enabled:true},calls=[],ticks=[];
 const document={getElementById:id=>id==='start-training'?null:nodes[id]||null,body:new Element(),createElement:()=>new Element(),hidden:false};
 const window={addEventListener(){}};
 const response=(body,status=200)=>({ok:status<400,status,json:async()=>body});
 async function fetch(url,options={}){
  calls.push({url,method:options.method||'GET',body:options.body});
  const endpoint=url.replace('/api/admin/training-adviser/','');
  if(endpoint==='status'){
   if(mode.offline)throw Error('offline');if(mode.missing)return response({detail:'Not Found'},404);
   return response({engine:{enabled:mode.enabled,running:mode.running,stopping:false},monitor_running:mode.running,settings:{enabled:true,reserve_gib:6,warning_percent:85,persistence_seconds:30,supervisor:{automatic_stop:false,sampling_seconds:5,cooldown_seconds:300}},incidents:[],leases:[],unmanaged_training_pids:[],limitations:'Fixture'});
  }
  if(endpoint==='engine/start'||endpoint==='engine/stop'){
   if(postGate)await postGate;
   mode.running=endpoint.endsWith('start');mode.enabled=mode.running;return response({running:mode.running,enabled:mode.enabled,stopping:false});
  }
  if(['jobs','schedules','versions'].includes(endpoint))return mode.secondaryFailure?response({detail:'Not Found'},404):response({[endpoint]:[]});
  if(url.endsWith('/datasets/managed'))return response({datasets:[]});if(url.endsWith('/model-sources'))return response({sources:[]});
  throw Error('Unexpected request '+url);
 }
 vm.runInNewContext(source,{document,window,fetch,AbortSignal,Intl,crypto:require('node:crypto').webcrypto,setInterval:fn=>{ticks.push(fn);return 1;},clearInterval(){},setTimeout,clearTimeout,Blob,URL});
 return {nodes,mode,calls,ticks,ready:()=>nodes['daksh-refresh'].events.click?.()};
}
test('missing backend replaces perpetual checking, disables controls and avoids repeat polling',async()=>{
 const f=setup({missing:true});await f.ready();
 assert.match(f.nodes['daksh-engine-state'].textContent,/unavailable on this backend/);assert.match(f.nodes['daksh-status'].textContent,/Running VAOS 1.2.6/);
 assert.match(f.nodes['daksh-status'].textContent,/after active training finishes/);
 for(const id of ['daksh-engine-start','daksh-engine-stop','daksh-options'])assert.equal(f.nodes[id].disabled,true);
 assert.equal(f.calls.length,1);f.ticks[0]();await f.nodes['daksh-engine-start'].events.click();assert.equal(f.calls.length,1);
});
test('engine status remains usable when secondary history endpoints fail',async()=>{
 const f=setup({secondaryFailure:true});await f.ready();
 assert.match(f.nodes['daksh-engine-state'].textContent,/waiting to start/);assert.equal(f.nodes['daksh-engine-start'].disabled,false);assert.equal(f.nodes['daksh-options'].disabled,false);
 assert.match(f.nodes['daksh-jobs'].textContent,/could not be loaded/);
});
test('start and stop refresh actual state and never call detector stop',async()=>{
 const f=setup();await f.ready();await f.nodes['daksh-engine-start'].events.click();
 assert.equal(f.nodes['daksh-engine-state'].textContent,'Daksh-AI is running');assert.equal(f.nodes['daksh-engine-stop'].disabled,false);
 await f.nodes['daksh-engine-stop'].events.click();assert.equal(f.nodes['daksh-engine-state'].textContent,'Daksh-AI is stopped');assert.equal(f.nodes['daksh-engine-start'].disabled,false);
 assert.deepEqual(f.calls.filter(c=>c.method==='POST').map(c=>c.url),['/api/admin/training-adviser/engine/start','/api/admin/training-adviser/engine/stop']);
});
test('transient failure is explicit and manual refresh recovers after a backend upgrade',async()=>{
 const f=setup({missing:true});await f.ready();f.mode.missing=false;await f.ready();assert.equal(f.nodes['daksh-options'].disabled,false);
 f.mode.offline=true;await f.ready();assert.equal(f.nodes['daksh-engine-state'].textContent,'Engine status unavailable');assert.equal(f.nodes['daksh-engine-start'].disabled,true);
 f.mode.offline=false;await f.ready();assert.equal(f.nodes['daksh-engine-start'].disabled,false);
});
test('hidden Control room settings do not poll Daksh',async()=>{
 const f=setup({settings:false});await new Promise(setImmediate);assert.equal(f.calls.length,0);assert.equal(f.ticks.length,0);
});
test('pending engine command disables both buttons until confirmed status arrives',async()=>{
 let release;const gate=new Promise(resolve=>release=resolve);const f=setup({postGate:gate});await f.ready();const pending=f.nodes['daksh-engine-start'].events.click();
 assert.equal(f.nodes['daksh-engine-start'].disabled,true);assert.equal(f.nodes['daksh-engine-stop'].disabled,true);assert.equal(f.nodes['daksh-engine-state'].textContent,'Starting Daksh-AI…');
 release();await pending;assert.equal(f.nodes['daksh-engine-state'].textContent,'Daksh-AI is running');
});
