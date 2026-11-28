(() => {
 'use strict';
 const menu=document.getElementById('account-menu'),button=document.getElementById('account-logout'),status=document.getElementById('account-status');if(!menu||!button)return;
 async function identity(){try{const r=await fetch('/api/admin/account',{credentials:'same-origin',cache:'no-store',signal:AbortSignal.timeout(6000)});if(!r.ok){if(r.status===404)throw Error('Account controls require the updated VAOS backend.');throw Error('Sign in again to use account controls.');}const d=await r.json();document.getElementById('account-name').textContent=d.username;document.getElementById('account-role').textContent=d.role;document.getElementById('account-avatar').textContent=d.username.slice(0,1).toUpperCase();button.disabled=false;}catch(e){status.textContent=e.message;button.disabled=true;}}
 button.addEventListener('click',async()=>{button.disabled=true;try{const r=await fetch('/api/admin/browser-logout',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:'{}',signal:AbortSignal.timeout(10000)});if(!r.ok)throw Error('Could not log out. Try again.');window.location.assign('/login');}catch(e){status.textContent=e.message;button.disabled=false;}});
 menu.addEventListener('keydown',e=>{if(e.key==='Escape'){menu.open=false;menu.querySelector('summary').focus();}});
 document.addEventListener('click',e=>{if(menu.open&&!menu.contains(e.target))menu.open=false;});identity();
})();
