/* Hardware-page counters. Uses existing status metrics and never starts inference. */
(() => {
 'use strict';
 const $=id=>document.getElementById(id);
 function render(metrics={}) {
  const target=$('host-telemetry');if(!target)return;
  $('host-platform').textContent=[metrics.host_os,metrics.host_architecture].filter(Boolean).join(' · ')||'Host';
  const rows=[];
  const add=(label,key,unit)=>{if(typeof metrics[key]==='number'&&Number.isFinite(metrics[key]))rows.push([label,`${metrics[key]}${unit?' '+unit:''}`]);};
  add('VAOS memory','process_memory_mb','MB');add('VAOS threads','process_threads','');add('Swap used','swap_used_gb','GB');
  add('Disk used','disk_used_percent','%');add('Disk read','disk_read_mb_s','MB/s');add('Disk write','disk_write_mb_s','MB/s');
  add('Network upload','network_upload_mb_s','MB/s');add('Network download','network_download_mb_s','MB/s');
  if(typeof metrics.battery_percent==='number'&&Number.isFinite(metrics.battery_percent))rows.push(['Battery',`${metrics.battery_percent}% · ${metrics.battery_charging?'Plugged in':'On battery'}`]);
  for(const sensor of Array.isArray(metrics.temperature_sensors)?metrics.temperature_sensors:[]){if(sensor&&typeof sensor.temperature_c==='number'&&Number.isFinite(sensor.temperature_c))rows.push([[sensor.source,sensor.label].filter(Boolean).join(' · '),`${sensor.temperature_c}°C`]);}
  target.replaceChildren(...rows.map(([label,value])=>{const item=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value;item.append(dt,dd);return item;}));
  $('host-telemetry-status').textContent=rows.length?`Updated ${new Date().toLocaleTimeString()} · ${rows.length} available counters`:'No host counters are available from this service.';
 }
 function unavailable(){const platform=$('host-platform');if(platform&&platform.textContent==='Detecting hardware')platform.textContent='Unavailable';const status=$('host-telemetry-status');if(status)status.textContent='Host telemetry unavailable. Any previous readings are from the last successful refresh.';}
 window.VaosHostTelemetry={render,unavailable};
})();
