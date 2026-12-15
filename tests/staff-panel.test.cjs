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
  const catOptions=['Botellas','Tecnología','Libros y útiles','Llaves','Bolsos','Otros'].map(v=>({value:v,textContent:v}));
  const categorySelect={value:'Botellas',options:catOptions,appendChild(opt){catOptions.push(opt);}};
  return {
    selector,hidden:false,disabled:false,checked:false,open:false,value:'',textContent:'',innerHTML:'',dataset:{},
    elements:{kind:{value:''},category:categorySelect,title:{value:''},description:{value:''},location:{value:''},event_date:{value:''}},
    files:[],
    reset(){this.elements.title.value='';this.elements.description.value='';this.elements.location.value='';this.elements.event_date.value='';},
    classList:{add(c){classes.add(c);},remove(c){classes.delete(c);},toggle(c,force){if(force===undefined)force=!classes.has(c);if(force)classes.add(c);else classes.delete(c);return force;},contains(c){return classes.has(c);}},
    setAttribute(k,v){attrs[k]=String(v);},getAttribute(k){return attrs[k];},removeAttribute(k){delete attrs[k];},
    addEventListener(type,fn){(listeners[type]=listeners[type]||[]).push(fn);},
    dispatch(type,event={}){return Promise.all((listeners[type]||[]).map(fn=>fn(event)));},
    querySelector(){return makeNode();},
    close(){this.open=false;return this.dispatch('close');},
    showModal(){this.open=true;},
    scrollIntoView(){}
  };
}

function setup({role='custodian',claims=[],reports=[],recoveryCandidates=[],search='',celebrationState}={}){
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
  if(celebrationState!==undefined)storage.set('dq_celebrated_returns',celebrationState);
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
    const parsed=new URL(url,'https://fixture.test');
    if(['/api/reports','/api/me/reports'].includes(parsed.pathname)){
      const params=parsed.searchParams;
      const norm=v=>String(v).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
      const loc=v=>norm(v).replace(/\bno\.?\s*/g,'').replace(/\s+/g,' ').trim();
      const filtered=reports.filter(r=>(!params.get('status')||r.status===params.get('status'))&&(!params.get('kind')||r.kind===params.get('kind'))&&(!params.get('category')||r.category===params.get('category'))&&(!params.get('location')||loc(r.location).includes(loc(params.get('location'))))&&(!params.get('q')||norm(r.title+' '+r.description+' '+r.location).includes(norm(params.get('q')))));
      const size=Number(params.get('page_size')||100),pages=Math.max(1,Math.ceil(filtered.length/size)),page=Math.min(Number(params.get('page')||1),pages);
      payload={items:filtered.slice((page-1)*size,page*size),page,page_size:size,total:filtered.length,total_pages:pages,snapshot:'2026-12-14T12:00:00+00:00',summary:{open:reports.filter(r=>r.status==='open').length,found:reports.filter(r=>r.status==='open'&&r.kind==='found').length,returned:reports.filter(r=>r.status==='returned'&&r.kind==='found').length}};
    }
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
  return {ctx,readState,$,calls,canvases,storage,boot:async()=>{for(const fn of docListeners.DOMContentLoaded||[])await fn();}};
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

  await s.ctx.setKind('returned');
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
  await s.$('#location-filter').dispatch('change');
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

  await s.ctx.loadReportPage(2);
  assert.match(s.$('#reports-grid').innerHTML,/Objeto 10</);
  assert.match(s.$('#reports-grid').innerHTML,/Objeto 12</);
  assert.doesNotMatch(s.$('#reports-grid').innerHTML,/Objeto 9</);

  await s.ctx.setKind('found');
  assert.equal(s.readState().reportPage,1);
  assert.match(s.$('#reports-grid').innerHTML,/Objeto 1</);
});


