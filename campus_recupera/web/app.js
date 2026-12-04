'use strict';
const $ = (selector) => document.querySelector(selector);
const all = (selector) => [...document.querySelectorAll(selector)];
const state = {role: 'student', view: 'reports', kind: 'all', reports: [], claims: [], selected: null, returnId: null, generation: 0};
const escapeHTML = (value) => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const statusNames = {pending: 'Pendiente de revisión', approved: 'Aprobada · lista para entrega', rejected: 'No aprobada', returned: 'Devuelto', open: 'Abierto'};
const isStaff = () => state.role === 'custodian';
const dateLabel = value => new Intl.DateTimeFormat('es-PA',{day:'numeric',month:'short'}).format(new Date(value+'T12:00:00'));
const localDate = () => new Intl.DateTimeFormat('en-CA',{timeZone:'America/Panama',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
let toastTimer;
function toast(message) { $('#toast').textContent = message; $('#toast').hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => { $('#toast').hidden = true; }, 4200); }
async function api(path, options = {}, role = state.role) {
  const response = await fetch(path, {...options, headers: {'Content-Type':'application/json','X-Demo-Role':role,...options.headers}});
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || 'No se pudo completar la solicitud.');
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
function illustration(category, extra = '') {
  const key = category === 'Botellas' ? 'bottle' : category === 'Tecnología' ? 'headphones' : category === 'Libros y útiles' ? 'book' : category === 'Llaves' ? 'keys' : category === 'Bolsos' ? 'bag' : 'other';
  const style = {bottle:'botellas',headphones:'tecnologia',book:'libros',keys:'llaves',bag:'bolsos',other:'otros'}[key];
  return `<div class="object-visual ${style} ${extra}"><svg viewBox="0 0 170 160" aria-hidden="true">${shapes[key]}</svg><span class="illustration-label">ILUSTRACIÓN DE CATEGORÍA</span></div>`;
}
function empty(title, description) { return `<div class="empty-state"><h3>${escapeHTML(title)}</h3><p>${escapeHTML(description)}</p></div>`; }
function setView(view) {
  state.view = view;
  for (const name of ['reports','claims','about']) $(`#${name}-view`).hidden = name !== view;
  all('.nav-item').forEach(button => button.classList.toggle('active',button.dataset.view === view));
  $('#breadcrumb-current').textContent = view === 'reports' ? 'Objetos perdidos y encontrados' : view === 'claims' ? (isStaff() ? 'Panel del responsable' : 'Mis reclamaciones') : 'Sobre el proyecto';
  if (view === 'claims') renderClaims();
}
function renderReports() {
  const query = $('#search').value.trim().toLocaleLowerCase('es');
  const category = $('#category').value;
  const reports = state.reports.filter(report => (state.kind === 'all' || report.kind === state.kind) && (!category || report.category === category) && (!query || [report.title,report.description,report.location].some(value => value.toLocaleLowerCase('es').includes(query))));
  $('#stat-open').textContent = state.reports.filter(r => r.status === 'open').length;
  $('#stat-found').textContent = state.reports.filter(r => r.kind === 'found' && r.status === 'open').length;
  $('#stat-returned').textContent = state.reports.filter(r => r.status === 'returned').length;
  $('#result-count').textContent = `${reports.length} ${reports.length === 1 ? 'reporte' : 'reportes'}`;
  $('#reports-grid').innerHTML = reports.length ? reports.map(report => `<button class="report-card" data-report="${escapeHTML(report.id)}" aria-label="Ver ${escapeHTML(report.title)}">${illustration(report.category).replace('</div>', `<span class="object-kind ${report.kind === 'lost' ? 'lost' : ''}">${report.kind === 'lost' ? 'Perdido' : 'Encontrado'}</span></div>`)}<div class="card-body"><div class="card-category">${escapeHTML(report.category)}</div><h3 class="card-title">${escapeHTML(report.title)}</h3><p class="card-description">${escapeHTML(report.description)}</p><div class="card-meta"><span>${escapeHTML(report.location)}</span><time datetime="${escapeHTML(report.event_date)}">${dateLabel(report.event_date)}</time></div></div>${report.status === 'returned' ? '<span class="card-returned">Devuelto a su propietario</span>' : ''}</button>`).join('') : empty('No hay reportes con esos filtros','Prueba otra palabra, lugar o categoría.');
}

function renderProfile() {
  const profiles = {
    student: {title: 'Sigue <em>la pista.</em>', description: 'Tu próximo reencuentro puede estar en estos reportes.', hero: 'Lo perdiste.<br><em>No lo des por perdido.</em>', copy: 'Una botella, unos audífonos, un cuaderno con mil apuntes. Quizás alguien ya encontró lo que buscas.', action: 'Registrar un objeto'},
    finder: {title: 'Alguien <em>lo busca.</em>', description: 'Lo que encontraste puede ser justo lo que alguien extraña.', hero: 'Un hallazgo.<br><em>Una buena noticia.</em>', copy: 'No sabes de quién es, pero puedes ayudar a que vuelva. Comparte el hallazgo y conecta las pistas.', action: 'Registrar un hallazgo'},
    custodian: {title: 'Cada objeto,<br><em>de vuelta.</em>', description: 'Revisa las solicitudes y acompaña el último paso del reencuentro.', hero: 'La comunidad conecta.<br><em>Tú cierras la historia.</em>', copy: 'Cada entrega empieza con una buena revisión. Consulta la evidencia privada y registra la devolución en el panel del responsable.', action: 'Registrar un objeto'}
  };
  const profile = profiles[state.role];
  $('#reports-heading').innerHTML = profile.title;
  $('#reports-subtitle').textContent = profile.description;
  $('#profile-hero-heading').innerHTML = profile.hero;
  $('#profile-hero-description').textContent = profile.copy;
  $('#new-report-label').textContent = profile.action;
  document.body.dataset.profile = state.role;
}

function renderClaims() {
  $('#claims-nav-label').textContent = isStaff() ? 'Panel del responsable' : 'Mis reclamaciones';
  $('#claims-heading').innerHTML = isStaff() ? 'Entregas <em>con cuidado.</em>' : 'Tus <em>reencuentros.</em>';
  $('#claims-subtitle').textContent = isStaff() ? 'Revisa la evidencia y acompaña el último paso del reencuentro.' : 'Consulta el estado de tu solicitud y sus próximos pasos.';
  $('#claims-guidance').textContent = isStaff() ? 'La aprobación confirma la revisión. Registra la devolución solo después de verificar y entregar el objeto.' : 'Tus detalles de propiedad son privados. El personal responsable revisará tu solicitud antes de coordinar la entrega.';
  $('#claims-list').innerHTML = state.claims.length ? state.claims.map(claim => `<article class="claim-row"><div class="claim-row-head"><div><h2>${escapeHTML(claim.report_title)}</h2><span class="muted">${escapeHTML(claim.report_location)}</span></div><span class="status ${escapeHTML(claim.status)}">${statusNames[claim.status]}</span></div><div class="claim-evidence"><strong>EVIDENCIA PRIVADA</strong>${escapeHTML(claim.evidence)}</div><div class="muted">Solicitud ${escapeHTML(claim.id.slice(0,8))} · ${new Intl.DateTimeFormat('es-PA',{timeZone:'America/Panama',day:'numeric',month:'short'}).format(new Date(claim.created_at))}</div>${isStaff() && claim.status === 'pending' ? `<div class="claim-actions"><button class="button primary" data-review="${claim.id}" data-decision="approved">Aprobar reclamación</button><button class="button secondary" data-review="${claim.id}" data-decision="rejected">No aprobar</button></div>` : ''}${isStaff() && claim.status === 'approved' ? `<div class="claim-actions"><button class="button primary" data-return="${claim.id}">Registrar devolución</button></div>` : ''}${!isStaff() && claim.status === 'approved' ? '<p class="form-note">Tu solicitud fue aprobada. Coordina la entrega con el personal responsable.</p>' : ''}</article>`).join('') : empty(isStaff() ? 'No hay solicitudes por revisar' : 'Todavía no tienes reclamaciones', isStaff() ? 'Las nuevas solicitudes aparecerán aquí.' : 'Si encuentras tu objeto entre los reportes, abre su detalle para reclamarlo.');
}
async function load() {
  const generation = ++state.generation;
  const role = state.role;
  try {
    const [reports, claims] = await Promise.all([api('/api/reports', {}, role),api('/api/claims', {}, role)]);
    if (generation !== state.generation) return;
    state.reports = reports.items; state.claims = claims.items;
    renderReports(); renderClaims();
  } catch (error) {
    if (generation !== state.generation) return;
    $('#reports-grid').innerHTML = empty('No pudimos cargar los reportes',error.message);
    $('#claims-list').innerHTML = empty('No pudimos cargar las solicitudes',error.message);
    toast(error.message);
  }
}
function showDetail(id) {
  const report = state.reports.find(item => item.id === id);
  if (!report) return;
  state.selected = report;
  const alreadyClaimed = state.claims.some(c => c.report_id === id && c.claimant_id === (state.role === 'student' ? 'student-demo' : state.role === 'finder' ? 'finder-demo' : 'custodian-demo') && c.status !== 'rejected');
  const canClaim = report.kind === 'found' && report.status === 'open' && !isStaff() && !alreadyClaimed;
  $('#detail-content').innerHTML = `<div class="dialog-heading"><div><span class="eyebrow">${report.kind === 'found' ? 'OBJETO ENCONTRADO' : 'OBJETO PERDIDO'}</span><h2>${escapeHTML(report.title)}</h2></div><button type="button" class="close-dialog" aria-label="Cerrar">×</button></div>${illustration(report.category,'detail-visual')}<span class="status ${report.status}">${statusNames[report.status]}</span><p class="detail-description">${escapeHTML(report.description)}</p><div class="detail-meta"><div><strong>LUGAR</strong>${escapeHTML(report.location)}</div><div><strong>FECHA APROXIMADA</strong>${dateLabel(report.event_date)}</div><div><strong>CATEGORÍA</strong>${escapeHTML(report.category)}</div></div><p class="form-note">${report.kind === 'found' ? '¿Crees que es tuyo? Comparte un detalle privado para que el personal pueda revisar tu solicitud.' : 'Este reporte ayuda a dar visibilidad al objeto perdido. Las coincidencias automáticas estarán disponibles en una siguiente etapa.'}</p><div class="dialog-actions"><button class="button secondary close-dialog" type="button">Cerrar</button>${canClaim ? '<button class="button primary" id="begin-claim">Creo que es mío</button>' : alreadyClaimed ? '<button class="button primary" id="see-my-claim">Ver mi reclamación</button>' : ''}</div>`;
  $('#detail-dialog').showModal();
}
function setKind(kind) {
  state.kind = kind;
  all('.filter-tab').forEach(button => {button.classList.toggle('active',button.dataset.kind === kind);button.setAttribute('aria-pressed',button.dataset.kind === kind ? 'true' : 'false');});
  renderReports();
}
all('.nav-item').forEach(button => button.addEventListener('click',() => setView(button.dataset.view)));
all('.filter-tab').forEach(button => button.addEventListener('click',() => setKind(button.dataset.kind)));
$('#search').addEventListener('input', renderReports);
$('#category').addEventListener('change', renderReports);
$('#show-found').addEventListener('click',() => {setKind('found');$('#reports-title').scrollIntoView({behavior:'smooth',block:'start'});});
$('#role').addEventListener('change', async event => {
  state.role = event.target.value;
  state.claims = []; state.selected = null;
  all('dialog[open]').forEach(dialog => dialog.close());
  renderProfile(); renderClaims(); setView(state.view); await load();
});
function openReport(kind = 'lost') { $('#report-form').reset(); $('#report-form').elements.kind.value = kind; $('#report-error').textContent = ''; $('#event-date').value = localDate(); $('#event-date').max = localDate(); $('#report-dialog').showModal(); }
$('#new-report').addEventListener('click', () => openReport(state.role === 'finder' ? 'found' : 'lost'));
document.addEventListener('click', async event => {
  const close = event.target.closest('.close-dialog');
  if (close) {close.closest('dialog').close(); return;}
  const report = event.target.closest('[data-report]');
  if (report) return showDetail(report.dataset.report);
  if (event.target.closest('#begin-claim')) {
    $('#detail-dialog').close(); $('#claim-form').reset(); $('#claim-error').textContent = '';
    $('#claim-object-title').textContent = state.selected.title; $('#claim-dialog').showModal(); return;
  }
  if (event.target.closest('#see-my-claim')) {$('#detail-dialog').close();setView('claims');return;}
  const review = event.target.closest('[data-review]');
  if (review) {
    review.disabled = true;
    try { await api(`/api/claims/${review.dataset.review}/review`, {method:'POST',body:JSON.stringify({decision:review.dataset.decision})}); await load(); toast(review.dataset.decision === 'approved' ? 'Reclamación aprobada. La entrega aún debe registrarse.' : 'Reclamación no aprobada.'); }
    catch (error) {toast(error.message);}
    finally {review.disabled = false;}
  }
  const returned = event.target.closest('[data-return]');
  if (returned) {state.returnId = returned.dataset.return;$('#return-error').textContent='';$('#return-dialog').showModal();}
});
function submit(form, errorSelector, operation) {
  form.addEventListener('submit', async event => {
    event.preventDefault(); const button = form.querySelector('[type="submit"]'); button.disabled = true; $(errorSelector).textContent = '';
    try {await operation(new FormData(form));} catch (error) {$(errorSelector).textContent = error.message;} finally {button.disabled = false;}
  });
}
submit($('#report-form'),'#report-error',async data => {
  await api('/api/reports',{method:'POST',body:JSON.stringify(Object.fromEntries(data))});
  $('#report-dialog').close(); state.kind='all';$('#search').value='';$('#category').value='';setKind('all');setView('reports');await load();toast('Tu reporte ya está publicado. Gracias por conectar a la comunidad.');
});
submit($('#claim-form'),'#claim-error',async data => {
  await api(`/api/reports/${state.selected.id}/claims`,{method:'POST',body:JSON.stringify(Object.fromEntries(data))});
  $('#claim-dialog').close();await load();setView('claims');toast('Reclamación enviada. Tus detalles se mantienen privados.');
});
submit($('#return-form'),'#return-error',async () => {
  await api(`/api/claims/${state.returnId}/return`,{method:'POST'});
  $('#return-dialog').close();await load();toast('Devolución registrada. Otro objeto de vuelta a casa.');
});
renderProfile();
$('#reports-grid').innerHTML=empty('Cargando reportes','Un momento, estamos consultando los objetos del campus.');
load().then(() => {
  const params = new URLSearchParams(window.location.search);
  if (params.get('report') === 'lost' || params.get('report') === 'found') openReport(params.get('report'));
  else if (params.has('object')) showDetail(params.get('object'));
});
