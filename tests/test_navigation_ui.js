'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const script=name=>fs.readFileSync(require('node:path').join(__dirname,'../static',name),'utf8');
function element(){return {listeners:{},addEventListener(name,fn){this.listeners[name]=fn},focus(){this.focused=true}};}
test('hardware modal loads on demand and unloads polling on close',()=>{
 const button=element(),dialog=element(),close=element(),frame={src:'about:blank',dataset:{src:'/hardware?embedded=1'}};
 dialog.showModal=()=>{dialog.open=true};dialog.close=()=>{dialog.open=false;dialog.listeners.close()};
 const nodes={'about-hardware-open':button,'about-hardware-modal':dialog,'about-hardware-close':close,'about-hardware-frame':frame};
 vm.runInNewContext(script('about_hardware.js'),{document:{getElementById:id=>nodes[id]}});
 assert.equal(frame.src,'about:blank');button.listeners.click();assert.equal(frame.src,'/hardware?embedded=1');assert.equal(dialog.open,true);
 close.listeners.click();assert.equal(frame.src,'about:blank');assert.equal(button.focused,true);
});
test('statistics section cards expand only their selected section and support deep links',()=>{
 const nodes={},links=['metrics','logs'].map(name=>{const id='obs-'+name+'-section',target=element(),link=element();target.id=id;target.open=false;nodes[id]=target;link.getAttribute=()=>id;link.setAttribute=(name,value)=>{link[name]=value};return link});
 const window={location:{hash:'#obs-logs-section'},addEventListener(){}};
 vm.runInNewContext(script('section_navigation.js'),{window,document:{querySelector:()=>({querySelectorAll:()=>links}),getElementById:id=>nodes[id]}});
 assert.equal(nodes['obs-logs-section'].open,true);assert.equal(nodes['obs-metrics-section'].open,false);
 links[0].listeners.click();nodes['obs-metrics-section'].listeners.toggle();assert.equal(links[0]['aria-expanded'],'true');
});
test('account status exposes backend identity and logout redirects only after successful revocation',async()=>{
 const nodes=Object.fromEntries(['account-menu','account-logout','account-status','account-name','account-role','account-avatar'].map(id=>[id,element()]));
 let destination=null;const requests=[];
 const fetch=async(url)=>{requests.push(url);return {ok:true,json:async()=>({username:'admin',role:'Administrator'})}};
 vm.runInNewContext(script('account_menu.js'),{fetch,AbortSignal,window:{location:{assign:value=>{destination=value}}},document:{getElementById:id=>nodes[id],addEventListener(){}}});
 await new Promise(setImmediate);assert.equal(nodes['account-name'].textContent,'admin');assert.equal(nodes['account-logout'].disabled,false);
 await nodes['account-logout'].listeners.click();assert.equal(destination,'/login');assert.equal(requests[1],'/api/admin/browser-logout');
});
test('unsupported backend disables logout with an explicit explanation',async()=>{
 const nodes=Object.fromEntries(['account-menu','account-logout','account-status'].map(id=>[id,element()]));
 vm.runInNewContext(script('account_menu.js'),{fetch:async()=>({ok:false,status:404}),AbortSignal,document:{getElementById:id=>nodes[id],addEventListener(){}}});
 await new Promise(setImmediate);assert.equal(nodes['account-logout'].disabled,true);assert.match(nodes['account-status'].textContent,/updated VAOS backend/);
});