test('celebration recovers from object, null, malformed JSON and non-string entries',async()=>{
  for(const stored of ['{}','null','{broken','[null,{},3]']){
    const s=setup({role:'member',celebrationState:stored,claims:[{id:CLAIM1,status:'returned'}]});
    await s.boot();
    assert.equal(s.ctx.celebrateNewReturns(),true,stored);
    assert.deepEqual(JSON.parse(s.storage.get('dq_celebrated_returns')),[CLAIM1]);
    assert.equal(s.ctx.celebrateNewReturns(),false);
  }
});

test('catalog requests server pages beyond 100 and sends search instead of filtering a cached window',async()=>{
 const reports=Array.from({length:207},(_,i)=>({id:String(i+1).padStart(32,'0'),title:`Objeto ${i+1}`,description:'Prueba',category:'Otros',location:'Edificio 1',status:'open',kind:'found',photos:[],event_date:'2026-01-01'}));
 const s=setup({role:'member',reports});await s.boot();
 assert.equal(s.readState().reports.length,9);
 await s.ctx.loadReportPage(23);
 assert.match(s.$('#reports-grid').innerHTML,/Objeto 207</);
 const request=new URL(s.calls.at(-1).url,'https://fixture.test');
 assert.equal(request.searchParams.get('page'),'23');assert.ok(request.searchParams.get('snapshot'));
 s.$('#search').value='Objeto 207';await s.ctx.loadReportPage(1,{reset:true});
 assert.equal(s.readState().reportMeta.total,1);
 assert.match(s.$('#reports-grid').innerHTML,/Objeto 207</);
 assert.equal(new URL(s.calls.at(-1).url,'https://fixture.test').searchParams.get('q'),'Objeto 207');
});

test('an older catalog response cannot overwrite a newer filter result',async()=>{
 const s=setup({role:'member'});await s.boot();let resolveOld;
 const result=title=>({items:[{id:FOUND_ID,title,kind:'found',status:'open',category:'Otros',description:'Prueba',location:'Campus',event_date:'2026-01-01'}],page:1,page_size:9,total:1,total_pages:1,snapshot:'2026-12-14T12:00:00+00:00',summary:{open:1,found:1,returned:0}});
 s.ctx.api=()=>new Promise(resolve=>{resolveOld=resolve;});const old=s.ctx.loadReportPage(1);
 s.ctx.api=async()=>result('Nuevo filtro');await s.ctx.loadReportPage(1,{reset:true});
 resolveOld(result('Respuesta vieja'));await old;
 assert.match(s.$('#reports-grid').innerHTML,/Nuevo filtro/);assert.doesNotMatch(s.$('#reports-grid').innerHTML,/Respuesta vieja/);
});


test('matching source selector loads every server page independently from the catalog page',async()=>{
 const reports=Array.from({length:207},(_,i)=>({id:String(i+1).padStart(32,'0'),title:`Objeto ${i}`,description:'Prueba',kind:'lost',status:'open',category:'Otros',location:'Campus',event_date:'2026-01-01',can_manage:true,photos:[]}));
 const s=setup({role:'member',reports});await s.boot();
 assert.equal(s.readState().reports.length,9);
 await s.ctx.loadMatchSources();
 assert.equal(s.readState().matchReports.length,207);
 assert.equal(s.readState().mine.length,207);
 assert.equal(s.ctx.matchCandidates().length,207);
 const requests=s.calls.filter(c=>c.url.startsWith('/api/me/reports?'));
 assert.equal(requests.length,3);
 assert.equal(new URL(requests[2].url,'https://fixture.test').searchParams.get('page'),'3');
 assert.ok(new URL(requests[2].url,'https://fixture.test').searchParams.get('snapshot'));
});


