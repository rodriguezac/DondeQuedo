'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../campus_recupera/web/lifecycle.js'),'utf8');
function setup(){
 const calls=[];
 const sandbox={URL,location:{origin:'http://127.0.0.1:8765'},state:{},
  document:{addEventListener(){}},$:()=>({addEventListener(){}}),
  setView:view=>calls.push(['view',view]),showDetail:async id=>calls.push(['object',id]),
  celebrateNewReturns:force=>calls.push(['confetti',force]),toast:msg=>calls.push(['toast',msg])};
 vm.createContext(sandbox);vm.runInContext(source,sandbox);
 return {sandbox,calls,open:(target,type)=>sandbox.openNotificationTarget(target,type)};
}
test('match found notice opens the authenticated object detail',async()=>{
 const s=setup();await s.open('/app?object=abc');
 assert.deepEqual(s.calls,[['view','reports'],['object','abc']]);
});
test('search completion notice preserves its source report',async()=>{
 const s=setup();await s.open('/app?view=matches&source=abc');
 assert.equal(s.sandbox.state.matchSource,'abc');assert.deepEqual(s.calls,[['view','matches']]);
});
test('claim notice still opens the claims panel',async()=>{
 const s=setup();await s.open('/app?view=claims&claim=abc');
 assert.deepEqual(s.calls,[['view','claims']]);
});
test('returned claim notice opens claims panel and celebrates with confetti',async()=>{
 const s=setup();await s.open('/app?view=claims&claim=abc','claim.returned');
 assert.deepEqual(s.calls,[['view','claims'],['confetti',true],['toast','¡Qué alegría! Tu objeto volvió contigo.']]);
});
test('notice cannot navigate to another origin or public route',async()=>{
 const s=setup();for(const target of ['https://example.test/app?object=abc','/login']){
  await assert.rejects(s.open(target),/Destino no permitido/);
 }
 assert.deepEqual(s.calls,[]);
});
