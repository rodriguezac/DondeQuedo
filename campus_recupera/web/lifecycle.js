'use strict';
let notificationTimer,notificationMutation=false,notificationVersion=0,dismissedNotification=null,notificationPage=1,notificationItems=[],notificationMeta=null;
const NOTICES_PER_PAGE=6;
function renderNotificationsList(){
 const totalPages=Math.max(1,notificationMeta?.total_pages||1);
 if(notificationPage>totalPages)notificationPage=totalPages;
 if(notificationPage<1)notificationPage=1;
 const start=(notificationPage-1)*NOTICES_PER_PAGE;
 const visible=notificationItems;
 $('#notification-list').innerHTML=visible.length?visible.map(item=>`<article class="notice-card ${item.read_at?'notice-read':''}"><button type="button" class="notice-delete" data-dismiss-notice="${item.id}" aria-label="Eliminar aviso: ${escapeHTML(item.title)}" title="Eliminar aviso"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true" focusable="false"><path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 10v7M14 10v7" stroke-linecap="round" stroke-linejoin="round"/></svg></button><span class="eyebrow">${item.read_at?'LEÍDO':'NUEVO'}</span><h2>${escapeHTML(item.title)}</h2><p>${escapeHTML(item.message)}</p><time>${escapeHTML(new Intl.DateTimeFormat('es-PA',{dateStyle:'medium',timeStyle:'short',timeZone:'America/Panama'}).format(new Date(item.created_at)))}</time><button type="button" class="button secondary" data-notice="${item.id}" data-notice-target="${escapeHTML(item.target_path)}" data-notice-type="${escapeHTML(item.type||'')}">Ver detalles</button></article>`).join(''):empty('Las buenas noticias llegan aquí','Te avisaremos cuando termine una búsqueda o cambie el estado de una reclamación.');
 const nav=$('#notifications-pagination');
 if(typeof renderPagination==='function'){
  renderPagination(nav,{page:notificationPage,totalPages,totalItems:notificationMeta?.total||0,pageSize:NOTICES_PER_PAGE,attr:'data-notices-page'});
 }else if(nav){
  if(totalPages<=1){nav.hidden=true;nav.innerHTML='';}
  else{
   nav.hidden=false;
   nav.innerHTML=`<div class="pagination-controls"><button type="button" class="button secondary page-btn" data-notices-page="${notificationPage-1}" ${notificationPage<=1?'disabled':''}>Anterior</button><span class="page-summary">Página ${notificationPage} de ${totalPages}</span><button type="button" class="button secondary page-btn" data-notices-page="${notificationPage+1}" ${notificationPage>=totalPages?'disabled':''}>Siguiente</button></div>`;
  }
 }
}
async function setNotificationPage(page){
 if(notificationMutation||!Number.isInteger(page)||page<1)return;
 notificationPage=page;
 await loadNotifications({force:true});
 DQA11y.focus($('#notifications-pagination').querySelector('[aria-current="page"]')||$('#notification-status'));
}
async function loadNotifications({force=false,reset=false}={}){
 if(!state.user||(notificationMutation&&!force))return;
 const version=++notificationVersion;
 const params=new URLSearchParams({page:String(notificationPage),page_size:String(NOTICES_PER_PAGE)});
 if(!reset&&notificationPage>1&&notificationMeta?.snapshot)params.set('snapshot',notificationMeta.snapshot);
 try{const result=await api('/api/notifications?'+params);if(version!==notificationVersion)return;$('#notification-count').textContent=result.unread_count?String(result.unread_count):'';document.querySelector('[data-view=notifications]').setAttribute('aria-label',`Avisos: ${result.unread_count} sin leer`);DQA11y.status($('#notification-status'),`${result.unread_count} avisos sin leer.`);
 if(!force&&$('#notification-list').contains(document.activeElement))return;
 notificationItems=result.items||[];notificationMeta=result;notificationPage=result.page||1;
 renderNotificationsList();
 }catch(error){if(state.view==='notifications')toast(error.message);}
}
async function changeNotification(id,action){
 if(notificationMutation)return;
 notificationMutation=true;notificationVersion++;
 try{
  await api('/api/notifications/'+id+'/'+action,{method:'POST'});
  dismissedNotification=action==='dismiss'?id:null;
  $('#notification-feedback').hidden=!dismissedNotification;
  await loadNotifications({force:true,reset:true});
  DQA11y.status($('#notification-status'),action==='dismiss'?'Aviso eliminado. Puedes deshacer la acción.':'Aviso restaurado.');
  DQA11y.focus(action==='dismiss'?$('#notification-undo'):$('#notification-list').querySelector('[data-dismiss-notice]')||$('#notification-status'));
 }catch(error){toast(error.message);}
 finally{notificationMutation=false;}
}
$('#notification-undo').addEventListener('click',async event=>{if(!dismissedNotification)return;event.target.disabled=true;try{await changeNotification(dismissedNotification,'restore');}finally{event.target.disabled=false;}});
async function loadMetrics(){
 if(!isStaff())return;
 try{const result=await api('/api/metrics');const values=[['Pérdidas reportadas',result.lost_reports],['Hallazgos reportados',result.found_reports],['Pares recuperados',result.paired_returns],['Entregas sin pérdida vinculada',result.unpaired_returns],['Pérdidas recuperadas',result.recovery_rate===null?'Sin datos':result.recovery_rate+'%'],['Tiempo mediano de recuperación',result.median_recovery_hours===null?'Sin datos':result.median_recovery_hours+' h']];$('#metrics-content').innerHTML=values.map(([label,value])=>`<article class="metric-card"><span>${escapeHTML(label)}</span><strong>${escapeHTML(value)}</strong></article>`).join('');
 }catch(error){$('#metrics-content').innerHTML=empty('No pudimos cargar los indicadores',error.message);}
}
async function openLinkDialog(claimId){
 const claim=state.claims.find(item=>item.id===claimId);if(!claim)return;
 try{const result=await api('/api/claims/'+claimId+'/recovery-candidates');$('#link-claim-id').value=claimId;$('#link-found-id').value=claim.report_id;$('#link-object-title').textContent=claim.report_title;$('#link-error').textContent='';$('#link-lost-id').innerHTML=result.items.map(item=>`<option value="${item.id}">${escapeHTML(item.title)} · ${dateLabel(item.event_date)}</option>`).join('');$('#link-submit').disabled=!result.items.length;$('#link-guidance').textContent=result.items.length?'Selecciona la pérdida de la persona cuya reclamación aprobaste. Ambos reportes se cerrarán al registrar la entrega.':'Esta persona todavía no tiene un reporte de pérdida abierto disponible. Puedes registrar la entrega sin vínculo; se contará por separado.';DQA11y.openDialog($('#link-dialog'));}
 catch(error){toast(error.message);}
}
async function openNotificationTarget(path,type=''){
 const destination=new URL(path,location.origin);
 if(destination.origin!==location.origin||destination.pathname!=='/app')throw new Error('Destino no permitido');
 if(destination.searchParams.has('object')){setView('reports');await showDetail(destination.searchParams.get('object'));}
 else if(destination.searchParams.get('view')==='matches'){state.matchSource=destination.searchParams.get('source')||'';setView('matches');}
 else{
  const claimId=destination.searchParams.get('claim');
  if(claimId&&typeof isStaff==='function'&&isStaff()&&Array.isArray(state.claims)){
   const target=state.claims.find(c=>c.id===claimId);
   if(target&&typeof setClaimFilter==='function'){state.claimFilter=target.status==='pending'?'pending':target.status==='approved'?'approved':'history';state.claimFilterChosen=true;}
  }
  setView('claims');
  if(type==='claim.returned'){
   if(typeof celebrateNewReturns==='function')celebrateNewReturns(true);
   else if(typeof launchConfetti==='function')launchConfetti();
   if(typeof toast==='function')toast('¡Qué alegría! Tu objeto volvió contigo.');
  }
 }
}
document.addEventListener('click',async event=>{
 const pageBtn=event.target.closest('[data-notices-page]');if(pageBtn&&!pageBtn.disabled){setNotificationPage(Number(pageBtn.dataset.noticesPage));return;}
 const remove=event.target.closest('[data-dismiss-notice]');if(remove){remove.disabled=true;try{await changeNotification(remove.dataset.dismissNotice,'dismiss');}finally{remove.disabled=false;}return;}
 const notice=event.target.closest('[data-notice]');if(notice){notice.disabled=true;try{await api('/api/notifications/'+notice.dataset.notice+'/read',{method:'POST'});if(notice.dataset.noticeType==='claim.returned'&&typeof load==='function')await load();await openNotificationTarget(notice.dataset.noticeTarget,notice.dataset.noticeType||'');await loadNotifications();}catch(error){toast(error.message);}finally{notice.disabled=false;}return;}
 const link=event.target.closest('[data-link-claim]');if(link)await openLinkDialog(link.dataset.linkClaim);
});
$('#verification-request').addEventListener('click',async event=>{event.target.disabled=true;try{const result=await api('/api/auth/request-verification',{method:'POST'});$('#verification-result').textContent=result.message;}catch(error){$('#verification-result').textContent=error.message;}finally{event.target.disabled=false;}});
$('#link-form').addEventListener('submit',async event=>{event.preventDefault();$('#link-submit').disabled=true;try{await api('/api/report-links',{method:'POST',body:JSON.stringify({lost_report_id:$('#link-lost-id').value,found_report_id:$('#link-found-id').value})});$('#link-dialog').close();await load();toast('Reportes vinculados. Ambos se cerrarán al registrar la entrega.');}catch(error){DQA11y.error($('#link-error'),error.message);}finally{$('#link-submit').disabled=false;}});
async function initLifecycle(){
 if(!state.user)return;
 $('#metrics-nav').hidden=!isStaff();$('#verification-request').hidden=state.user.email_verified;
 await loadNotifications();clearInterval(notificationTimer);notificationTimer=setInterval(()=>{if(!document.hidden&&state.user)loadNotifications();},20000);
 try{const config=await api('/api/auth/config');$('#account-mail-mode').textContent=config.mail?.transport==='local'?'Modo de desarrollo: los mensajes de verificación, recuperación y coincidencias se guardan en un buzón local privado. No se envía correo externo.':'';
 for(const provider of ['google','microsoft']){const button=$('#link-'+provider);button.hidden=config.providers?.[provider]!==true;button.disabled=button.hidden;button.addEventListener('click',()=>location.assign('/api/auth/oauth/'+provider+'/start?link=1'));}
 $('#provider-links').hidden=!['google','microsoft'].some(provider=>config.providers?.[provider]===true);
 }catch(error){$('#provider-links').hidden=true;}
}