test('campus locations include parks and bridges with accent-insensitive suggestions and quoted names',async()=>{
 const s=setup({role:'member'});await s.boot();
 assert.deepEqual(Array.from(s.ctx.matchCampusLocations('pitagoras')),['Parque Pitágoras']);
 assert.deepEqual(Array.from(s.ctx.matchCampusLocations('aljibe')),['Parque Ecológico "El Aljibe"']);
 assert.deepEqual(Array.from(s.ctx.matchCampusLocations('puen')),['Puentes']);
 assert.match(s.$('#location-filter').innerHTML,/Parque Pitágoras/);
 assert.match(s.$('#location-filter').innerHTML,/Parque Ecológico &quot;El Aljibe&quot;/);
 s.ctx.pickLocationSuggestion('Parque Ecológico "El Aljibe"');
 assert.equal(s.$('#report-location').value,'Parque Ecológico "El Aljibe"');
});

test('photo form accepts five files, blocks six and keeps add-photo available until the fifth',async()=>{
 const s=setup({role:'member'});await s.boot();const file={type:'image/jpeg',size:100};
 assert.doesNotThrow(()=>s.ctx.validateFiles(Array(5).fill(file)));
 assert.throws(()=>s.ctx.validateFiles(Array(6).fill(file)),/hasta 5/);
 const report={id:FOUND_ID,title:'Objeto ficticio',kind:'found',status:'open',category:'Otros',location:'Puentes',description:'Detalle',event_date:'2026-01-01',can_manage:true};
 for(const count of [3,4,5]){
  s.ctx.api=async()=>({...report,photos:Array.from({length:count},(_,i)=>({id:(i+1).toString(16).padStart(32,'0')}))});
  await s.ctx.showDetail(FOUND_ID);
  assert.equal(s.$('#detail-content').innerHTML.includes('id="detail-photo-input"'),count<5);
 }
});

test('phone JPEG photos are decoded, oriented and resized sequentially before upload',async()=>{
 const s=setup(),closed=[],draws=[];let active=0;
 s.ctx.createImageBitmap=async(file,options)=>{assert.equal(options.imageOrientation,'from-image');assert.equal(++active,1);return {width:5712,height:4284,close(){active--;closed.push(file.name);}};};
 s.ctx.document.createElement=()=>({width:0,height:0,getContext(){return {drawImage(...args){draws.push(args.slice(1));}};},toBlob(callback,mime,quality){assert.equal(mime,'image/jpeg');assert.equal(quality,0.88);callback({type:mime,size:300000});}});
 const files=Array.from({length:4},(_,i)=>({name:`HDR-${i}.JPG`,type:'image/jpeg',size:3000000}));
 const result=await s.ctx.preparePhotos(files);
 assert.equal(result.length,4);assert.equal(closed.length,4);assert.equal(active,0);
 assert.deepEqual(draws,Array.from({length:4},()=>[0,0,2560,1920]));
});

test('photo preparation rejects decode/encoding errors and releases decoded memory',async()=>{
 const s=setup();let closed=0;
 s.ctx.createImageBitmap=async()=>({width:100,height:100,close(){closed++;}});
 s.ctx.document.createElement=()=>({getContext(){return {drawImage(){}};},toBlob(callback){callback(null);}});
 await assert.rejects(s.ctx.preparePhotos([{type:'image/jpeg',size:100}]),/preparar una fotografía/);assert.equal(closed,1);
 s.ctx.createImageBitmap=async()=>{throw Error('decode');};
 await assert.rejects(s.ctx.preparePhotos([{type:'image/jpeg',size:100}]),/preparar una fotografía/);
 assert.equal(closed,1);
});

test('PNG and WebP keep server validation and six photos fail before decoding',async()=>{
 const s=setup();let decoded=0;s.ctx.createImageBitmap=async()=>{decoded++;throw Error();};
 const files=[{type:'image/png',size:100},{type:'image/webp',size:100}];
 const result=await s.ctx.preparePhotos(files);assert.equal(result[0],files[0]);assert.equal(result[1],files[1]);
 await assert.rejects(s.ctx.preparePhotos(Array(6).fill({type:'image/jpeg',size:100})),/hasta 5/);assert.equal(decoded,0);
});

