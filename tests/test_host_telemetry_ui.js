'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../static/host_telemetry.js'),'utf8');
function setup(){
 const node=()=>({textContent:'',children:[],append(...v){this.children.push(...v)},replaceChildren(...v){this.children=v}});
 const elements=Object.fromEntries(['host-platform','host-telemetry','host-telemetry-status'].map(id=>[id,node()]));elements['host-platform'].textContent='Detecting hardware';
 const context={window:{},document:{getElementById:id=>elements[id]||null,createElement:node}};
 vm.runInNewContext(source,context);return {ui:context.window.VaosHostTelemetry,elements};
}
test('host telemetry renders only available finite counters for the detected OS',()=>{
 const {ui,elements}=setup();ui.render({host_os:'Darwin',host_architecture:'arm64',process_memory_mb:123,process_threads:8,swap_used_gb:null,disk_read_mb_s:NaN,battery_percent:80,battery_charging:true,temperature_sensors:[{source:'CPU',label:'Package',temperature_c:50},{temperature_c:Infinity}]});
 assert.equal(elements['host-platform'].textContent,'Darwin · arm64');
 const rows=elements['host-telemetry'].children.map(row=>row.children.map(n=>n.textContent));
 assert.deepEqual(rows,[['VAOS memory','123 MB'],['VAOS threads','8'],['Battery','80% · Plugged in'],['CPU · Package','50°C']]);
 assert.match(elements['host-telemetry-status'].textContent,/4 available counters/);
});
test('unavailable telemetry is explicit and preserves the last successful readings',()=>{
 const {ui,elements}=setup();ui.render({host_os:'Linux',process_threads:4});const rows=elements['host-telemetry'].children;ui.unavailable();
 assert.equal(elements['host-telemetry'].children,rows);assert.match(elements['host-telemetry-status'].textContent,/last successful refresh/);
 const fresh=setup();fresh.ui.unavailable();assert.equal(fresh.elements['host-platform'].textContent,'Unavailable');
});
test('empty metrics do not invent counters and sensor text is assigned as text',()=>{
 const {ui,elements}=setup();ui.render({});assert.equal(elements['host-telemetry'].children.length,0);assert.match(elements['host-telemetry-status'].textContent,/No host counters/);
 ui.render({temperature_sensors:[{source:'<img onerror=alert(1)>',label:'sensor',temperature_c:45}]});assert.equal(elements['host-telemetry'].children[0].children[0].textContent,'<img onerror=alert(1)> · sensor');
});
