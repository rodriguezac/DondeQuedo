'use strict';
// Opt-in QA only. Uses the locally vendored axe-core 4.14.1 (MPL-2.0).
// Reports selectors and rule summaries, never DOM HTML, values, queries or fragments.
if(new URLSearchParams(location.search).get('a11y')==='1'){
 const panel=document.createElement('aside');panel.id='a11y-audit';panel.setAttribute('aria-label','Inspección de accesibilidad');
 panel.style.cssText='position:relative;margin:24px;padding:20px;border:2px solid #161615;background:#fff;color:#161615;z-index:100';
 const button=document.createElement('button');button.type='button';button.textContent='Ejecutar auditoría de accesibilidad';button.className='button secondary';
 const status=document.createElement('p');status.setAttribute('role','status');status.textContent='Inspección local opcional. Alt+Mayús+A permite auditar también un diálogo abierto. No se envían datos a terceros.';
 const output=document.createElement('pre');output.id='a11y-report';output.style.cssText='white-space:pre-wrap;overflow-wrap:anywhere';
 panel.append(button,status,output);document.body.append(panel);
 const audit=async()=>{
  if(button.disabled)return;
  button.disabled=true;status.textContent='Comprobando accesibilidad…';
  try{
   if(!window.axe)await new Promise((resolve,reject)=>{const script=document.createElement('script');script.src='/a11y/axe.min.js';script.onload=resolve;script.onerror=()=>reject(new Error('No se pudo cargar axe local.'));document.head.append(script);});
   const result=await axe.run({exclude:[['#a11y-audit']]},{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
   const summarize=item=>({id:item.id,impact:item.impact,help:item.help,helpUrl:item.helpUrl,nodes:item.nodes.map(node=>({target:node.target,failureSummary:node.failureSummary||null}))});
   const report={engine:result.testEngine,checked_at:result.timestamp,path:location.pathname,violations:result.violations.map(summarize),incomplete:result.incomplete.map(summarize),passes:result.passes.length,inapplicable:result.inapplicable.length};
   output.textContent=JSON.stringify(report,null,2);status.textContent=`Auditoría terminada: ${report.violations.length} reglas con incidencias; ${report.incomplete.length} requieren revisión manual.`;
  }catch(error){status.textContent=error.message;}finally{button.disabled=false;}
 };
 button.addEventListener('click',audit);
 document.addEventListener('keydown',event=>{if(event.altKey&&event.shiftKey&&event.code==='KeyA'){event.preventDefault();audit();}});
}