test('open report owner can open Edit dialog prefilled, stage photo deletion, undo and submit changes',async()=>{
 const PHOTO1='1'.repeat(32),PHOTO2='2'.repeat(32);
 const report={id:LOST_ID,kind:'lost',title:'Botella Bubba negra',description:'Con calcomanías',category:'Botellas',location:'Edificio de Facilidades Estudiantiles',event_date:'2026-12-14',status:'open',photos:[{id:PHOTO1},{id:PHOTO2}],can_manage:true};
 const s=setup({role:'member',reports:[report]});
 await s.boot();
 s.ctx.api=async(url,opts)=>{
  s.calls.push({url,method:opts?.method||'GET',body:opts?.body?JSON.parse(opts.body):null});
  if(url===`/api/reports/${LOST_ID}`)return report;
  if(url===`/api/reports/${LOST_ID}/edit`)return {...report,...JSON.parse(opts.body)};
  if(url.endsWith('/delete'))return {ok:true};
  return {items:[report],page:1,page_size:9,total:1,total_pages:1,snapshot:'2026-12-14T12:00:00+00:00',summary:{open:1,found:0,returned:0}};
 };
 await s.ctx.showDetail(LOST_ID);
 assert.match(s.$('#detail-content').innerHTML,/id="detail-edit"/);
 assert.match(s.$('#detail-content').innerHTML,/Editar reporte/);

 s.ctx.openEditReport(report);
 assert.equal(s.readState().editingReportId,LOST_ID);
 assert.equal(s.$('#report-dialog-title').textContent,'Editar reporte');
 assert.equal(s.$('#report-submit').textContent,'Guardar cambios');
 assert.equal(s.$('#report-form').elements.title.value,'Botella Bubba negra');
 assert.equal(s.$('#report-form').elements.location.value,'Edificio de Facilidades Estudiantiles');
 assert.equal(s.$('#edit-photos-section').hidden,false);
 assert.match(s.$('#edit-photos-grid').innerHTML,new RegExp(`data-toggle-delete-photo="${PHOTO1}"`));
 assert.match(s.$('#report-photo-help').textContent,/hasta 3 fotografías adicionales/);

 s.readState().pendingPhotoDeletes.add(PHOTO1);
 s.ctx.renderEditPhotos();
 assert.match(s.$('#edit-photos-grid').innerHTML,/Se eliminará al guardar/);
 assert.match(s.$('#edit-photos-grid').innerHTML,/Deshacer/);
 assert.match(s.$('#report-photo-help').textContent,/hasta 4 fotografías adicionales/);

 s.ctx.FormData=class{constructor(){return {entries(){return Object.entries({kind:'lost',category:'Botellas',title:'Botella Bubba corregida',description:'Con asa verde',location:'Edificio No. 1',event_date:'2026-12-14'});},[Symbol.iterator](){return this.entries()[Symbol.iterator]();}};}};
 await s.$('#report-form').dispatch('submit',{preventDefault(){}});
 const editCall=s.calls.find(c=>c.url===`/api/reports/${LOST_ID}/edit`&&c.method==='POST');
 const deleteCall=s.calls.find(c=>c.url===`/api/reports/${LOST_ID}/photos/${PHOTO1}/delete`&&c.method==='POST');
 assert.ok(editCall);
 assert.ok(deleteCall);
 assert.equal(editCall.body.title,'Botella Bubba corregida');
 assert.equal(s.readState().editingReportId,null);
 assert.equal(s.readState().pendingPhotoDeletes.size,0);

 s.ctx.openReport('found');
 assert.equal(s.readState().editingReportId,null);
 assert.equal(s.$('#edit-photos-section').hidden,true);
 assert.equal(s.$('#report-dialog-title').textContent,'Registrar un objeto');
 assert.equal(s.$('#report-submit').textContent,'Publicar reporte');

 const closed={...report,status:'returned'};
 s.ctx.api=async()=>closed;
 await s.ctx.showDetail(LOST_ID);
 assert.doesNotMatch(s.$('#detail-content').innerHTML,/id="detail-edit"/);
});
