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
  const document={
    title:'',body:{dataset:{}},activeElement:null,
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
    document,location:{pathname:'/app',search,assign(){}},fetch,Intl,Date,URLSearchParams,FormData:class{constructor(){}},
    setTimeout:()=>0,clearTimeout:()=>{},
    DQA11y:{focusHeading(){},focus(){},status(){},error(el,m){el.textContent=m;},openDialog(d){d.open=true;}},
    initLifecycle:async()=>{},loadNotifications:async()=>{},loadMetrics:async()=>{}
  };
  vm.createContext(ctx);vm.runInContext(source,ctx);
  const readState=()=>vm.runInContext('state',ctx);
  return {ctx,readState,$,calls,boot:async()=>{for(const fn of docListeners.DOMContentLoaded||[])await fn();}};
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
