'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const state = {user:null,csrf:'',view:'reports',kind:'all',reportPage:1,reportMeta:null,reportSnapshot:null,reportRequest:0,matchReports:[],matchReady:false,claimFilter:'pending',claimFilterChosen:false,reports:[],mine:[],claims:[],selected:null,editingReportId:null,editingPhotos:[],pendingPhotoDeletes:new Set(),returnId:null,generation:0,ai:{available:false},matchSource:'',matchRun:null,matchStarting:false,pollTimer:null};
const REPORTS_PER_PAGE = 9;
const MAX_REPORT_PHOTOS = 5;
const DEFAULT_PHOTO_HELP = 'Hasta 5 fotografías JPEG, PNG o WebP. Máximo 6 MiB por archivo. Optimizamos las fotos JPEG antes de subirlas; PNG y WebP admiten hasta 16 megapíxeles. No incluyas datos personales ni pruebas privadas de propiedad.';
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const statusNames = {pending:'Pendiente de revisión',approved:'Aprobada · lista para entrega',rejected:'No aprobada',returned:'Devuelto',open:'Abierto'};
const isStaff = () => state.user?.role === 'custodian';
const profile = () => isStaff() ? 'custodian' : state.user?.profile || 'student';
const dateLabel = value => value ? new Intl.DateTimeFormat('es-PA',{day:'numeric',month:'short'}).format(new Date(value+'T12:00:00')) : '';
const dateTimeLabel = value => value ? new Intl.DateTimeFormat('es-PA',{timeZone:'America/Panama',day:'numeric',month:'short'}).format(new Date(value)) : '';
const localDate = () => new Intl.DateTimeFormat('en-CA',{timeZone:'America/Panama',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
const caseCode = id => '#'+String(id||'').slice(0,8).toUpperCase();
let toastTimer;
function toast(message){$('#toast').textContent=message;$('#toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>{$('#toast').hidden=true;},5200);}
function launchConfetti(){
  if(typeof window==='undefined'||typeof document.createElement!=='function')return false;
  if(window.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches)return false;
  const canvas=document.createElement('canvas');
  if(!canvas||typeof canvas.getContext!=='function')return false;
  const ctx=canvas.getContext('2d');
  if(!ctx)return false;
  canvas.className='confetti-canvas';
  canvas.setAttribute('aria-hidden','true');
  const dpr=Math.min(window.devicePixelRatio||1,2);
  const w=window.innerWidth||1024,h=window.innerHeight||768;
  canvas.width=Math.floor(w*dpr);canvas.height=Math.floor(h*dpr);
  ctx.scale(dpr,dpr);
  document.body.appendChild(canvas);
  const colors=['#244cf0','#e7f64c','#ff6c25','#ee9dc1','#161615','#6b85ff'];
  const particles=Array.from({length:110},(_,i)=>{
    const fromLeft=i%2===0;
    const angle=(fromLeft?-Math.PI/3:-2*Math.PI/3)+(Math.random()-0.5)*0.9;
    const speed=7+Math.random()*11;
    return {
      x:fromLeft?w*0.18+Math.random()*w*0.2:w*0.62+Math.random()*w*0.2,
      y:h*0.22+Math.random()*h*0.14,
      vx:Math.cos(angle)*speed,
      vy:Math.sin(angle)*speed-2,
      size:6+Math.random()*7,
      ratio:0.45+Math.random()*0.45,
      color:colors[i%colors.length],
      rotation:Math.random()*Math.PI*2,
      spin:(Math.random()-0.5)*0.28,
      circle:i%5===0
    };
  });
  const start=performance.now();
  const duration=2800;
  function frame(now){
    const elapsed=now-start;
    if(elapsed>=duration){canvas.remove();return;}
    ctx.clearRect(0,0,w,h);
    const alpha=elapsed>duration-700?Math.max(0,(duration-elapsed)/700):1;
    ctx.globalAlpha=alpha;
    for(const p of particles){
      p.vx*=0.99;p.vy=p.vy*0.99+0.34;p.x+=p.vx;p.y+=p.vy;p.rotation+=p.spin;
      ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.rotation);ctx.fillStyle=p.color;
      if(p.circle){ctx.beginPath();ctx.arc(0,0,p.size*0.42,0,Math.PI*2);ctx.fill();}
      else ctx.fillRect(-p.size/2,-(p.size*p.ratio)/2,p.size,p.size*p.ratio);
      ctx.restore();
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  return true;
}
function celebrateNewReturns(force=false){
  if(isStaff())return false;
  const returned=state.claims.filter(c=>c.status==='returned').map(c=>c.id);
  if(!returned.length)return false;
  let seen=[];
  try{const stored=JSON.parse(localStorage.getItem('dq_celebrated_returns')||'[]');seen=Array.isArray(stored)?stored.filter(id=>typeof id==='string'):[];}catch(error){seen=[];}
  const fresh=returned.filter(id=>!seen.includes(id));
  if(!force&&!fresh.length)return false;
  try{localStorage.setItem('dq_celebrated_returns',JSON.stringify([...new Set([...seen,...returned])]));}catch(error){}
  launchConfetti();
  return true;
}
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
function claimVisual(claim){
  const photos=claim.report_photos||state.reports.find(r=>r.id===claim.report_id)?.photos||[];
  const first=photos.find(photo=>photoURL(photo));
  return first?`<div class="object-visual report-photo case-thumb"><img src="${photoURL(first)}" alt="Fotografía de ${escapeHTML(claim.report_title)}" loading="lazy"></div>`:illustration(claim.report_category||'Otros','case-thumb');
}
function empty(title,description,action=''){return `<div class="empty-state"><h2>${escapeHTML(title)}</h2><p>${escapeHTML(description)}</p>${action}</div>`;}
function setView(view){
  state.view=view;
  for(const name of ['reports','matches','claims','about','notifications','metrics'])$(`#${name}-view`).hidden=name!==view;
  all('.nav-item').forEach(button=>{const active=button.dataset.view===view;button.classList.toggle('active',active);if(active)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');});
  DQA11y.focusHeading($(`#${view}-view`));
  const label=view==='reports'?'Objetos perdidos y encontrados':view==='claims'?(isStaff()?'Panel del responsable':'Mis reclamaciones'):view==='matches'?'Coincidencias':view==='notifications'?'Avisos':view==='metrics'?'Indicadores':'Sobre el proyecto';
  $('#breadcrumb-current').textContent=label;
  document.title=`${label} · DóndeQuedó`;
  if(view!=='matches')clearTimeout(state.pollTimer);
  if(view==='claims'){renderClaims();celebrateNewReturns(false);}
  if(view==='matches')openMatches();
  if(view==='notifications')loadNotifications();
  if(view==='metrics')loadMetrics();
}
function renderProfile(){
  const variants={
    student:{title:'Sigue <em>la pista.</em>',description:'Tu próximo reencuentro puede estar en estos reportes.',hero:'Lo perdiste.<br><em>No lo des por perdido.</em>',copy:'Una botella, unos audífonos, un cuaderno con mil apuntes. Quizás alguien ya encontró lo que buscas.',action:'Registrar un objeto'},
    finder:{title:'Alguien <em>lo busca.</em>',description:'Lo que encontraste puede ser justo lo que alguien extraña.',hero:'Un hallazgo.<br><em>Una buena noticia.</em>',copy:'No sabes de quién es, pero puedes ayudar a que vuelva. Comparte el hallazgo y conecta las pistas.',action:'Registrar un hallazgo'},
    custodian:{title:'Catálogo <em>del campus.</em>',description:'Consulta reportes abiertos, añade fotografías o registra un hallazgo recibido en custodia.',hero:'',copy:'',action:'Registrar hallazgo'}
  };
  const selected=variants[profile()];
  const staff=isStaff();
  $('#reports-heading').innerHTML=selected.title;$('#reports-subtitle').textContent=selected.description;
  $('#reports-hero').hidden=staff;
  if(!staff){$('#profile-hero-heading').innerHTML=selected.hero;$('#profile-hero-description').textContent=selected.copy;}
  $('#new-report-label').textContent=selected.action;document.body.dataset.profile=profile();
  $('#account-name').textContent=state.user?.name||'';
  $('#staff-role-badge').hidden=!staff;
  $('#profile-selector-wrap').hidden=staff;
  $('#staff-new-found').hidden=!staff;
  $('#community-tag').textContent=staff?'PERSONAL RESPONSABLE':'TU COMUNIDAD';
  $('#community-note').textContent=staff?'Acceso de custodia · revisión de evidencia privada, vinculación y registro de devoluciones':'Cuenta autenticada · fotografías de reportes visibles solo al iniciar sesión';
  $('#match-source-label').textContent=staff?'Selecciona un reporte abierto del campus':'Elige un reporte tuyo';
  $('#matches-subtitle').textContent=staff?'Compara cualquier reporte abierto con IA. La verificación de propiedad siempre es humana.':'Busca similitudes con IA. La revisión de propiedad siempre es humana.';
  const selector=$('#role');
  if(!staff){selector.disabled=false;selector.value=profile();}
  $('#email-verification-note').textContent=state.user?.email_verified?'Tu correo figura como verificado.':'Tu correo está pendiente de verificación. Solicita el enlace para confirmarlo.';
}
const CAMPUS_LOCATIONS=[
  'Edificio No. 1',
  'Edificio No. 3',
  'Edificio de Aulas',
  'Edificio de Laboratorios Docentes',
  'Edificio de Laboratorios de Investigación e Innovación',
  'Edificio de Facilidades Estudiantiles',
  'Edificio de Postgrado',
  'Edificio Administrativo (Orillac)',
  'Edificio VIPE-VIAD',
  'Edificio de Dirección de Mantenimiento',
  'Clínica Universitaria',
  'Teatro Auditorio UTP',
  'Casa de Música',
  'Casa M2',
  'Muro de Reacción',
  'Cafetería Administrativa del Campus Central',
  'Parque Pitágoras',
  'Parque Ecológico "El Aljibe"',
  'Puentes'
];
const normalizeText = value => String(value||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
let activeLocationIndex=-1;
function matchCampusLocations(query){
  const q=normalizeText(query);
  if(!q)return CAMPUS_LOCATIONS.slice();
  return CAMPUS_LOCATIONS
    .map(name=>{
      const norm=normalizeText(name);
      const pos=norm.indexOf(q);
      if(pos===-1)return null;
      const rank=pos===0?0:(norm[pos-1]===' '||norm[pos-1]==='('||norm[pos-1]==='-')?1:2;
      return {name,rank,pos};
    })
    .filter(Boolean)
    .sort((a,b)=>a.rank-b.rank||a.pos-b.pos)
    .map(item=>item.name);
}
function highlightLocation(name,query){
  const q=normalizeText(query);
  if(!q)return escapeHTML(name);
  const chars=[...name];
  let norm='',map=[];
  for(let i=0;i<chars.length;i++){
    const stripped=chars[i].normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
    for(let j=0;j<stripped.length;j++){norm+=stripped[j];map.push(i);}
  }
  const idx=norm.indexOf(q);
  if(idx===-1)return escapeHTML(name);
  const start=map[idx],end=map[idx+q.length-1]+1;
  return escapeHTML(chars.slice(0,start).join(''))+'<mark>'+escapeHTML(chars.slice(start,end).join(''))+'</mark>'+escapeHTML(chars.slice(end).join(''));
}
function closeLocationSuggestions(){
  const input=$('#report-location'),list=$('#location-suggestions');
  if(!input||!list)return;
  list.hidden=true;activeLocationIndex=-1;
  input.setAttribute('aria-expanded','false');
  input.removeAttribute('aria-activedescendant');
}
function renderLocationSuggestions(query=''){
  const input=$('#report-location'),list=$('#location-suggestions');
  if(!input||!list)return;
  const items=matchCampusLocations(query);
  activeLocationIndex=-1;
  input.removeAttribute('aria-activedescendant');
  if(!items.length){
    list.innerHTML='<li class="location-empty" role="presentation">Sin edificio exacto en la lista; puedes conservar el lugar que escribiste.</li>';
  }else{
    list.innerHTML=items.map((name,i)=>`<li id="loc-opt-${i}" class="location-option" role="option" aria-selected="false" data-location-option="${escapeHTML(name)}">${highlightLocation(name,query)}</li>`).join('');
  }
  list.hidden=false;
  input.setAttribute('aria-expanded','true');
}
function moveLocationSelection(delta){
  const input=$('#report-location'),list=$('#location-suggestions');
  if(!input||!list||list.hidden)return;
  const options=[...list.querySelectorAll('[data-location-option]')];
  if(!options.length)return;
  activeLocationIndex=(activeLocationIndex+delta+options.length)%options.length;
  options.forEach((opt,i)=>{
    const selected=i===activeLocationIndex;
    opt.classList.toggle('is-active',selected);
    opt.setAttribute('aria-selected',String(selected));
    if(selected){input.setAttribute('aria-activedescendant',opt.id);opt.scrollIntoView?.({block:'nearest'});}
  });
}
function pickLocationSuggestion(value){
  const input=$('#report-location');
  if(!input)return;
  input.value=value;
  input.removeAttribute('aria-invalid');
  closeLocationSuggestions();
}
function renderLocationOptions(){
  const select=$('#location-filter');
  if(!select)return;
  const previous=select.value;
  const officialKeys=new Set(CAMPUS_LOCATIONS.map(name=>normalizeText(name)));
  select.innerHTML='<option value="">Todos los lugares</option>'+CAMPUS_LOCATIONS.map(name=>`<option value="${escapeHTML(normalizeText(name))}">${escapeHTML(name)}</option>`).join('');
  select.value=officialKeys.has(previous)?previous:'';
}
function locationMatches(reportLocation,selectedKey){
  if(!selectedKey)return true;
  const norm=normalizeText(reportLocation);
  if(norm===selectedKey||norm.includes(selectedKey))return true;
  const compact=value=>value.replace(/\bno\.?\s*/g,'').replace(/\s+/g,' ').trim();
  const cNorm=compact(norm),cKey=compact(selectedKey);
  return cNorm===cKey||cNorm.includes(cKey);
}
function renderPagination(nav,{page,totalPages,totalItems,pageSize,attr}){
  if(!nav)return;
  if(totalPages<=1){nav.hidden=true;nav.innerHTML='';return;}
  const start=(page-1)*pageSize+1,end=Math.min(totalItems,page*pageSize);
  const pages=[];
  const neighbors=[...new Set([1,page-1,page,page+1,totalPages])].filter(p=>p>=1&&p<=totalPages).sort((a,b)=>a-b);
  for(const p of neighbors){if(pages.length&&p-pages[pages.length-1]>1)pages.push('…');pages.push(p);}
  nav.hidden=false;
  nav.innerHTML=`<div class="pagination-controls"><button type="button" class="button secondary page-btn" ${attr}="${page-1}" ${page<=1?'disabled':''}>Anterior</button><div class="page-numbers">${pages.map(item=>item==='…'?'<span class="page-ellipsis" aria-hidden="true">…</span>':`<button type="button" class="page-btn page-num ${item===page?'active':''}" ${attr}="${item}" ${item===page?'aria-current="page"':''}>${item}</button>`).join('')}</div><button type="button" class="button secondary page-btn" ${attr}="${page+1}" ${page>=totalPages?'disabled':''}>Siguiente</button></div><span class="page-summary">Página ${page} de ${totalPages} · Mostrando ${start}–${end} de ${totalItems}</span>`;
}
function renderReports(){
  const query=$('#search').value.trim(),category=$('#category').value,loc=$('#location-filter')?.value||'';
  const reports=state.reports,visible=reports;
  const meta=state.reportMeta||{page:1,total:0,total_pages:1,summary:{open:0,found:0,returned:0}};
  const totalPages=meta.total_pages||1,returnedCount=meta.summary?.returned||0;
  $('#stat-open').textContent=meta.summary?.open||0;
  $('#stat-found').textContent=meta.summary?.found||0;
  $('#stat-returned').textContent=returnedCount;
  const returnedBadge=$('#tab-count-returned');
  if(returnedBadge)returnedBadge.textContent=String(returnedCount);
  const start=(state.reportPage-1)*REPORTS_PER_PAGE;
  $('#result-count').textContent=totalPages>1?`Mostrando ${start+1}–${start+visible.length} de ${meta.total} reportes`:`${meta.total} ${meta.total===1?'reporte':'reportes'}`;
  const cardBadge=report=>report.status==='returned'?'<span class="object-kind returned">Reencuentro ✓</span>':`<span class="object-kind ${report.kind==='lost'?'lost':''}">${report.kind==='lost'?'Perdido':'Encontrado'}</span>`;
  let fallback='';
  if(!reports.length){
    if(state.kind==='mine')fallback=empty('Tus historias empiezan aquí','Registra un objeto perdido o un hallazgo para empezar.');
    else if(state.kind==='returned')fallback=empty('Los primeros reencuentros aparecerán aquí','Cuando el personal confirme una devolución verificada, la historia aparecerá en esta vitrina.');
    else if(!query&&!category&&!loc&&returnedCount)fallback=empty('No hay reportes abiertos en esta vista',`Ya se registraron ${returnedCount} ${returnedCount===1?'reencuentro completado':'reencuentros completados'}.`,'<button type="button" class="button secondary empty-action" data-jump-kind="returned">Ver reencuentros</button>');
    else fallback=empty('No hay reportes con esos filtros','Prueba otra palabra, lugar o categoría.');
  }
  $('#reports-grid').innerHTML=visible.length?visible.map(report=>`<button class="report-card ${report.status==='returned'?'is-returned':''}" data-report="${escapeHTML(report.id)}">${visual(report).replace('</div>',`${cardBadge(report)}</div>`)}<div class="card-body"><div class="card-category">${escapeHTML(report.category)}</div><h3 class="card-title">${escapeHTML(report.title)}</h3><p class="card-description">${escapeHTML(report.description)}</p><div class="card-meta"><span>${escapeHTML(report.location)}</span><time datetime="${escapeHTML(report.event_date)}">${dateLabel(report.event_date)}</time></div></div>${report.status==='returned'?'<span class="card-returned">Devuelto a su propietario</span>':''}</button>`).join(''):fallback;
  renderPagination($('#reports-pagination'),{page:state.reportPage,totalPages,totalItems:meta.total,pageSize:REPORTS_PER_PAGE,attr:'data-reports-page'});
}
function setClaimFilter(filter){
  state.claimFilter=filter;
  state.claimFilterChosen=true;
  renderClaims();
}
function caseStepper(status,staff){
  const labels=staff?['1. Revisión','2. Coordinación','3. Entregado']:['1. En revisión','2. Aprobada · retiro','3. Devuelto'];
  const states=status==='pending'?['current','','']:status==='approved'?['done','current','']:status==='returned'?['done','done','done']:['rejected','',''];
  return `<ol class="case-stepper" aria-label="Etapa de la solicitud">${labels.map((label,i)=>`<li class="step ${states[i]}"><span>${label}</span></li>`).join('')}</ol>`;
}
function renderStaffClaimCard(claim){
  const competing=state.claims.filter(item=>item.report_id===claim.report_id&&item.id!==claim.id&&item.status==='pending').length;
  const code=caseCode(claim.id);
  const claimantBlock=(claim.claimant_name||claim.claimant_email)?`<div class="claimant-box"><span class="box-kicker">SOLICITANTE · SOLO PERSONAL</span><div class="claimant-identity"><strong>${escapeHTML(claim.claimant_name||'Miembro registrado')}</strong>${claim.claimant_email?`<span>${escapeHTML(claim.claimant_email)}</span>`:''}</div></div>`:'';
  const competingNote=(claim.status==='pending'||claim.status==='approved')&&competing?`<p class="competing-alert">Hay ${competing} ${competing===1?'otra solicitud pendiente':'otras solicitudes pendientes'} para este mismo hallazgo.${claim.status==='approved'?' Se rechazarán automáticamente al confirmar la entrega.':''}</p>`:'';
  const instructionsBlock=claim.pickup_instructions?`<div class="pickup-box"><span class="box-kicker">INSTRUCCIONES DE RETIRO ENVIADAS</span><p>${escapeHTML(claim.pickup_instructions)}</p></div>`:'';
  const linkBlock=claim.linked_lost_report_id?`<div class="linked-note"><strong>Pérdida vinculada:</strong> ${escapeHTML(claim.linked_lost_report_title||'Reporte de pérdida')}. Al confirmar la entrega se cerrarán ambos reportes y contará como 1 par recuperado.</div>`:'';
  const actions=claim.status==='pending'
    ?`<div class="claim-actions"><button type="button" class="button primary" data-open-approve="${claim.id}">Aprobar y coordinar</button><button type="button" class="button secondary" data-open-reject="${claim.id}">No aprobar</button></div>`
    :claim.status==='approved'
    ?`<div class="claim-actions">${claim.linked_lost_report_id?'':`<button type="button" class="button secondary" data-link-claim="${claim.id}">Vincular pérdida del solicitante</button>`}<button type="button" class="button primary" data-return="${claim.id}">Confirmar entrega física</button></div>`
    :'';
  return `<article class="claim-row claim-case" data-claim-id="${escapeHTML(claim.id)}"><div class="claim-row-head"><div><span class="eyebrow">${escapeHTML(claim.report_category||'HALLAZGO')} · CASO ${code}</span><h2>${escapeHTML(claim.report_title)}</h2><span class="muted">${escapeHTML(claim.report_location)}${claim.report_event_date?' · Encontrado el '+escapeHTML(dateLabel(claim.report_event_date)):''} · Solicitada el ${escapeHTML(dateTimeLabel(claim.created_at))}</span></div><span class="status ${escapeHTML(claim.status)}">${statusNames[claim.status]||'Estado no disponible'}</span></div>${caseStepper(claim.status,true)}<div class="case-grid"><div class="case-object">${claimVisual(claim)}<div class="case-object-info"><span class="box-kicker">DESCRIPCIÓN DEL HALLAZGO</span><p>${escapeHTML(claim.report_description||'Abre la ficha para consultar todos los detalles y fotografías.')}</p><button type="button" class="button secondary case-open-btn" data-open-report="${escapeHTML(claim.report_id)}">Ver ficha y fotos</button></div></div><div class="case-claim">${claimantBlock}<div class="claim-evidence"><strong>EVIDENCIA PRIVADA DEL SOLICITANTE</strong>${escapeHTML(claim.evidence)}</div>${competingNote}${instructionsBlock}${linkBlock}</div></div>${actions}</article>`;
}
function renderMemberClaimCard(claim){
  const code=caseCode(claim.id);
  const coordination=claim.status==='approved'?`<div class="pickup-box member-pickup"><span class="box-kicker">PRÓXIMO PASO · RETIRO DEL OBJETO</span><p>${escapeHTML(claim.pickup_instructions||'Tu solicitud fue aprobada. Coordina el retiro con el personal responsable del campus presentando tu identificación y tu código de solicitud.')}</p><p class="pickup-code">Presenta tu código de caso: <strong>${code}</strong></p></div>`:'';
  const reunion=claim.status==='returned'?`<div class="reunion-banner"><span class="box-kicker">REENCUENTRO COMPLETADO</span><p>¡Qué alegría! Este objeto ya volvió contigo. Gracias por usar DóndeQuedó.</p></div>`:'';
  return `<article class="claim-row claim-case" data-claim-id="${escapeHTML(claim.id)}"><div class="claim-row-head"><div><span class="eyebrow">SOLICITUD ${code}</span><h2>${escapeHTML(claim.report_title)}</h2><span class="muted">${escapeHTML(claim.report_location)} · Enviada el ${escapeHTML(dateTimeLabel(claim.created_at))}</span></div><span class="status ${escapeHTML(claim.status)}">${statusNames[claim.status]||'Estado no disponible'}</span></div>${caseStepper(claim.status,false)}<div class="case-grid"><div class="case-object">${claimVisual(claim)}<div class="case-object-info"><button type="button" class="button secondary case-open-btn" data-open-report="${escapeHTML(claim.report_id)}">Ver objeto</button></div></div><div class="case-claim"><div class="claim-evidence"><strong>TU EVIDENCIA PRIVADA</strong>${escapeHTML(claim.evidence)}</div>${coordination}${reunion}</div></div></article>`;
}
function renderClaims(){
  const staff=isStaff();
  const pending=state.claims.filter(c=>c.status==='pending');
  const approved=state.claims.filter(c=>c.status==='approved');
  const history=state.claims.filter(c=>c.status==='returned'||c.status==='rejected');
  $('#claims-nav-label').textContent=staff?'Panel del responsable':'Mis reclamaciones';
  $('#claims-pending-count').textContent=staff&&pending.length?String(pending.length):'';
  const navBtn=document.querySelector('[data-view="claims"]');
  if(navBtn)navBtn.setAttribute('aria-label',staff?`Panel del responsable: ${pending.length} solicitudes por revisar`:'Mis reclamaciones');
  $('#claims-eyebrow').textContent=staff?'GESTIÓN DE CUSTODIA Y DEVOLUCIONES':'CADA DEVOLUCIÓN TIENE UNA HISTORIA';
  $('#claims-heading').innerHTML=staff?'Panel del <em>responsable.</em>':'Tus <em>reencuentros.</em>';
  $('#claims-subtitle').textContent=staff?'Compara evidencia privada con cada hallazgo, coordina el retiro y confirma la entrega física.':'Consulta el estado de tus solicitudes, tu código de caso y las instrucciones de retiro.';
  $('#staff-summary').hidden=!staff;
  $('#claims-toolbar').hidden=!staff;
  if(!staff){
    $('#claims-guidance').textContent='Tus detalles de propiedad son privados. Cuando el personal apruebe tu solicitud verás aquí las instrucciones y el código para retirar tu objeto.';
    $('#claims-list').innerHTML=state.claims.length?state.claims.map(renderMemberClaimCard).join(''):empty('Todavía no tienes reclamaciones','Si encuentras tu objeto entre los reportes encontrados, abre su ficha y pulsa «Creo que es mío».');
    return;
  }
  if(!state.claimFilterChosen){
    state.claimFilter=pending.length?'pending':approved.length?'approved':'all';
  }
  const openFound=state.reportMeta?.summary?.found||0;
  const returnedCount=state.claims.filter(c=>c.status==='returned').length;
  $('#staff-summary').innerHTML=`<button type="button" class="summary-tile ${pending.length?'is-urgent':''} ${state.claimFilter==='pending'?'is-selected':''}" data-staff-jump="pending"><span>Por revisar</span><strong>${pending.length}</strong><small>Solicitudes esperando verificación</small></button><button type="button" class="summary-tile ${state.claimFilter==='approved'?'is-selected':''}" data-staff-jump="approved"><span>Listas para entrega</span><strong>${approved.length}</strong><small>Aprobadas pendientes de retiro</small></button><button type="button" class="summary-tile" data-staff-jump="found-reports"><span>Hallazgos abiertos</span><strong>${openFound}</strong><small>Ver en el catálogo del campus</small></button><button type="button" class="summary-tile" data-staff-jump="metrics"><span>Devoluciones</span><strong>${returnedCount}</strong><small>Consultar indicadores completos</small></button>`;
  $('#tab-count-pending').textContent=String(pending.length);
  $('#tab-count-approved').textContent=String(approved.length);
  $('#tab-count-history').textContent=String(history.length);
  $('#tab-count-all').textContent=String(state.claims.length);
  all('[data-claim-filter]').forEach(btn=>{
    const active=btn.dataset.claimFilter===state.claimFilter;
    btn.classList.toggle('active',active);
    btn.setAttribute('aria-pressed',String(active));
  });
  const filtered=state.claimFilter==='pending'?pending:state.claimFilter==='approved'?approved:state.claimFilter==='history'?history:state.claims;
  $('#claims-count').textContent=`${filtered.length} ${filtered.length===1?'solicitud':'solicitudes'}`;
  const guidanceByFilter={
    pending:'Paso 1: compara la evidencia privada con las fotos y el objeto físico. Al aprobar podrás enviar instrucciones de retiro y vincular su reporte de pérdida.',
    approved:'Paso 2: cuando la persona se presente con su código e identificación, verifica la propiedad física y pulsa «Confirmar entrega física» para cerrar el caso.',
    history:'Registro histórico de solicitudes devueltas y no aprobadas.',
    all:'Vista completa de todas las solicitudes ordenadas por fecha.'
  };
  $('#claims-guidance').textContent=guidanceByFilter[state.claimFilter]||guidanceByFilter.all;
  if(filtered.length){
    $('#claims-list').innerHTML=filtered.map(renderStaffClaimCard).join('');
  }else if(state.claimFilter==='pending'&&approved.length){
    $('#claims-list').innerHTML=empty('No hay solicitudes pendientes por revisar',`Tienes ${approved.length} ${approved.length===1?'entrega aprobada esperando retiro':'entregas aprobadas esperando retiro'}.`,`<button type="button" class="button primary empty-action" data-staff-jump="approved">Ver listas para entrega</button>`);
  }else if(state.claimFilter==='approved'&&pending.length){
    $('#claims-list').innerHTML=empty('No hay entregas aprobadas en espera',`Tienes ${pending.length} ${pending.length===1?'solicitud pendiente por revisar':'solicitudes pendientes por revisar'}.`,`<button type="button" class="button primary empty-action" data-staff-jump="pending">Revisar pendientes</button>`);
  }else{
    $('#claims-list').innerHTML=empty('No hay solicitudes en esta etapa','Cuando un miembro reclame un objeto encontrado aparecerá aquí para tu revisión.');
  }
}
async function loadReportPage(page=state.reportPage,{reset=false}={}){
  const request=++state.reportRequest;
  if(reset)state.reportSnapshot=null;
  const params=new URLSearchParams({page:String(page),page_size:String(REPORTS_PER_PAGE)});
  if(state.reportSnapshot)params.set('snapshot',state.reportSnapshot);
  if(state.kind!=='mine')params.set('status',state.kind==='returned'?'returned':'open');
  if(['lost','found'].includes(state.kind))params.set('kind',state.kind);
  if(state.kind==='returned')params.set('kind','found');
  for(const [name,value] of [['q',$('#search').value.trim()],['category',$('#category').value],['location',$('#location-filter')?.value||'']])if(value)params.set(name,value);
  $('#reports-grid').setAttribute('aria-busy','true');
  try{
    const result=await api((state.kind==='mine'?'/api/me/reports':'/api/reports')+'?'+params);
    if(request!==state.reportRequest)return;
    state.reports=result.items;state.reportMeta=result;state.reportPage=result.page;state.reportSnapshot=result.snapshot;
    renderReports();
    DQA11y.status($('#result-count'),$('#result-count').textContent);
  }catch(error){if(request===state.reportRequest){$('#reports-grid').innerHTML=empty('No pudimos cargar los reportes',error.message);toast(error.message);}}
  finally{if(request===state.reportRequest)$('#reports-grid').setAttribute('aria-busy','false');}
}
async function loadMatchSources(){
  if(state.matchReady)return;
  const items=[];let page=1,totalPages=1,snapshot='';
  do{
    const params=new URLSearchParams({page:String(page),page_size:'100',status:'open'});
    if(snapshot)params.set('snapshot',snapshot);
    const result=await api((isStaff()?'/api/reports':'/api/me/reports')+'?'+params);
    items.push(...result.items);snapshot=result.snapshot;totalPages=result.total_pages;page++;
  }while(page<=totalPages);
  state.matchReports=items;state.mine=isStaff()?[]:items;state.matchReady=true;
}
async function load(){
  const generation=++state.generation;
  try{
    state.matchReady=false;
    const [,claims,ai]=await Promise.all([loadReportPage(state.reportPage,{reset:true}),api('/api/claims'),api('/api/ai/status').catch(()=>({available:false}))]);
    if(generation!==state.generation)return;
    state.claims=claims.items;state.ai=ai;
    renderLocationOptions();renderClaims();
    if(state.view==='matches')await openMatches(state.matchSource);
    if(typeof loadNotifications==='function')await loadNotifications();
  }catch(error){if(generation!==state.generation)return;$('#claims-list').innerHTML=empty('No pudimos cargar las solicitudes',error.message);toast(error.message);}
}
async function showDetail(id){
  try{
    const report=await api('/api/reports/'+encodeURIComponent(id));
    state.selected=report;
    const alreadyClaimed=state.claims.some(c=>c.report_id===id&&c.claimant_id===state.user.id&&c.status!=='rejected');
    const canClaim=report.kind==='found'&&report.status==='open'&&!isStaff()&&!report.can_manage&&!alreadyClaimed;
    const staffPending=isStaff()?state.claims.filter(c=>c.report_id===id&&c.status==='pending').length:0;
    const staffApproved=isStaff()?state.claims.filter(c=>c.report_id===id&&c.status==='approved').length:0;
    const photos=(report.photos||[]).filter(photo=>photoURL(photo));
    const gallery=photos.length?`<div class="photo-gallery">${photos.map(photo=>`<img src="${photoURL(photo)}" alt="Fotografía del objeto ${escapeHTML(report.title)}" loading="lazy">`).join('')}</div>`:illustration(report.category,'detail-visual');
    const note=report.status==='returned'
      ?'Este caso ya cerró con una devolución verificada. Gracias a la comunidad por hacerlo posible.'
      :isStaff()
      ?(report.kind==='found'
        ?(staffPending||staffApproved
          ?`Este hallazgo tiene ${staffPending} ${staffPending===1?'solicitud pendiente':'solicitudes pendientes'} y ${staffApproved} ${staffApproved===1?'aprobada':'aprobadas'}.`
          :'Hallazgo abierto sin reclamaciones activas todavía. Puedes añadir fotografías o buscar coincidencias con IA.')
        :'Reporte de pérdida. Puedes buscar coincidencias con IA o vincularlo al aprobar una reclamación de esta persona.')
      :(report.kind==='found'
        ?'¿Crees que es tuyo? Comparte un detalle privado para que el personal revise tu solicitud.'
        :'¿Reconoces este objeto perdido? Si lo encontraste, registra un hallazgo y entrégalo al personal responsable del campus para que pueda verificar la devolución.');
    const primaryAction=isStaff()&&(staffPending||staffApproved)
      ?`<button class="button primary" id="detail-go-claims" data-target-filter="${staffPending?'pending':'approved'}" type="button">Revisar en el panel</button>`
      :canClaim?'<button class="button primary" id="begin-claim" type="button">Creo que es mío</button>'
      :alreadyClaimed?'<button class="button primary" id="see-my-claim" type="button">Ver mi reclamación</button>':'';
    const detailEyebrow=report.status==='returned'?'REENCUENTRO COMPLETADO':report.kind==='found'?'OBJETO ENCONTRADO':'OBJETO PERDIDO';
    $('#detail-content').innerHTML=`<div class="dialog-heading"><div><span class="eyebrow">${detailEyebrow}</span><h2>${escapeHTML(report.title)}</h2></div><button type="button" class="close-dialog" aria-label="Cerrar">×</button></div>${gallery}<span class="status ${report.status}">${statusNames[report.status]}</span><p class="detail-description">${escapeHTML(report.description)}</p><div class="detail-meta"><div><strong>LUGAR</strong>${escapeHTML(report.location)}</div><div><strong>FECHA APROXIMADA</strong>${dateLabel(report.event_date)}</div><div><strong>CATEGORÍA</strong>${escapeHTML(report.category)}</div></div>${report.can_manage&&report.status==='open'?`<div class="detail-tools">${state.ai.provider==='groq'?'<label class="form-note"><input type="checkbox" id="detail-ai-consent"> Permito analizar la nueva foto con Groq para buscar similitudes.</label>':''}<button class="button secondary" id="detail-edit" type="button">Editar reporte</button>${photos.length<MAX_REPORT_PHOTOS?'<label class="photo-add">Añadir fotografía<input id="detail-photo-input" type="file" accept="image/jpeg,image/png,image/webp"></label>':''}<button class="button secondary" id="detail-matches" type="button">Ver coincidencias con IA</button><p id="detail-upload-error" class="form-error" role="alert"></p><p class="form-note">Las fotografías son visibles a la comunidad autenticada. No subas pruebas privadas de propiedad aquí.</p></div>`:''}<p class="form-note">${note}</p><div class="dialog-actions"><button class="button secondary close-dialog" type="button">Cerrar</button>${primaryAction}</div>`;
    if(!$('#detail-dialog').open)DQA11y.openDialog($('#detail-dialog'));else DQA11y.focus($('#detail-content h2'));
  }catch(error){toast(error.message);}
}
function setKind(kind){clearTimeout(reportSearchTimer);state.kind=kind;state.reportPage=1;all('.filter-tab[data-kind]').forEach(button=>{button.classList.toggle('active',button.dataset.kind===kind);button.setAttribute('aria-pressed',String(button.dataset.kind===kind));});return loadReportPage(1,{reset:true});}
function renderEditPhotos(){
  const section=$('#edit-photos-section'),grid=$('#edit-photos-grid');
  if(!section||!grid)return;
  const photos=state.editingPhotos||[];
  if(!state.editingReportId||!photos.length){
    section.hidden=true;grid.innerHTML='';
  }else{
    section.hidden=false;
    grid.innerHTML=photos.map((photo,i)=>{
      const marked=state.pendingPhotoDeletes.has(photo.id);
      const src=photoURL(photo);
      return `<div class="edit-photo-card ${marked?'is-marked':''}">${src?`<img src="${src}" alt="Fotografía actual ${i+1}">`:''}${marked?'<span class="edit-photo-badge">Se eliminará al guardar</span>':''}<button type="button" class="button secondary edit-photo-toggle" data-toggle-delete-photo="${escapeHTML(photo.id)}" aria-pressed="${String(marked)}" aria-label="${marked?'Conservar':'Quitar'} fotografía ${i+1}">${marked?'Deshacer':'Quitar'}</button></div>`;
    }).join('');
  }
  if(state.editingReportId){
    const kept=photos.filter(p=>!state.pendingPhotoDeletes.has(p.id)).length;
    const remaining=Math.max(0,MAX_REPORT_PHOTOS-kept);
    $('#report-photo-field').hidden=remaining===0;
    $('#report-photo-help').textContent=remaining>0?`Opcional: puedes añadir hasta ${remaining} ${remaining===1?'fotografía adicional':'fotografías adicionales'} (${kept} ${kept===1?'actual':'actuales'}).`:'';
    all('.cloud-photo-consent').forEach(el=>el.hidden=remaining===0||state.ai.provider!=='groq');
  }
}
function openReport(kind='lost'){
  state.editingReportId=null;state.editingPhotos=[];state.pendingPhotoDeletes=new Set();
  const form=$('#report-form');form.reset();closeLocationSuggestions();
  $('#report-dialog-eyebrow').textContent='UN PASO PARA REENCONTRARSE';
  $('#report-dialog-title').textContent='Registrar un objeto';
  $('#report-submit').textContent='Publicar reporte';
  renderEditPhotos();
  $('#report-photo-field').hidden=false;
  $('#report-photo-help').textContent=DEFAULT_PHOTO_HELP;
  all('.cloud-photo-consent').forEach(el=>el.hidden=state.ai.provider!=='groq');
  form.elements.kind.value=kind;$('#report-error').textContent='';$('#event-date').value=localDate();$('#event-date').max=localDate();
  DQA11y.openDialog($('#report-dialog'));
}
function openEditReport(report){
  if(!report||report.status!=='open'||!report.can_manage)return;
  state.editingReportId=report.id;
  state.editingPhotos=[...(report.photos||[])];
  state.pendingPhotoDeletes=new Set();
  const form=$('#report-form');form.reset();closeLocationSuggestions();
  $('#report-dialog-eyebrow').textContent='ACTUALIZAR DETALLES DEL REPORTE';
  $('#report-dialog-title').textContent='Editar reporte';
  $('#report-submit').textContent='Guardar cambios';
  form.elements.kind.value=report.kind||'lost';
  const catSelect=form.elements.category;
  if(report.category&&![...catSelect.options].some(opt=>opt.value===report.category)){
    const extra=document.createElement('option');extra.value=report.category;extra.textContent=report.category;catSelect.appendChild(extra);
  }
  catSelect.value=report.category||'Otros';
  form.elements.title.value=report.title||'';
  form.elements.description.value=report.description||'';
  form.elements.location.value=report.location||'';
  $('#event-date').max=localDate();
  form.elements.event_date.value=report.event_date||localDate();
  renderEditPhotos();
  $('#report-error').textContent='';
  DQA11y.openDialog($('#report-dialog'));
}
function validateFiles(files,limit=MAX_REPORT_PHOTOS){
  if(files.length>limit)throw new Error(`Puedes añadir hasta ${limit} ${limit===1?'fotografía':'fotografías'} en esta carga.`);
  for(const file of files){if(!['image/jpeg','image/png','image/webp'].includes(file.type))throw new Error('Elige fotografías JPEG, PNG o WebP.');if(file.size>6*1024*1024)throw new Error('Cada fotografía debe ocupar como máximo 6 MiB.');}
}
async function uploadPhotos(id,files,consent=false){for(const file of files)await api(`/api/reports/${id}/photos`,{method:'POST',headers:{'Content-Type':file.type,'X-DQ-AI-Consent':String(consent)},body:file});}
async function preparePhotos(files,limit=MAX_REPORT_PHOTOS){
  validateFiles(files,limit);
  const prepared=[];
  for(const file of files){
    if(file.type!=='image/jpeg'){prepared.push(file);continue;}
    let image;
    try{
      image=await createImageBitmap(file,{imageOrientation:'from-image'});
      const scale=Math.min(1,2560/Math.max(image.width,image.height));
      const canvas=document.createElement('canvas');
      canvas.width=Math.max(1,Math.round(image.width*scale));canvas.height=Math.max(1,Math.round(image.height*scale));
      const context=canvas.getContext('2d');
      if(!context)throw new Error();
      context.drawImage(image,0,0,canvas.width,canvas.height);
      const photo=await new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',0.88));
      if(!photo||photo.type!=='image/jpeg'||photo.size>6*1024*1024)throw new Error();
      prepared.push(photo);
    }catch(error){throw new Error('No pudimos preparar una fotografía JPEG. Elige otra imagen o expórtala como JPEG e intenta de nuevo.');}
    finally{image?.close();}
  }
  return prepared;
}
function matchCandidates(){
  const reports=[...state.matchReports];
  if(state.selected?.can_manage&&state.selected.status==='open'&&!reports.some(report=>report.id===state.selected.id))reports.push(state.selected);
  return reports.filter(report=>report.can_manage&&report.status==='open'&&(!state.ai.demo_only||state.ai.demo_report_ids?.includes(report.id)));
}
function renderMatchControls(){
  const candidates=matchCandidates();
  if(!candidates.some(report=>report.id===state.matchSource))state.matchSource=candidates[0]?.id||'';
  if(!candidates.length){
    $('#match-source').innerHTML='<option value="">Primero registra un objeto</option>';
  }else if(isStaff()){
    const found=candidates.filter(r=>r.kind==='found');
    const lost=candidates.filter(r=>r.kind==='lost');
    const group=(label,items)=>items.length?`<optgroup label="${label}">${items.map(r=>`<option value="${r.id}">${escapeHTML(r.title)} · ${escapeHTML(r.location)}</option>`).join('')}</optgroup>`:'';
    $('#match-source').innerHTML=group('Objetos encontrados',found)+group('Objetos perdidos',lost);
  }else{
    $('#match-source').innerHTML=candidates.map(report=>`<option value="${report.id}">${escapeHTML(report.title)} · ${report.kind==='lost'?'Perdido':'Encontrado'}</option>`).join('');
  }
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
async function openApproveDialog(claimId){
  const claim=state.claims.find(item=>item.id===claimId);if(!claim)return;
  const code=caseCode(claim.id);
  $('#approve-claim-id').value=claim.id;
  $('#approve-found-id').value=claim.report_id;
  $('#approve-error').textContent='';
  $('#approve-summary').innerHTML=`<p><strong>${escapeHTML(claim.report_title)}</strong> · ${code}</p>${claim.claimant_name||claim.claimant_email?`<p class="muted">Solicitante: ${escapeHTML(claim.claimant_name||'Miembro registrado')}${claim.claimant_email?' ('+escapeHTML(claim.claimant_email)+')':''}</p>`:''}<p class="dialog-evidence"><strong>Evidencia privada:</strong> ${escapeHTML(claim.evidence)}</p>`;
  $('#approve-instructions').value=`Acércate al punto de objetos encontrados del campus con tu carné universitario o identificación y presenta el código ${code}.`;
  $('#approve-link-section').hidden=true;
  $('#approve-link-empty').hidden=true;
  $('#approve-lost-id').innerHTML='';
  DQA11y.openDialog($('#approve-dialog'));
  try{
    const result=await api('/api/claims/'+claimId+'/recovery-candidates');
    if($('#approve-claim-id').value!==claimId)return;
    if(result.items.length){
      $('#approve-lost-id').innerHTML='<option value="">No vincular por ahora</option>'+result.items.map(item=>`<option value="${item.id}">${escapeHTML(item.title)} · ${escapeHTML(dateLabel(item.event_date))}</option>`).join('');
      if(result.items.length===1)$('#approve-lost-id').value=result.items[0].id;
      $('#approve-link-section').hidden=false;
    }else{
      $('#approve-link-empty').hidden=false;
    }
  }catch(error){/* Si falla la precarga opcional, el responsable igual puede aprobar y vincular luego. */}
}
function openRejectDialog(claimId){
  const claim=state.claims.find(item=>item.id===claimId);if(!claim)return;
  $('#reject-claim-id').value=claim.id;
  $('#reject-error').textContent='';
  $('#reject-summary').innerHTML=`<p><strong>${escapeHTML(claim.report_title)}</strong> · ${caseCode(claim.id)}</p>${claim.claimant_name?`<p class="muted">Solicitante: ${escapeHTML(claim.claimant_name)}</p>`:''}`;
  DQA11y.openDialog($('#reject-dialog'));
}
function openReturnDialog(claimId){
  const claim=state.claims.find(item=>item.id===claimId);if(!claim)return;
  state.returnId=claimId;
  const competing=state.claims.filter(item=>item.report_id===claim.report_id&&item.id!==claim.id&&item.status==='pending').length;
  $('#return-error').textContent='';
  $('#return-confirm-input').checked=false;
  $('#return-summary').innerHTML=`<p><strong>${escapeHTML(claim.report_title)}</strong> · ${caseCode(claim.id)}</p>${claim.claimant_name||claim.claimant_email?`<p class="muted">Entrega a: ${escapeHTML(claim.claimant_name||'Miembro registrado')}${claim.claimant_email?' ('+escapeHTML(claim.claimant_email)+')':''}</p>`:''}<ul><li>Se cerrará el reporte de hallazgo como <strong>devuelto</strong>.</li>${claim.linked_lost_report_id?`<li>Se cerrará también la pérdida vinculada (<strong>${escapeHTML(claim.linked_lost_report_title||'Reporte de pérdida')}</strong>) y contará como 1 par recuperado.</li>`:'<li>Entrega sin pérdida vinculada (se registrará aparte en indicadores).</li>'}${competing?`<li>Se rechazarán automáticamente <strong>${competing}</strong> ${competing===1?'solicitud pendiente restante':'solicitudes pendientes restantes'} de este objeto.</li>`:''}</ul>`;
  DQA11y.openDialog($('#return-dialog'));
}
async function fetchRun(id,source){
  clearTimeout(state.pollTimer);
  try{const run=await api('/api/match-runs/'+id);if(source!==state.matchSource||state.view!=='matches')return;state.matchRun=run;renderMatchRun();if(['queued','running'].includes(run.status))state.pollTimer=setTimeout(()=>fetchRun(id,source),2000);}
  catch(error){$('#matching-error').textContent=error.message;}
}
async function openMatches(id){
  clearTimeout(state.pollTimer);
  if(id)state.matchSource=id;
  try{await loadMatchSources();}catch(error){$('#matching-error').textContent=error.message;return;}
  renderMatchControls();state.matchRun=null;$('#matching-error').textContent='';renderMatchRun();
  if(!state.matchSource)return;
  const source=state.matchSource;
  try{const run=await api(`/api/reports/${source}/matches`);if(source!==state.matchSource)return;state.matchRun=run;renderMatchRun();if(run.id&&['queued','running'].includes(run.status))fetchRun(run.id,source);}
  catch(error){$('#matching-error').textContent=error.message;}
}
all('.nav-item').forEach(button=>button.addEventListener('click',()=>setView(button.dataset.view)));
all('.filter-tab[data-kind]').forEach(button=>button.addEventListener('click',()=>setKind(button.dataset.kind)));
all('[data-claim-filter]').forEach(button=>button.addEventListener('click',()=>setClaimFilter(button.dataset.claimFilter)));
let reportSearchTimer;
$('#search').addEventListener('input',()=>{state.reportRequest++;clearTimeout(reportSearchTimer);reportSearchTimer=setTimeout(()=>loadReportPage(1,{reset:true}),250);});
$('#category').addEventListener('change',()=>loadReportPage(1,{reset:true}));
$('#location-filter').addEventListener('change',()=>loadReportPage(1,{reset:true}));
const reportLocInput=$('#report-location');
if(reportLocInput){
  reportLocInput.addEventListener('focus',()=>renderLocationSuggestions(reportLocInput.value));
  reportLocInput.addEventListener('input',()=>renderLocationSuggestions(reportLocInput.value));
  reportLocInput.addEventListener('keydown',event=>{
    const list=$('#location-suggestions');
    if(event.key==='ArrowDown'){event.preventDefault();if(list.hidden)renderLocationSuggestions(reportLocInput.value);moveLocationSelection(1);}
    else if(event.key==='ArrowUp'&&!list.hidden){event.preventDefault();moveLocationSelection(-1);}
    else if(event.key==='Enter'&&!list.hidden&&activeLocationIndex>=0){
      const active=list.querySelector('.location-option.is-active');
      if(active){event.preventDefault();pickLocationSuggestion(active.dataset.locationOption);}
    }else if(event.key==='Escape'&&!list.hidden){event.preventDefault();event.stopPropagation();closeLocationSuggestions();}
  });
  reportLocInput.addEventListener('blur',()=>setTimeout(closeLocationSuggestions,140));
}
$('#location-suggestions')?.addEventListener('pointerdown',event=>{
  const opt=event.target.closest('[data-location-option]');
  if(opt){event.preventDefault();pickLocationSuggestion(opt.dataset.locationOption);}
});
$('#show-found').addEventListener('click',()=>{setKind('found');});
$('#role').addEventListener('change',async event=>{
  const selected=event.target.value,previous=state.user.profile;event.target.disabled=true;
  try{const result=await api('/api/auth/profile',{method:'POST',body:JSON.stringify({profile:selected})});state.user=result.user;renderProfile();}
  catch(error){event.target.value=previous;toast(error.message);}finally{event.target.disabled=isStaff();}
});
$('#logout').addEventListener('click',async event=>{event.target.disabled=true;try{await api('/api/auth/logout',{method:'POST'});clearTimeout(state.pollTimer);state.user=null;state.csrf='';location.assign('/login');}catch(error){$('#detail-upload-error').textContent=error.message;toast(error.message);event.target.disabled=false;}});
$('#new-report').addEventListener('click',()=>openReport(isStaff()||profile()==='finder'?'found':'lost'));
$('#staff-new-found').addEventListener('click',()=>openReport('found'));
$('#cloud-ai-consent').addEventListener('change',renderMatchControls);
$('#match-source').addEventListener('change',event=>openMatches(event.target.value));
$('#refresh-matching').addEventListener('click',async()=>{try{state.ai=await api('/api/ai/status');await openMatches(state.matchSource);}catch(error){$('#matching-error').textContent=error.message;}});
$('#start-matching').addEventListener('click',async()=>{
  state.matchStarting=true;$('#matching-error').textContent='';const source=state.matchSource;renderMatchRun();
  try{const run=await api(`/api/reports/${source}/match-runs`,{method:'POST',body:JSON.stringify({cloud_ai_consent:$('#cloud-ai-consent').checked})});state.matchStarting=false;state.matchRun=run;renderMatchRun();await fetchRun(run.id,source);}
  catch(error){state.matchStarting=false;$('#matching-error').textContent=error.message;renderMatchRun();}
});
document.addEventListener('change',async event=>{
  if(event.target.id!=='detail-photo-input')return;
  const files=[...event.target.files];if(!files.length)return;event.target.disabled=true;
  try{const photos=await preparePhotos(files,1);const id=state.selected.id;await uploadPhotos(id,photos,$('#detail-ai-consent')?.checked===true);await load();await showDetail(id);toast('Fotografía guardada sin metadatos de ubicación.');}
  catch(error){toast(error.message);event.target.disabled=false;}
});
document.addEventListener('click',async event=>{
  const close=event.target.closest('.close-dialog');if(close){close.closest('dialog').close();return;}
  const repPage=event.target.closest('[data-reports-page]');if(repPage&&!repPage.disabled){const next=Number(repPage.dataset.reportsPage);if(Number.isInteger(next)&&next>=1){await loadReportPage(next);DQA11y.focus($('#reports-pagination').querySelector('[aria-current="page"]')||$('#result-count'));}return;}
  const jumpKind=event.target.closest('[data-jump-kind]');if(jumpKind){setKind(jumpKind.dataset.jumpKind);return;}
  const jump=event.target.closest('[data-staff-jump]');
  if(jump){
    const target=jump.dataset.staffJump;
    if(target==='found-reports'){setKind('found');setView('reports');}
    else if(target==='metrics'){setView('metrics');}
    else{setClaimFilter(target);}
    return;
  }
  const report=event.target.closest('[data-report],[data-open-report]');if(report){await showDetail(report.dataset.report||report.dataset.openReport);return;}
  if(event.target.closest('#begin-claim')){$('#detail-dialog').close();$('#claim-form').reset();$('#claim-error').textContent='';$('#claim-object-title').textContent=state.selected.title;DQA11y.openDialog($('#claim-dialog'));return;}
  if(event.target.closest('#see-my-claim')){$('#detail-dialog').close();setView('claims');return;}
  const goClaims=event.target.closest('#detail-go-claims');if(goClaims){$('#detail-dialog').close();setClaimFilter(goClaims.dataset.targetFilter||'pending');setView('claims');return;}
  const togglePhoto=event.target.closest('[data-toggle-delete-photo]');
  if(togglePhoto){
    const pid=togglePhoto.dataset.toggleDeletePhoto;
    if(state.pendingPhotoDeletes.has(pid))state.pendingPhotoDeletes.delete(pid);
    else state.pendingPhotoDeletes.add(pid);
    renderEditPhotos();
    return;
  }
  if(event.target.closest('#detail-edit')){const current=state.selected;$('#detail-dialog').close();if(current)openEditReport(current);return;}
  if(event.target.closest('#detail-matches')){const id=state.selected.id;$('#detail-dialog').close();state.matchSource=id;setView('matches');return;}
  const approve=event.target.closest('[data-open-approve]');if(approve){await openApproveDialog(approve.dataset.openApprove);return;}
  const reject=event.target.closest('[data-open-reject]');if(reject){openRejectDialog(reject.dataset.openReject);return;}
  const returned=event.target.closest('[data-return]');if(returned){openReturnDialog(returned.dataset.return);return;}
});
$('#report-dialog')?.addEventListener('close',()=>{state.editingReportId=null;state.editingPhotos=[];state.pendingPhotoDeletes=new Set();});
function submit(form,errorSelector,operation){form.addEventListener('submit',async event=>{event.preventDefault();const button=form.querySelector('[type="submit"]');button.disabled=true;$(errorSelector).textContent='';try{await operation(new FormData(form));}catch(error){DQA11y.error($(errorSelector),error.message);}finally{button.disabled=false;}});}
submit($('#report-form'),'#report-error',async data=>{
  const editId=state.editingReportId;
  const payload=Object.fromEntries(data);delete payload.photos;
  if(editId){
    const deletes=[...state.pendingPhotoDeletes];
    const kept=(state.editingPhotos||[]).filter(p=>!state.pendingPhotoDeletes.has(p.id)).length;
    const remaining=Math.max(0,MAX_REPORT_PHOTOS-kept);
    const rawFiles=[...$('#report-photos').files];
    const files=rawFiles.length?await preparePhotos(rawFiles,remaining):[];
    const report=await api(`/api/reports/${editId}/edit`,{method:'POST',body:JSON.stringify(payload)});
    let photoError='';
    for(const photoId of deletes){
      try{await api(`/api/reports/${report.id}/photos/${photoId}/delete`,{method:'POST'});}
      catch(error){photoError=error.message;}
    }
    if(files.length){
      try{await uploadPhotos(report.id,files,$('#report-ai-consent').checked);}
      catch(error){photoError=photoError?photoError+' · '+error.message:error.message;}
    }
    state.editingReportId=null;state.editingPhotos=[];state.pendingPhotoDeletes=new Set();$('#report-dialog').close();
    await load();await showDetail(report.id);
    if(photoError)$('#detail-upload-error').textContent='Los cambios de texto se guardaron, pero hubo un problema con las fotos: '+photoError;
    toast(photoError?'Reporte actualizado con avisos en fotografías: '+photoError:'Reporte actualizado.');
    return;
  }
  const files=await preparePhotos([...$('#report-photos').files]);
  const report=await api('/api/reports',{method:'POST',body:JSON.stringify(payload)});$('#report-dialog').close();
  let photoError='';try{await uploadPhotos(report.id,files,$('#report-ai-consent').checked);}catch(error){photoError=error.message;}
  $('#search').value='';$('#category').value='';$('#location-filter').value='';setKind(isStaff()&&report.kind==='found'?'found':'mine');setView('reports');await load();await showDetail(report.id);
  if(photoError)$('#detail-upload-error').textContent='El reporte está guardado, pero faltan fotos: '+photoError;
  toast(photoError?'Tu reporte está guardado. No se completó la carga de todas las fotos: '+photoError:'Reporte guardado. Ya puedes buscar coincidencias.');
});
submit($('#claim-form'),'#claim-error',async data=>{await api(`/api/reports/${state.selected.id}/claims`,{method:'POST',body:JSON.stringify(Object.fromEntries(data))});$('#claim-dialog').close();await load();setView('claims');toast('Reclamación enviada. Tus detalles se mantienen privados.');});
submit($('#approve-form'),'#approve-error',async()=>{
  const claimId=$('#approve-claim-id').value,foundId=$('#approve-found-id').value;
  const instructions=$('#approve-instructions').value.trim();
  const lostId=!$('#approve-link-section').hidden?$('#approve-lost-id').value:'';
  await api(`/api/claims/${claimId}/review`,{method:'POST',body:JSON.stringify({decision:'approved',pickup_instructions:instructions||null})});
  let linked=false,linkError='';
  if(lostId){
    try{await api('/api/report-links',{method:'POST',body:JSON.stringify({lost_report_id:lostId,found_report_id:foundId})});linked=true;}
    catch(error){linkError=error.message;}
  }
  $('#approve-dialog').close();
  state.claimFilter='approved';state.claimFilterChosen=true;
  await load();DQA11y.focusHeading($('#claims-view'));
  toast(linkError?'Reclamación aprobada, pero no se pudo vincular la pérdida: '+linkError:linked?'Reclamación aprobada y pérdida vinculada. Lista para entrega física.':'Reclamación aprobada. Instrucciones de retiro enviadas.');
});
submit($('#reject-form'),'#reject-error',async()=>{
  const claimId=$('#reject-claim-id').value;
  await api(`/api/claims/${claimId}/review`,{method:'POST',body:JSON.stringify({decision:'rejected'})});
  $('#reject-dialog').close();await load();DQA11y.focusHeading($('#claims-view'));
  toast('Reclamación marcada como no aprobada.');
});
submit($('#return-form'),'#return-error',async()=>{
  await api(`/api/claims/${state.returnId}/return`,{method:'POST'});
  $('#return-dialog').close();await load();DQA11y.focusHeading($('#claims-view'));
  launchConfetti();
  toast('¡Entrega confirmada! Otro objeto volvió a casa.');
});
async function boot(){
  try{
    const session=await api('/api/auth/me');state.user=session.user;state.csrf=session.csrf_token;renderProfile();await load();
    const params=new URLSearchParams(location.search);
    await initLifecycle();
    if(['lost','found'].includes(params.get('report'))){openReport(params.get('report'));}
    else if(params.has('object')){await showDetail(params.get('object'));}
    else if(['claims','matches','notifications','about','metrics'].includes(params.get('view'))){
      if(params.has('source'))state.matchSource=params.get('source');
      if(params.get('view')==='claims'&&params.has('claim')&&isStaff()){
        const target=state.claims.find(c=>c.id===params.get('claim'));
        if(target){state.claimFilter=target.status==='pending'?'pending':target.status==='approved'?'approved':'history';state.claimFilterChosen=true;}
      }
      setView(params.get('view'));
    }else if(isStaff()){
      setView('claims');
    }
  }catch(error){if(state.user)toast(error.message);}
}
$('#reports-grid').innerHTML=empty('Conectando con tu comunidad','Estamos cargando los reportes de tu cuenta.');
document.addEventListener('DOMContentLoaded',boot,{once:true});
