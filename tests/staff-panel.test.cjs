'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const path=require('node:path');

const source=fs.readFileSync(path.join(__dirname,'../campus_recupera/web/app.js'),'utf8');

function makeNode(selector=''){
  const classes=new Set();
  const attrs={};
  const listeners={};
  return {
    selector,hidden:false,disabled:false,checked:false,open:false,value:'',textContent:'',innerHTML:'',dataset:{},elements:{kind:{value:''}},files:[],
    classList:{add(c){classes.add(c);},remove(c){classes.delete(c);},toggle(c,force){if(force===undefined)force=!classes.has(c);if(force)classes.add(c);else classes.delete(c);return force;},contains(c){return classes.has(c);}},
    setAttribute(k,v){attrs[k]=String(v);},getAttribute(k){return attrs[k];},removeAttribute(k){delete attrs[k];},
    addEventListener(type,fn){(listeners[type]=listeners[type]||[]).push(fn);},
    dispatch(type,event={}){for(const fn of listeners[type]||[])fn(event);},
    querySelector(){return makeNode();},
    close(){this.open=false;},
    showModal(){this.open=true;},
    scrollIntoView(){}
  };
}

function setup({role='custodian',claims=[],reports=[],recoveryCandidates=[],search=''}={}){
  const nodes=new Map();
  const allNodes={'.nav-item':[],'.filter-tab[data-kind]':[],'[data-claim-filter]':[],'.cloud-photo-consent':[]};
  for(const view of ['reports','matches','claims','notifications','metrics','about']){
    const btn=makeNode(`[data-view="${view}"]`);btn.dataset.view=view;allNodes['.nav-item'].push(btn);nodes.set(`[data-view="${view}"]`,btn);
  }
  for(const filter of ['pending','approved','history','all']){
    const btn=makeNode(`[data-claim-filter="${filter}"]`);btn.dataset.claimFilter=filter;allNodes['[data-claim-filter]'].push(btn);
  }
  function $(selector){if(!nodes.has(selector))nodes.set(selector,makeNode(selector));return nodes.get(selector);}
  const calls=[];
  const docListeners={};
  const canvases=[];
  const storage=new Map();
  const document={
    title:'',body:{dataset:{},appendChild(node){canvases.push(node);}},activeElement:null,
    createElement(tag){
      if(tag==='canvas')return {className:'',width:0,height:0,attrs:{},setAttribute(k,v){this.attrs[k]=v;},remove(){},getContext(){return {scale(){},clearRect(){},save(){},translate(){},rotate(){},beginPath(){},arc(){},fill(){},fillRect(){},restore(){}};}};
      return makeNode(tag);
    },
    querySelector:$,
    querySelectorAll:sel=>allNodes[sel]||[],
    addEventListener(type,fn){(docListeners[type]=docListeners[type]||[]).push(fn);}
  };
  const responses={
    '/api/auth/me':{user:{id:'u1',name:'Responsable del campus',email:'staff@example.test',role,profile:role==='custodian'?'finder':'student',email_verified:true},csrf_token:'tok'},
    '/api/reports':{items:reports},
    '/api/me/reports':{items:reports},
    '/api/claims':{items:claims},
    '/api/ai/status':{available:false}
  };
  async function fetch(url,options={}){
    calls.push({url,method:options.method||'GET',body:options.body?JSON.parse(options.body):null});
    let payload=responses[url];
    if(!payload&&url.endsWith('/recovery-candidates'))payload={items:recoveryCandidates};
    if(!payload&&url.endsWith('/review'))payload={ok:true};
    if(!payload&&url==='/api/report-links')payload={id:'link1'};
    if(!payload&&url.endsWith('/return'))payload={ok:true};
    return {ok:true,status:200,async json(){return payload||{};}};
  }
  const ctx={
    window:{innerWidth:1200,innerHeight:800,devicePixelRatio:1,matchMedia:()=>({matches:false})},
    document,location:{pathname:'/app',search,assign(){}},fetch,Intl,Date,URLSearchParams,FormData:class{constructor(){}},
    localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
    performance:{now:()=>0},requestAnimationFrame:()=>{},
    setTimeout:()=>0,clearTimeout:()=>{},
    DQA11y:{focusHeading(){},focus(){},status(){},error(el,m){el.textContent=m;},openDialog(d){d.open=true;}},
    initLifecycle:async()=>{},loadNotifications:async()=>{},loadMetrics:async()=>{}
  };
  vm.createContext(ctx);vm.runInContext(source,ctx);
  const readState=()=>vm.runInContext('state',ctx);
  return {ctx,readState,$,calls,canvases,boot:async()=>{for(const fn of docListeners.DOMContentLoaded||[])await fn();}};
}

