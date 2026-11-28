(() => {
 'use strict';
 const button=document.getElementById('about-hardware-open'),dialog=document.getElementById('about-hardware-modal'),frame=document.getElementById('about-hardware-frame');if(!button||!dialog||!frame)return;
 button.addEventListener('click',()=>{frame.src=frame.dataset.src;dialog.showModal();});
 document.getElementById('about-hardware-close').addEventListener('click',()=>dialog.close());
 dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close();});
 dialog.addEventListener('close',()=>{frame.src='about:blank';button.focus();});
})();
