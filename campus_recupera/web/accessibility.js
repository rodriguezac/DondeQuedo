'use strict';
// Shared focus/error behavior, with explicit Tab wrapping across webviews.
window.DQA11y={
 trapTab(dialog,event){
  if(event.key!=='Tab')return;
  const controls=[...dialog.querySelectorAll('a[href],button,input:not([type="hidden"]),textarea,select,[tabindex]:not([tabindex="-1"])')].filter(el=>!el.disabled&&!el.matches(':disabled')&&el.getClientRects().length);
  const first=controls[0],last=controls[controls.length-1];
  if(!first){event.preventDefault();this.focus(dialog);return;}
  const active=document.activeElement;
  if(event.shiftKey&&(active===first||!controls.includes(active))){event.preventDefault();last.focus();}
  else if(!event.shiftKey&&(active===last||!dialog.contains(active))){event.preventDefault();first.focus();}
 },
 focus(element){if(!element)return;element.setAttribute('tabindex','-1');element.focus({preventScroll:true});},
 focusHeading(container){this.focus(container?.querySelector('h1'));},
 status(element,text){if(element&&element.textContent!==text)element.textContent=text;},
 error(element,message){element.textContent=message;this.focus(element);},
 openDialog(dialog){
  if(dialog.open)return;
  const origin=document.activeElement;
  dialog.addEventListener('close',()=>requestAnimationFrame(()=>{
   if(document.querySelector('dialog[open]'))return;
   if(origin?.isConnected&&!origin.closest('[hidden],dialog:not([open])')&&!origin.disabled)origin.focus({preventScroll:true});
   else this.focus(document.querySelector('main section:not([hidden]) h1')||document.querySelector('main h1'));
  }),{once:true});
  dialog.showModal();this.focus(dialog.querySelector('h2'));
 }
};
document.addEventListener('DOMContentLoaded',()=>{
 document.querySelectorAll('main').forEach(main=>main.setAttribute('tabindex','-1'));
 document.querySelectorAll('form').forEach(form=>{
  const error=form.querySelector('[role="alert"]');
  if(error){form.setAttribute('aria-describedby',error.id);error.setAttribute('tabindex','-1');}
  form.addEventListener('invalid',event=>{event.target.setAttribute('aria-invalid','true');},true);
  form.addEventListener('input',event=>{if(event.target.validity?.valid)event.target.removeAttribute('aria-invalid');});
  form.addEventListener('reset',()=>form.querySelectorAll('[aria-invalid]').forEach(input=>input.removeAttribute('aria-invalid')));
 });
 document.querySelector('[data-view="reports"]')?.setAttribute('aria-current','page');
});

document.addEventListener('keydown',event=>{const dialog=document.querySelector('dialog[open]');if(dialog)window.DQA11y.trapTab(dialog,event);});