const FOUND_ID='f'.repeat(32);
const LOST_ID='l'.repeat(32);
const CLAIM1='a'.repeat(32);
const CLAIM2='b'.repeat(32);

test('custodian lands directly on claims panel with clean role badge, summary and side-by-side case card',async()=>{
  const s=setup({
    role:'custodian',
    reports:[{id:FOUND_ID,kind:'found',title:'Botella térmica azul',description:'Tapa negra con franja amarilla',category:'Botellas',location:'Biblioteca',event_date:'2026-12-10',status:'open',photos:[],can_manage:true}],
    claims:[
      {id:CLAIM1,report_id:FOUND_ID,claimant_id:'c1',claimant_name:'Ana Pérez',claimant_email:'ana@example.test',evidence:'Sticker de estrella bajo la base',status:'pending',created_at:'2026-12-11T15:00:00Z',report_title:'Botella térmica azul',report_location:'Biblioteca',report_description:'Tapa negra con franja amarilla',report_category:'Botellas',report_event_date:'2026-12-10',report_photos:[]},
      {id:CLAIM2,report_id:FOUND_ID,claimant_id:'c2',claimant_name:'Luis Ruiz',claimant_email:'luis@example.test',evidence:'Tapa metálica',status:'pending',created_at:'2026-12-11T16:00:00Z',report_title:'Botella térmica azul',report_location:'Biblioteca',report_description:'Tapa negra con franja amarilla',report_category:'Botellas',report_event_date:'2026-12-10',report_photos:[]}
    ]
  });
  await s.boot();
  assert.equal(s.readState().view,'claims');
  assert.equal(s.$('#staff-role-badge').hidden,false);
  assert.equal(s.$('#profile-selector-wrap').hidden,true);
  assert.equal(s.$('#reports-hero').hidden,true);
  assert.equal(s.$('#claims-pending-count').textContent,'2');
  assert.match(s.$('#staff-summary').innerHTML,/Por revisar/);
  assert.match(s.$('#claims-list').innerHTML,/Ana Pérez/);
  assert.match(s.$('#claims-list').innerHTML,/ana@example\.test/);
  assert.match(s.$('#claims-list').innerHTML,/Ver ficha y fotos/);
  assert.match(s.$('#claims-list').innerHTML,/otra solicitud pendiente/);
  assert.match(s.$('#claims-list').innerHTML,/Aprobar y coordinar/);
});

