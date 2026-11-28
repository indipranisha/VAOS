(() => {
 'use strict';
 const nav=document.querySelector('.observability-jump-nav');if(!nav)return;
 const links=[...nav.querySelectorAll('a[aria-controls]')];
 function open(id){const target=document.getElementById(id);if(!target||!links.some(link=>link.getAttribute('aria-controls')===id))return;target.open=true;}
 for(const link of links){const target=document.getElementById(link.getAttribute('aria-controls'));if(!target)continue;link.addEventListener('click',()=>open(target.id));target.addEventListener('toggle',()=>link.setAttribute('aria-expanded',String(target.open)));}
 function hash(){open(window.location.hash.slice(1));}window.addEventListener('hashchange',hash);hash();
})();
