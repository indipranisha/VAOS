'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync(require('node:path').join(__dirname,'../static/release_updates.js'),'utf8');
function fixture(payload){
 const calls=[],listeners=new Map(),status={textContent:''},button={disabled:false,addEventListener:(name,handler)=>listeners.set(name,handler)};
 const document={getElementById:id=>id==='release-check-status'?status:id==='check-releases'?button:null};
 vm.runInNewContext(source,{document,AbortSignal,fetch:async(path,options)=>{calls.push({path,options});return {ok:true,json:async()=>payload};}});
 return {calls,listeners,status,button};
}
const settle=()=>new Promise(resolve=>setImmediate(resolve));
test('manual About check bypasses cache while automatic checks use the cached route',async()=>{
 const f=fixture({status:'ok',update_available:false});await settle();
 assert.equal(f.calls[0].path,'/api/admin/releases');
 await f.listeners.get('click')();
 assert.equal(f.calls[1].path,'/api/admin/releases?refresh=true');
 assert.equal(f.calls[1].options.credentials,'same-origin');
 assert.equal(f.button.disabled,false);
 assert.match(f.status.textContent,/No newer stable release/);
});
test('rate limiting has an actionable message instead of a generic connectivity error',async()=>{
 const f=fixture({status:'rate_limited',update_available:false});await settle();
 assert.match(f.status.textContent,/rate-limited/);assert.match(f.status.textContent,/try again shortly/);
 assert.equal(f.button.disabled,false);
});
