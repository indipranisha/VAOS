'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
function setup({training=false}={}){
 const nodes={},timers=[];const node=()=>({value:'',textContent:'',disabled:false,hidden:false,events:{},addEventListener(k,fn){this.events[k]=fn},click(){return this.events.click?.()},replaceChildren(){},append(){}});
 const get=id=>nodes[id]||(nodes[id]=node());get('sample-period').value='day';let writes=0,confirms=0;
 const fetch=async(url,o)=>{if(o.method!=='GET')writes++;const q=url.includes('?')?new URLSearchParams(url.split('?')[1]):null;return {ok:true,json:async()=>({sample_count:2,image_bytes:1024,estimated_database_bytes:4096,review_states:{pending:2},after:q?.get('after'),before:q?.get('before'),preview_token:'safe-preview',expires_at:Date.now()/1000+600,training_active:training})}};
 const window={addEventListener(){}};
 vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../static/sample_storage.js'),'utf8'),{document:{getElementById:get,body:{classList:{contains:()=>true}}},fetch,window,AbortSignal,URLSearchParams,Intl,setTimeout:f=>{timers.push(f);return timers.length},clearTimeout(){},sessionStorage:{getItem(){return null}},confirm:()=>{confirms++;return false},Option:function(){}});
 return {get,writes:()=>writes,confirms:()=>confirms};
}
test('preview is read-only, reports count/space and cancellation never submits deletion',async()=>{
 const f=setup();await f.get('sample-range-preview').click();assert.match(f.get('sample-range-summary').textContent,/2 samples/);assert.match(f.get('sample-range-summary').textContent,/image data/);assert.equal(f.get('sample-range-delete').disabled,false);
 await f.get('sample-range-delete').click();assert.equal(f.confirms(),1);assert.equal(f.writes(),0);
 f.get('sample-day').events.input();assert.equal(f.get('sample-range-delete').disabled,true);assert.match(f.get('sample-range-summary').textContent,/Preview again/);
});
test('active training disables delete and transfer after preview',async()=>{
 const f=setup({training:true});await f.get('sample-range-preview').click();assert.equal(f.get('sample-range-delete').disabled,true);assert.equal(f.get('sample-range-transfer').disabled,true);assert.match(f.get('sample-storage-status').textContent,/blocked/);assert.equal(f.writes(),0);
});