test('approve dialog preloads open lost report and submits pickup instructions plus link in one flow',async()=>{
  const s=setup({
    role:'custodian',
    claims:[{id:CLAIM1,report_id:FOUND_ID,claimant_id:'c1',claimant_name:'Ana Pérez',claimant_email:'ana@example.test',evidence:'Sticker bajo la base',status:'pending',created_at:'2026-12-11T15:00:00Z',report_title:'Botella térmica azul',report_location:'Biblioteca',report_description:'Tapa negra',report_category:'Botellas',report_event_date:'2026-12-10',report_photos:[]}],
    recoveryCandidates:[{id:LOST_ID,title:'Botella perdida',event_date:'2026-12-09'}]
  });
  await s.boot();
  await s.ctx.openApproveDialog(CLAIM1);
  assert.equal(s.$('#approve-dialog').open,true);
  assert.equal(s.$('#approve-link-section').hidden,false);
  assert.equal(s.$('#approve-lost-id').value,LOST_ID);
  assert.match(s.$('#approve-instructions').value,/#AAAAAAAA/);
  let submitted;
  s.$('#approve-form').dispatch('submit',{preventDefault(){submitted=true;}});
  await new Promise(r=>setTimeout(r,20));
  assert.equal(submitted,true);
  const reviewCall=s.calls.find(c=>c.url===`/api/claims/${CLAIM1}/review`);
  const linkCall=s.calls.find(c=>c.url==='/api/report-links');
  assert.equal(reviewCall.body.decision,'approved');
  assert.match(reviewCall.body.pickup_instructions,/#AAAAAAAA/);
  assert.deepEqual(linkCall.body,{lost_report_id:LOST_ID,found_report_id:FOUND_ID});
  assert.equal(s.readState().claimFilter,'approved');
});

test('member sees pickup instructions and case code on approved claim without staff controls',async()=>{
  const s=setup({
    role:'member',
    claims:[{id:CLAIM1,report_id:FOUND_ID,claimant_id:'u1',evidence:'Sticker bajo la base',status:'approved',pickup_instructions:'Retira en Bienestar Estudiantil de 8 a 4.',created_at:'2026-12-11T15:00:00Z',report_title:'Botella térmica azul',report_location:'Biblioteca',report_photos:[]}]
  });
  await s.boot();
  assert.equal(s.readState().view,'reports');
  assert.equal(s.$('#staff-role-badge').hidden,true);
  assert.equal(s.$('#profile-selector-wrap').hidden,false);
  assert.equal(s.$('#reports-hero').hidden,false);
  s.ctx.setView('claims');
  assert.match(s.$('#claims-list').innerHTML,/Retira en Bienestar Estudiantil de 8 a 4\./);
  assert.match(s.$('#claims-list').innerHTML,/#AAAAAAAA/);
  assert.doesNotMatch(s.$('#claims-list').innerHTML,/Confirmar entrega física/);
});

test('confetti launches for staff upon confirming return and for member upon viewing returned claim',async()=>{
  const staff=setup({
    role:'custodian',
    claims:[{id:CLAIM1,report_id:FOUND_ID,claimant_id:'c1',claimant_name:'Ana',evidence:'Marca',status:'approved',created_at:'2026-12-11T15:00:00Z',report_title:'Calculadora',report_location:'Edificio 1',report_photos:[]}]
  });
  await staff.boot();
  staff.ctx.openReturnDialog(CLAIM1);
  staff.$('#return-form').dispatch('submit',{preventDefault(){}});
  await new Promise(r=>setTimeout(r,20));
  assert.equal(staff.canvases.length,1);
  assert.equal(staff.canvases[0].className,'confetti-canvas');

  const member=setup({
    role:'member',
    claims:[{id:CLAIM1,report_id:FOUND_ID,claimant_id:'u1',evidence:'Marca',status:'returned',created_at:'2026-12-11T15:00:00Z',report_title:'Calculadora',report_location:'Edificio 1',report_photos:[]}]
  });
  await member.boot();
  member.ctx.setView('claims');
  assert.equal(member.canvases.length,1);
  assert.match(member.$('#claims-list').innerHTML,/REENCUENTRO COMPLETADO/);
  member.ctx.setView('claims');
  assert.equal(member.canvases.length,1);
});

test('returned reports move to Reencuentros tab with single card and Reencuentro badge instead of Perdido/Encontrado',async()=>{
  const OPEN_ID='c'.repeat(32);
  const s=setup({
    role:'member',
    reports:[
      {id:OPEN_ID,kind:'found',title:'Termo verde',description:'Tapa gris',category:'Botellas',location:'Biblioteca',event_date:'2026-12-12',status:'open',photos:[],can_manage:false},
      {id:FOUND_ID,kind:'found',title:'Calculadora Casio',description:'Rosada',category:'Tecnología',location:'Edificio 1',event_date:'2026-12-04',status:'returned',photos:[],can_manage:false},
      {id:LOST_ID,kind:'lost',title:'Calculadora perdida',description:'Rosada',category:'Tecnología',location:'Edificio 1',event_date:'2026-12-04',status:'returned',photos:[],can_manage:true}
    ]
  });
  await s.boot();
  assert.match(s.$('#reports-grid').innerHTML,/Termo verde/);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/Calculadora Casio/);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/Calculadora perdida/);
  assert.equal(s.$('#tab-count-returned').textContent,'1');

  s.ctx.setKind('returned');
  assert.match(s.$('#reports-grid').innerHTML,/Calculadora Casio/);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/Calculadora perdida/);
  assert.match(s.$('#reports-grid').innerHTML,/Reencuentro ✓/);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/>Encontrado</);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/>Perdido</);
});

