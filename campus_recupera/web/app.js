'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const state = {user:null,csrf:'',view:'reports',kind:'all',reports:[],mine:[],claims:[],selected:null,returnId:null,generation:0,ai:{available:false},matchSource:'',matchRun:null,matchStarting:false,pollTimer:null};
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const statusNames = {pending:'Pendiente de revisión',approved:'Aprobada · lista para entrega',rejected:'No aprobada',returned:'Devuelto',open:'Abierto'};
const isStaff = () => state.user?.role === 'custodian';
const profile = () => isStaff() ? 'custodian' : state.user?.profile || 'student';
const dateLabel = value => new Intl.DateTimeFormat('es-PA',{day:'numeric',month:'short'}).format(new Date(value+'T12:00:00'));
const localDate = () => new Intl.DateTimeFormat('en-CA',{timeZone:'America/Panama',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
let toastTimer;
function toast(message){$('#toast').textContent=message;$('#toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>{$('#toast').hidden=true;},5200);}
function loginRedirect(){location.assign('/login?next='+encodeURIComponent(location.pathname+location.search));}
async function api(path,options={}){
  const method=(options.method||'GET').toUpperCase();
  const headers={'Content-Type':'application/json',...options.headers};
  if(method!=='GET'&&method!=='HEAD')headers['X-CSRF-Token']=state.csrf;
  const response=await fetch(path,{...options,credentials:'same-origin',headers});
  let body;
  try{body=await response.json();}catch(error){throw new Error('No se pudo leer la respuesta del servidor.');}
  if(response.status===401){loginRedirect();throw new Error('Tu sesión terminó. Inicia sesión para continuar.');}
  if(!response.ok)throw new Error(body.error||'No se pudo completar la solicitud.');
  return body;
}
const shapes = {
  bottle: '<ellipse cx="85" cy="137" rx="36" ry="5" fill="#c8d6dd"/><rect x="62" y="32" width="46" height="104" rx="17" fill="#4569f5" stroke="#173bbf" stroke-width="2"/><path d="M71 32V21h28v11" fill="#161615" stroke="#161615" stroke-width="2"/><rect x="68" y="16" width="34" height="9" rx="3" fill="#343430"/><path d="M72 52v55" stroke="#b4c4ff" stroke-width="4"/><path d="M63 45h44M63 120h44" stroke="#244cf0" stroke-width="2"/>',
  headphones: '<ellipse cx="87" cy="134" rx="47" ry="5" fill="#c8c7d3"/><rect x="39" y="66" width="94" height="63" rx="24" fill="#ee9dc1" stroke="#a5517c" stroke-width="2"/><path d="M39 87h94" stroke="#b96090" stroke-width="2"/><rect x="76" y="109" width="19" height="3" rx="1" fill="#fff5fd"/><path d="M58 60V42c0-13 18-13 18 0v21M102 60V42c0-13 18-13 18 0v21" fill="#f2abc9" stroke="#a5517c" stroke-width="3"/><circle cx="67" cy="38" r="8" fill="#cd77a1"/><circle cx="111" cy="38" r="8" fill="#cd77a1"/>',
  book: '<ellipse cx="86" cy="139" rx="43" ry="5" fill="#cdd7be"/><path d="M46 28h76v110H46z" fill="#f57359" stroke="#a43f2a" stroke-width="2"/><path d="M56 28v110M61 134h61" stroke="#a43f2a" stroke-width="2"/><rect x="68" y="49" width="42" height="28" rx="2" fill="#fff8dd"/><path d="M77 59h23M77 66h17" stroke="#a45d46" stroke-width="2"/><path d="M115 30v24l-7-5-7 5V30" fill="#244cf0"/><path d="M41 39h10M41 51h10M41 63h10M41 75h10M41 87h10M41 99h10M41 111h10M41 123h10" stroke="#33332c" stroke-width="2"/>',
  keys: '<ellipse cx="85" cy="135" rx="47" ry="5" fill="#dcd3bd"/><circle cx="81" cy="48" r="25" fill="none" stroke="#9d9b91" stroke-width="6"/><path d="m68 67-22 51 12 6 5-11 8 3 5-11-8-4 12-28" fill="#c9c4ab" stroke="#8d8977" stroke-width="2"/><path d="m91 68 13 51 15-4-2-11-8 1-2-9 8-3-8-28" fill="#c8b779" stroke="#988652" stroke-width="2"/><path d="M77 75h29v39H77z" fill="#ff6c25" stroke="#bd4816" stroke-width="2"/><circle cx="92" cy="83" r="3" fill="#ffe2bd"/>',
  bag: '<ellipse cx="86" cy="138" rx="47" ry="5" fill="#cfcac2"/><path d="M53 52c0-32 66-32 66 0v78H53z" fill="#6a76c9" stroke="#35458b" stroke-width="2"/><path d="M71 30v-9h30v9" fill="none" stroke="#35458b" stroke-width="5"/><rect x="62" y="76" width="48" height="43" rx="8" fill="#9ca3ed" stroke="#505caa" stroke-width="2"/><path d="M69 88h34M61 53c0-20 49-20 49 0" fill="none" stroke="#35458b" stroke-width="2"/><path d="M44 70h10v54H44zM118 70h10v54h-10z" fill="#505caa"/><path d="M86 89v8" stroke="#e3ded1" stroke-width="3"/>',
  other: '<path d="m35 56 50-26 50 26-50 26z" fill="#c5d4bd" stroke="#69806a" stroke-width="2"/><path d="M35 56v63l50 25V82z" fill="#a7bda0" stroke="#69806a" stroke-width="2"/><path d="M85 82v62l50-25V56z" fill="#8faa87" stroke="#69806a" stroke-width="2"/><path d="m60 43 48 25v28l-14 7V75L47 49" fill="#e7e0c3"/>',
};
function illustration(category,extra=''){
  const key=category==='Botellas'?'bottle':category==='Tecnología'?'headphones':category==='Libros y útiles'?'book':category==='Llaves'?'keys':category==='Bolsos'?'bag':'other';
  const style={bottle:'botellas',headphones:'tecnologia',book:'libros',keys:'llaves',bag:'bolsos',other:'otros'}[key];
  return `<div class="object-visual ${style} ${extra}"><svg viewBox="0 0 170 160" aria-hidden="true">${shapes[key]}</svg><span class="illustration-label">SIN FOTOGRAFÍA · ILUSTRACIÓN</span></div>`;
}
function photoURL(photo){return photo&&/^[a-f0-9]{32}$/.test(photo.id)?'/api/photos/'+photo.id:'';}
function visual(report,extra=''){
  const first=(report.photos||[]).find(photo=>photoURL(photo));
  return first?`<div class="object-visual report-photo ${extra}"><img src="${photoURL(first)}" alt="Fotografía de ${escapeHTML(report.title)}" loading="lazy"></div>`:illustration(report.category,extra);
}
function empty(title,description){return `<div class="empty-state"><h2>${escapeHTML(title)}</h2><p>${escapeHTML(description)}</p></div>`;}
function setView(view){
  state.view=view;
  for(const name of ['reports','matches','claims','about','notifications','metrics'])$(`#${name}-view`).hidden=name!==view;
  all('.nav-item').forEach(button=>{const active=button.dataset.view===view;button.classList.toggle('active',active);if(active)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');});
  DQA11y.focusHeading($(`#${view}-view`));
  $('#breadcrumb-current').textContent=view==='reports'?'Objetos perdidos y encontrados':view==='claims'?(isStaff()?'Panel del responsable':'Mis reclamaciones'):view==='matches'?'Coincidencias':'Sobre el proyecto';
  if(view!=='matches')clearTimeout(state.pollTimer);
  if(view==='claims')renderClaims();
  if(view==='matches')openMatches();
  if(view==='notifications'){loadNotifications();$('#breadcrumb-current').textContent='Avisos';}
  if(view==='metrics'){loadMetrics();$('#breadcrumb-current').textContent='Indicadores';}
}
function renderProfile(){
  const variants={
    student:{title:'Sigue <em>la pista.</em>',description:'Tu próximo reencuentro puede estar en estos reportes.',hero:'Lo perdiste.<br><em>No lo des por perdido.</em>',copy:'Una botella, unos audífonos, un cuaderno con mil apuntes. Quizás alguien ya encontró lo que buscas.',action:'Registrar un objeto'},
    finder:{title:'Alguien <em>lo busca.</em>',description:'Lo que encontraste puede ser justo lo que alguien extraña.',hero:'Un hallazgo.<br><em>Una buena noticia.</em>',copy:'No sabes de quién es, pero puedes ayudar a que vuelva. Comparte el hallazgo y conecta las pistas.',action:'Registrar un hallazgo'},
    custodian:{title:'Cada objeto,<br><em>de vuelta.</em>',description:'Revisa las solicitudes y acompaña el último paso del reencuentro.',hero:'La comunidad conecta.<br><em>Tú cierras la historia.</em>',copy:'Cada entrega empieza con una buena revisión. Consulta la evidencia privada y registra la devolución en tu panel.',action:'Registrar un objeto'}
  };
  const selected=variants[profile()];
  $('#reports-heading').innerHTML=selected.title;$('#reports-subtitle').textContent=selected.description;
  $('#profile-hero-heading').innerHTML=selected.hero;$('#profile-hero-description').textContent=selected.copy;
  $('#new-report-label').textContent=selected.action;document.body.dataset.profile=profile();
  $('#account-name').textContent=state.user?.name||'';
  const selector=$('#role');
  if(isStaff()){selector.innerHTML='<option value="custodian">Personal responsable</option>';selector.disabled=true;}
  selector.value=profile();
  $('#email-verification-note').textContent=state.user?.email_verified?'Tu correo figura como verificado.':'Tu correo está pendiente de verificación. Solicita el enlace para confirmarlo.';
}
function renderReports(){
  const query=$('#search').value.trim().toLocaleLowerCase('es'),category=$('#category').value;
  const source=state.kind==='mine'?state.mine:state.reports;
  const reports=source.filter(report=>(['all','mine'].includes(state.kind)||report.kind===state.kind)&&(!category||report.category===category)&&(!query||[report.title,report.description,report.location].some(value=>value.toLocaleLowerCase('es').includes(query))));
  $('#stat-open').textContent=state.reports.filter(r=>r.status==='open').length;
  $('#stat-found').textContent=state.reports.filter(r=>r.kind==='found'&&r.status==='open').length;
  $('#stat-returned').textContent=state.reports.filter(r=>r.status==='returned'&&r.kind==='found').length;
  $('#result-count').textContent=`${reports.length} ${reports.length===1?'reporte':'reportes'}`;
  $('#reports-grid').innerHTML=reports.length?reports.map(report=>`<button class="report-card" data-report="${escapeHTML(report.id)}">${visual(report).replace('</div>',`<span class="object-kind ${report.kind==='lost'?'lost':''}">${report.kind==='lost'?'Perdido':'Encontrado'}</span></div>`)}<div class="card-body"><div class="card-category">${escapeHTML(report.category)}</div><h3 class="card-title">${escapeHTML(report.title)}</h3><p class="card-description">${escapeHTML(report.description)}</p><div class="card-meta"><span>${escapeHTML(report.location)}</span><time datetime="${escapeHTML(report.event_date)}">${dateLabel(report.event_date)}</time></div></div>${report.status==='returned'?'<span class="card-returned">Devuelto a su propietario</span>':''}</button>`).join(''):empty(state.kind==='mine'?'Tus historias empiezan aquí':'No hay reportes con esos filtros',state.kind==='mine'?'Registra un objeto perdido o un hallazgo para empezar.':'Prueba otra palabra, lugar o categoría.');
}
function renderClaims(){
  $('#claims-nav-label').textContent=isStaff()?'Panel del responsable':'Mis reclamaciones';
  $('#claims-heading').innerHTML=isStaff()?'Entregas <em>con cuidado.</em>':'Tus <em>reencuentros.</em>';
  $('#claims-subtitle').textContent=isStaff()?'Revisa la evidencia y acompaña el último paso del reencuentro.':'Consulta el estado de tu solicitud y sus próximos pasos.';
  $('#claims-guidance').textContent=isStaff()?'La aprobación confirma la revisión. Registra la devolución solo después de verificar y entregar el objeto.':'Tus detalles de propiedad son privados. El personal responsable revisará tu solicitud antes de coordinar la entrega.';
  $('#claims-list').innerHTML=state.claims.length?state.claims.map(claim=>`<article class="claim-row"><div class="claim-row-head"><div><h2>${escapeHTML(claim.report_title)}</h2><span class="muted">${escapeHTML(claim.report_location)}</span></div><span class="status ${escapeHTML(claim.status)}">${statusNames[claim.status]||'Estado no disponible'}</span></div><div class="claim-evidence"><strong>EVIDENCIA PRIVADA</strong>${escapeHTML(claim.evidence)}</div><div class="muted">Solicitud ${escapeHTML(claim.id.slice(0,8))} · ${new Intl.DateTimeFormat('es-PA',{timeZone:'America/Panama',day:'numeric',month:'short'}).format(new Date(claim.created_at))}</div>${isStaff()&&claim.status==='pending'?`<div class="claim-actions"><button class="button primary" data-review="${claim.id}" data-decision="approved">Aprobar reclamación</button><button class="button secondary" data-review="${claim.id}" data-decision="rejected">No aprobar</button></div>`:''}${isStaff()&&claim.status==='approved'?`<div class="claim-actions">${claim.linked_lost_report_id?'<p class="linked-note">Hay una pérdida vinculada. Al registrar la entrega se cerrarán ambos reportes.</p>':'<button class="button secondary" data-link-claim="'+claim.id+'">Vincular reporte de pérdida</button>'}<button class="button primary" data-return="${claim.id}">Registrar devolución</button></div>`:''}${!isStaff()&&claim.status==='approved'?'<p class="form-note">Tu solicitud fue aprobada. Coordina la entrega con el personal responsable.</p>':''}</article>`).join(''):empty(isStaff()?'No hay solicitudes por revisar':'Todavía no tienes reclamaciones',isStaff()?'Las nuevas solicitudes aparecerán aquí.':'Si encuentras tu objeto entre los reportes, abre su detalle para reclamarlo.');
}
async function load(){
  const generation=++state.generation;
  try{
    const [reports,mine,claims,ai]=await Promise.all([api('/api/reports'),api('/api/me/reports'),api('/api/claims'),api('/api/ai/status').catch(()=>({available:false}))]);
    if(generation!==state.generation)return;
    state.reports=reports.items;state.mine=mine.items;state.claims=claims.items;state.ai=ai;
    renderReports();renderClaims();renderMatchControls();
    if(state.view==='matches')await openMatches(state.matchSource);
    if(typeof loadNotifications==='function')await loadNotifications();
  }catch(error){if(generation!==state.generation)return;$('#reports-grid').innerHTML=empty('No pudimos cargar los reportes',error.message);$('#claims-list').innerHTML=empty('No pudimos cargar las solicitudes',error.message);toast(error.message);}
}
async function showDetail(id){
  try{
    const report=await api('/api/reports/'+encodeURIComponent(id));
    state.selected=report;
    const alreadyClaimed=state.claims.some(c=>c.report_id===id&&c.claimant_id===state.user.id&&c.status!=='rejected');
    const canClaim=report.kind==='found'&&report.status==='open'&&!isStaff()&&!report.can_manage&&!alreadyClaimed;
    const photos=(report.photos||[]).filter(photo=>photoURL(photo));
    const gallery=photos.length?`<div class="photo-gallery">${photos.map(photo=>`<img src="${photoURL(photo)}" alt="Fotografía del objeto ${escapeHTML(report.title)}" loading="lazy">`).join('')}</div>`:illustration(report.category,'detail-visual');
    $('#detail-content').innerHTML=`<div class="dialog-heading"><div><span class="eyebrow">${report.kind==='found'?'OBJETO ENCONTRADO':'OBJETO PERDIDO'}</span><h2>${escapeHTML(report.title)}</h2></div><button type="button" class="close-dialog" aria-label="Cerrar">×</button></div>${gallery}<span class="status ${report.status}">${statusNames[report.status]}</span><p class="detail-description">${escapeHTML(report.description)}</p><div class="detail-meta"><div><strong>LUGAR</strong>${escapeHTML(report.location)}</div><div><strong>FECHA APROXIMADA</strong>${dateLabel(report.event_date)}</div><div><strong>CATEGORÍA</strong>${escapeHTML(report.category)}</div></div>${report.can_manage&&report.status==='open'?`<div class="detail-tools">${state.ai.provider==='groq'?'<label class="form-note"><input type="checkbox" id="detail-ai-consent"> Permito analizar la nueva foto con Groq para buscar similitudes.</label>':''}${photos.length<3?'<label class="photo-add">Añadir fotografía<input id="detail-photo-input" type="file" accept="image/jpeg,image/png,image/webp"></label>':''}<button class="button secondary" id="detail-matches" type="button">Ver coincidencias con IA</button><p class="form-note">Las fotografías son visibles a la comunidad autenticada. No subas pruebas privadas de propiedad aquí.</p></div>`:''}<p class="form-note">${report.kind==='found'?'¿Crees que es tuyo? Comparte un detalle privado para que el personal revise tu solicitud.':'¿Reconoces este objeto perdido? Si lo encontraste, registra un hallazgo y entrégalo al personal responsable del campus para que pueda verificar la devolución.'}</p><div class="dialog-actions"><button class="button secondary close-dialog" type="button">Cerrar</button>${canClaim?'<button class="button primary" id="begin-claim">Creo que es mío</button>':alreadyClaimed?'<button class="button primary" id="see-my-claim">Ver mi reclamación</button>':''}</div>`;
    if(!$('#detail-dialog').open)DQA11y.openDialog($('#detail-dialog'));else DQA11y.focus($('#detail-content h2'));
  }catch(error){toast(error.message);}
}
function setKind(kind){state.kind=kind;all('.filter-tab').forEach(button=>{button.classList.toggle('active',button.dataset.kind===kind);button.setAttribute('aria-pressed',String(button.dataset.kind===kind));});renderReports();}
function openReport(kind='lost'){$('#report-form').reset();all('.cloud-photo-consent').forEach(el=>el.hidden=state.ai.provider!=='groq');$('#report-form').elements.kind.value=kind;$('#report-error').textContent='';$('#event-date').value=localDate();$('#event-date').max=localDate();DQA11y.openDialog($('#report-dialog'));}
function validateFiles(files,limit=3){
  if(files.length>limit)throw new Error(`Puedes añadir hasta ${limit} ${limit===1?'fotografía':'fotografías'} en esta carga.`);
  for(const file of files){if(!['image/jpeg','image/png','image/webp'].includes(file.type))throw new Error('Elige fotografías JPEG, PNG o WebP.');if(file.size>6*1024*1024)throw new Error('Cada fotografía debe ocupar como máximo 6 MiB.');}
}
async function uploadPhotos(id,files,consent=false){for(const file of files)await api(`/api/reports/${id}/photos`,{method:'POST',headers:{'Content-Type':file.type,'X-DQ-AI-Consent':String(consent)},body:file});}
function matchCandidates(){
  const reports=[...(isStaff()?state.reports:state.mine)];
  if(state.selected?.can_manage&&state.selected.status==='open'&&!reports.some(report=>report.id===state.selected.id))reports.push(state.selected);
  return reports.filter(report=>report.can_manage&&report.status==='open'&&(!state.ai.demo_only||state.ai.demo_report_ids?.includes(report.id)));
}
function renderMatchControls(){
  const candidates=matchCandidates();
  if(!candidates.some(report=>report.id===state.matchSource))state.matchSource=candidates[0]?.id||'';
  $('#match-source').innerHTML=candidates.length?candidates.map(report=>`<option value="${report.id}">${escapeHTML(report.title)} · ${report.kind==='lost'?'Perdido':'Encontrado'}</option>`).join(''):'<option value="">Primero registra un objeto</option>';
  $('#match-source').value=state.matchSource;
  const busy=state.matchStarting||['queued','running'].includes(state.matchRun?.status);
  const cloud=['groq','gemini'].includes(state.ai.provider);
  $('#cloud-ai-consent-label').hidden=!cloud;
  $('#cloud-ai-consent-text').textContent=state.ai.demo_only?'Acepto enviar a Google Gemini únicamente los ejemplos ficticios de la demo. Google puede revisar estos datos y usarlos para mejorar sus modelos.':'Acepto enviar las descripciones y fotografías autorizadas a Groq para buscar similitudes. Las pruebas privadas de reclamación no se envían.';
  $('#start-matching').disabled=!state.matchSource||!state.ai.available||busy||(cloud&&!$('#cloud-ai-consent').checked);
  $('#start-matching').classList.toggle('is-searching',busy);
  $('#start-matching').innerHTML=busy?'<span class="match-spinner" aria-hidden="true"></span> Buscando coincidencias…':'Buscar coincidencias con IA';
  $('#match-source').disabled=busy;
  $('#match-progress').setAttribute('aria-busy',String(busy));
  $('#refresh-matching').disabled=!state.matchSource;
  $('#ai-availability').textContent=state.ai.demo_only?(state.ai.available?'Demo con Gemini: solo objetos ficticios. Tus reportes reales no se envían a Google.':'Demo de Gemini pendiente de conexión o cuota. Tus reportes siguen disponibles.') :state.ai.available?'La búsqueda compara descripciones y fotografías autorizadas. Puede tardar unos minutos.':'La búsqueda con IA no está disponible en este momento. Tus reportes siguen guardados y puedes continuar buscando manualmente.';
}
function renderMatchRun(){
  const run=state.matchStarting?{status:'queued',steps:[]}:state.matchRun;
  renderMatchControls();
  const status=run?({queued:'Búsqueda en espera.',running:'Buscando coincidencias.',completed:`Búsqueda completada: ${(run.matches||[]).length} posibles coincidencias.`,failed:'La búsqueda no pudo completarse.'}[run.status]||''):'';
  DQA11y.status($('#match-status'),status);
  if(!state.matchSource){$('#match-progress').innerHTML='';$('#match-results').innerHTML=empty('Empieza con tu reporte','Registra lo que perdiste o encontraste para buscar posibles coincidencias.');return;}
  if(!run||run.status==='not_started'){$('#match-progress').innerHTML='';$('#match-results').innerHTML=empty('Una pista puede conectar todo','Inicia una búsqueda para comparar este reporte con objetos de tipo opuesto.');return;}
  const names={queued:'Tu búsqueda está en espera',running:'Estamos conectando las pistas',completed:'Búsqueda completada',failed:'La búsqueda no pudo completarse'};
  $('#match-progress').innerHTML=`<div class="match-run"><h2>${['queued','running'].includes(run.status)?'<span class="match-spinner" aria-hidden="true"></span> ':''}${names[run.status]||'Estado de la búsqueda'}</h2>${run.status==='failed'?`<p class="form-error">${escapeHTML(run.error||'Puedes volver a intentar. Tu reporte sigue guardado.')}</p>`:''}<div class="match-steps">${(run.steps||[]).map(step=>`<div><strong>${escapeHTML(step.role)}</strong><span>${step.status==='completed'?'Completado':step.status==='failed'?'No completado':'En curso'}</span><p>${escapeHTML(step.detail)}</p></div>`).join('')}</div>${['queued','running'].includes(run.status)?'<p class="form-note">Esto puede tardar unos minutos. Puedes seguir explorando; al terminar tendrás un aviso en tu cuenta. No necesitas volver a iniciar la búsqueda.</p>':''}</div>`;
  const matches=run.matches||[];
  $('#match-results').innerHTML=matches.length?`<p class="match-disclaimer">Estas son similitudes orientativas, no una prueba de propiedad. Revisa también las diferencias.</p><div class="match-next-steps"><h3>¿Qué sigue?</h3><p>${isStaff()?'Revisa las reclamaciones en el panel del responsable. Verifica los detalles privados antes de aprobar, vincular los reportes y registrar la entrega.':state.mine.find(report=>report.id===state.matchSource)?.kind==='found'?'Si reconoces el objeto perdido, entrega tu hallazgo al personal responsable del campus para que gestione la verificación y devolución.':'Abre «Ver el objeto» y, si crees que es tuyo, pulsa «Creo que es mío». Envía un detalle privado que permita verificar tu propiedad. El personal revisará la reclamación y registrará la entrega.'}</p><p>${isStaff()?'Consulta el avance en «Panel del responsable» y «Avisos».':'Consulta el avance en «Mis reclamaciones» y «Avisos».'} La persona que reportó la pérdida recibe un aviso y se prepara un correo para su dirección registrada; la recepción externa requiere que el servicio de correo esté configurado. Los datos de contacto no se comparten entre personas.</p></div>${matches.map(match=>`<article class="match-card"><div class="claim-row-head"><h2>${escapeHTML(match.report?.title||'Objeto candidato')}</h2><span class="status approved">${match.level==='high'?'Similitud alta':'Similitud media'}</span></div><p>${escapeHTML(match.reason)}</p>${(match.differences||[]).length?`<h3>Diferencias por revisar</h3><ul>${match.differences.map(text=>`<li>${escapeHTML(text)}</li>`).join('')}</ul>`:''}<button class="button secondary" data-open-report="${escapeHTML(match.candidate_report_id)}">Ver el objeto</button></article>`).join('')}`:run.status==='completed'?empty('Aún no encontramos una coincidencia suficiente','No significa que el objeto no esté en el campus. Puedes revisar los reportes o volver a intentar más adelante.'):'';
}
async function fetchRun(id,source){
  clearTimeout(state.pollTimer);
  try{const run=await api('/api/match-runs/'+id);if(source!==state.matchSource||state.view!=='matches')return;state.matchRun=run;renderMatchRun();if(['queued','running'].includes(run.status))state.pollTimer=setTimeout(()=>fetchRun(id,source),2000);}
  catch(error){$('#matching-error').textContent=error.message;}
}
async function openMatches(id){
  clearTimeout(state.pollTimer);
  if(id)state.matchSource=id;
  renderMatchControls();state.matchRun=null;$('#matching-error').textContent='';renderMatchRun();
  if(!state.matchSource)return;
  const source=state.matchSource;
  try{const run=await api(`/api/reports/${source}/matches`);if(source!==state.matchSource)return;state.matchRun=run;renderMatchRun();if(run.id&&['queued','running'].includes(run.status))fetchRun(run.id,source);}
  catch(error){$('#matching-error').textContent=error.message;}
}
all('.nav-item').forEach(button=>button.addEventListener('click',()=>setView(button.dataset.view)));
all('.filter-tab').forEach(button=>button.addEventListener('click',()=>setKind(button.dataset.kind)));
$('#search').addEventListener('input',renderReports);$('#category').addEventListener('change',renderReports);
$('#show-found').addEventListener('click',()=>{setKind('found');$('#reports-title').scrollIntoView({behavior:'smooth',block:'start'});});
$('#role').addEventListener('change',async event=>{
  const selected=event.target.value,previous=state.user.profile;event.target.disabled=true;
  try{const result=await api('/api/auth/profile',{method:'POST',body:JSON.stringify({profile:selected})});state.user=result.user;renderProfile();}
  catch(error){event.target.value=previous;toast(error.message);}finally{event.target.disabled=isStaff();}
});
$('#logout').addEventListener('click',async event=>{event.target.disabled=true;try{await api('/api/auth/logout',{method:'POST'});clearTimeout(state.pollTimer);state.user=null;state.csrf='';location.assign('/login');}catch(error){toast(error.message);event.target.disabled=false;}});
$('#new-report').addEventListener('click',()=>openReport(profile()==='finder'?'found':'lost'));
$('#cloud-ai-consent').addEventListener('change',renderMatchControls);
$('#match-source').addEventListener('change',event=>openMatches(event.target.value));
$('#refresh-matching').addEventListener('click',async()=>{try{state.ai=await api('/api/ai/status');await openMatches(state.matchSource);}catch(error){$('#matching-error').textContent=error.message;}});
$('#start-matching').addEventListener('click',async event=>{
  state.matchStarting=true;$('#matching-error').textContent='';const source=state.matchSource;renderMatchRun();
  try{const run=await api(`/api/reports/${source}/match-runs`,{method:'POST',body:JSON.stringify({cloud_ai_consent:$('#cloud-ai-consent').checked})});state.matchStarting=false;state.matchRun=run;renderMatchRun();await fetchRun(run.id,source);}
  catch(error){state.matchStarting=false;$('#matching-error').textContent=error.message;renderMatchRun();}
});
document.addEventListener('change',async event=>{
  if(event.target.id!=='detail-photo-input')return;
  const files=[...event.target.files];if(!files.length)return;event.target.disabled=true;
  try{validateFiles(files,1);const id=state.selected.id;await uploadPhotos(id,files,$('#detail-ai-consent')?.checked===true);await load();await showDetail(id);toast('Fotografía guardada sin metadatos de ubicación.');}
  catch(error){toast(error.message);event.target.disabled=false;}
});
document.addEventListener('click',async event=>{
  const close=event.target.closest('.close-dialog');if(close){close.closest('dialog').close();return;}
  const report=event.target.closest('[data-report],[data-open-report]');if(report){await showDetail(report.dataset.report||report.dataset.openReport);return;}
  if(event.target.closest('#begin-claim')){$('#detail-dialog').close();$('#claim-form').reset();$('#claim-error').textContent='';$('#claim-object-title').textContent=state.selected.title;DQA11y.openDialog($('#claim-dialog'));return;}
  if(event.target.closest('#see-my-claim')){$('#detail-dialog').close();setView('claims');return;}
  if(event.target.closest('#detail-matches')){const id=state.selected.id;$('#detail-dialog').close();state.matchSource=id;setView('matches');return;}
  const review=event.target.closest('[data-review]');if(review){review.disabled=true;try{await api(`/api/claims/${review.dataset.review}/review`,{method:'POST',body:JSON.stringify({decision:review.dataset.decision})});await load();DQA11y.focusHeading($('#claims-view'));toast(review.dataset.decision==='approved'?'Reclamación aprobada. La entrega aún debe registrarse.':'Reclamación no aprobada.');}catch(error){toast(error.message);}finally{review.disabled=false;}}
  const returned=event.target.closest('[data-return]');if(returned){state.returnId=returned.dataset.return;$('#return-error').textContent='';DQA11y.openDialog($('#return-dialog'));}
});
function submit(form,errorSelector,operation){form.addEventListener('submit',async event=>{event.preventDefault();const button=form.querySelector('[type="submit"]');button.disabled=true;$(errorSelector).textContent='';try{await operation(new FormData(form));}catch(error){DQA11y.error($(errorSelector),error.message);}finally{button.disabled=false;}});}
submit($('#report-form'),'#report-error',async data=>{
  const files=[...$('#report-photos').files];validateFiles(files);const payload=Object.fromEntries(data);delete payload.photos;
  const report=await api('/api/reports',{method:'POST',body:JSON.stringify(payload)});$('#report-dialog').close();
  let photoError='';try{await uploadPhotos(report.id,files,$('#report-ai-consent').checked);}catch(error){photoError=error.message;}
  $('#search').value='';$('#category').value='';setKind('mine');setView('reports');await load();await showDetail(report.id);
  toast(photoError?'Tu reporte está guardado. No se completó la carga de todas las fotos: '+photoError:'Reporte guardado. Ya puedes buscar coincidencias.');
});
submit($('#claim-form'),'#claim-error',async data=>{await api(`/api/reports/${state.selected.id}/claims`,{method:'POST',body:JSON.stringify(Object.fromEntries(data))});$('#claim-dialog').close();await load();setView('claims');toast('Reclamación enviada. Tus detalles se mantienen privados.');});
submit($('#return-form'),'#return-error',async()=>{await api(`/api/claims/${state.returnId}/return`,{method:'POST'});$('#return-dialog').close();await load();toast('Devolución registrada. Otro objeto de vuelta a casa.');});
async function boot(){
  try{const session=await api('/api/auth/me');state.user=session.user;state.csrf=session.csrf_token;renderProfile();await load();const params=new URLSearchParams(location.search);if(['lost','found'].includes(params.get('report')))openReport(params.get('report'));else if(params.has('object'))await showDetail(params.get('object'));await initLifecycle();if(['claims','matches','notifications','about'].includes(params.get('view'))){if(params.has('source'))state.matchSource=params.get('source');setView(params.get('view'));}}
  catch(error){if(state.user)toast(error.message);}
}
$('#reports-grid').innerHTML=empty('Conectando con tu comunidad','Estamos cargando los reportes de tu cuenta.');
document.addEventListener('DOMContentLoaded',boot,{once:true});