test('location filter shows only official UTP Campus Central buildings and matches Edificio 1',async()=>{
  const A='1'.repeat(32),B='2'.repeat(32);
  const s=setup({
    role:'member',
    reports:[
      {id:A,kind:'found',title:'Llaves plateadas',description:'Con llavero azul',category:'Llaves',location:'Edificio 1',event_date:'2026-12-12',status:'open',photos:[],can_manage:false},
      {id:B,kind:'found',title:'Botella negra',description:'Acero inoxidable',category:'Botellas',location:'Teatro Auditorio UTP',event_date:'2026-12-12',status:'open',photos:[],can_manage:false}
    ]
  });
  await s.boot();
  assert.doesNotMatch(s.$('#location-filter').innerHTML,/Otros lugares reportados/);
  assert.match(s.$('#location-filter').innerHTML,/Edificio Administrativo \(Orillac\)/);
  assert.match(s.$('#location-filter').innerHTML,/Cafetería Administrativa del Campus Central/);
  s.$('#location-filter').value='edificio no. 1';
  s.$('#location-filter').dispatch('change');
  assert.match(s.$('#reports-grid').innerHTML,/Llaves plateadas/);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/Botella negra/);
});

test('location combobox recommends matching UTP buildings live as the user types',async()=>{
  const s=setup({role:'member'});
  await s.boot();
  s.$('#report-location').value='edi';
  s.$('#report-location').dispatch('input');
  assert.equal(s.$('#location-suggestions').hidden,false);
  assert.match(s.$('#location-suggestions').innerHTML,/<mark>Edi<\/mark>ficio No\. 1/);
  assert.match(s.$('#location-suggestions').innerHTML,/<mark>Edi<\/mark>ficio de Aulas/);
  assert.doesNotMatch(s.$('#location-suggestions').innerHTML,/Casa de Música/);

  s.$('#report-location').value='clinica';
  s.$('#report-location').dispatch('input');
  assert.match(s.$('#location-suggestions').innerHTML,/<mark>Clínica<\/mark> Universitaria/);

  s.ctx.pickLocationSuggestion('Edificio No. 1');
  assert.equal(s.$('#report-location').value,'Edificio No. 1');
  assert.equal(s.$('#location-suggestions').hidden,true);
});

test('home page shows Volver a mi cuenta when session is active and keeps Entrar a mi cuenta when signed out',async()=>{
  const homeSource=fs.readFileSync(path.join(__dirname,'../campus_recupera/web/home.js'),'utf8');
  async function runHome(authStatus){
    const map=new Map([
      ['#home-reports',{innerHTML:''}],
      ['#home-account-cta-label',{textContent:'Entrar a mi cuenta'}],
      ['#home-final-cta-label',{textContent:'Entrar a DóndeQuedó'}]
    ]);
    const ctx={
      document:{querySelector:sel=>map.get(sel)||null},
      fetch:async url=>url==='/api/auth/me'?{ok:authStatus===200,status:authStatus,async json(){return {};}}:{ok:true,status:200,async json(){return {items:[]};}},
      encodeURIComponent
    };
    vm.createContext(ctx);vm.runInContext(homeSource,ctx);
    await new Promise(r=>setTimeout(r,10));
    return map;
  }
  const authed=await runHome(200);
  assert.equal(authed.get('#home-account-cta-label').textContent,'Volver a mi cuenta');
  assert.equal(authed.get('#home-final-cta-label').textContent,'Volver a mi cuenta');
  const anon=await runHome(401);
  assert.equal(anon.get('#home-account-cta-label').textContent,'Entrar a mi cuenta');
});

test('reports catalog paginates 9 items per page and resets to page 1 on filter change',async()=>{
  const reports=Array.from({length:12},(_,i)=>({
    id:String(i+1).padStart(32,'0'),kind:'found',title:`Objeto ${i+1}`,description:'Detalle',category:'Otros',location:'Edificio No. 1',event_date:'2026-12-12',status:'open',photos:[],can_manage:false
  }));
  const s=setup({role:'member',reports});
  await s.boot();
  assert.equal(s.$('#reports-pagination').hidden,false);
  assert.match(s.$('#reports-grid').innerHTML,/Objeto 1</);
  assert.match(s.$('#reports-grid').innerHTML,/Objeto 9</);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/Objeto 10</);
  assert.match(s.$('#result-count').textContent,/Mostrando 1–9 de 12/);

  s.readState().reportPage=2;
  s.ctx.renderReports();
  assert.match(s.$('#reports-grid').innerHTML,/Objeto 10</);
  assert.match(s.$('#reports-grid').innerHTML,/Objeto 12</);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/Objeto 9</);

  s.ctx.setKind('found');
  assert.equal(s.readState().reportPage,1);
  assert.match(s.$('#reports-grid').innerHTML,/Objeto 1</);
});
