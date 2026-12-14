'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const source=fs.readFileSync('campus_recupera/web/lifecycle.js','utf8');
function setup({reject=false,delayFirst=false}={}){
 const nodes=new Map();function $(id){if(!nodes.has(id))nodes.set(id,{hidden:true,textContent:'',innerHTML:'',disabled:false,contains(){return false;},querySelector(){return null;},setAttribute(){},addEventListener(){}});return nodes.get(id);}
 const notice={id:'a'.repeat(32),title:'Aviso',message:'Prueba',target_path:'/app',created_at:'2026-01-01',read_at:null};let dismissed=false,resolveFirst,gets=0;const calls=[],errors=[];
 async function api(path,options){calls.push(path);if(path.endsWith('/dismiss')){if(reject)throw new Error('No permitido');dismissed=true;return {ok:true};}if(path.endsWith('/restore')){dismissed=false;return {ok:true};}if(delayFirst&&++gets===1)return await new Promise(resolve=>{resolveFirst=resolve;});return {items:dismissed?[]:[notice],unread_count:dismissed?0:1,page:1,page_size:6,total:dismissed?0:1,total_pages:1,snapshot:'2026-12-14T12:00:00+00:00'};}
 const ctx={$,document:{activeElement:null,addEventListener(){},querySelector:$},state:{user:{id:'fixture'},view:'notifications'},api,escapeHTML:String,empty:()=>'<p>Sin avisos</p>',DQA11y:{status(el,text){el.textContent=text;},focus(el){el.focused=true;}},toast:message=>errors.push(message),Intl,Date,URL,URLSearchParams,location:{origin:'https://fixture.test'}};
 vm.createContext(ctx);vm.runInContext(source,ctx);return {ctx,$,notice,calls,errors,resolveOld(){resolveFirst({items:[notice],unread_count:1});}};
}
test('trash removes the notice and unread count; undo restores both',async()=>{
 const s=setup();await s.ctx.loadNotifications();assert.match(s.$('#notification-list').innerHTML,/Eliminar aviso/);
 await s.ctx.changeNotification(s.notice.id,'dismiss');assert.equal(s.$('#notification-count').textContent,'');assert.equal(s.$('#notification-feedback').hidden,false);assert.doesNotMatch(s.$('#notification-list').innerHTML,/data-dismiss-notice/);assert.equal(s.$('#notification-undo').focused,true);
 await s.ctx.changeNotification(s.notice.id,'restore');assert.equal(s.$('#notification-count').textContent,'1');assert.equal(s.$('#notification-feedback').hidden,true);assert.match(s.$('#notification-list').innerHTML,/data-dismiss-notice/);
});
test('server rejection preserves the visible notice',async()=>{
 const s=setup({reject:true});await s.ctx.loadNotifications();const before=s.$('#notification-list').innerHTML;
 await s.ctx.changeNotification(s.notice.id,'dismiss');assert.equal(s.$('#notification-list').innerHTML,before);assert.deepEqual(s.errors,['No permitido']);
});
test('a poll started before deletion cannot resurrect the removed card',async()=>{
 const s=setup({delayFirst:true});const old=s.ctx.loadNotifications();await s.ctx.changeNotification(s.notice.id,'dismiss');s.resolveOld();await old;
 assert.doesNotMatch(s.$('#notification-list').innerHTML,/data-dismiss-notice/);assert.equal(s.$('#notification-count').textContent,'');
});

test('notifications paginate 6 per page and clamp when navigating',async()=>{
 const nodes=new Map();
 function $(id){if(!nodes.has(id))nodes.set(id,{hidden:true,textContent:'',innerHTML:'',disabled:false,contains(){return false;},querySelector(){return null;},setAttribute(){},addEventListener(){}});return nodes.get(id);}
 const items=Array.from({length:8},(_,i)=>({id:String(i+1).padStart(32,'a'),title:`Aviso ${i+1}`,message:'Detalle',target_path:'/app',created_at:'2026-01-01',read_at:null}));
 const ctx={$,document:{activeElement:null,addEventListener(){},querySelector:$},state:{user:{id:'u1'},view:'notifications'},api:async path=>{const page=Number(new URL(path,'https://fixture.test').searchParams.get('page'));return {items:items.slice((page-1)*6,page*6),unread_count:8,page,total:8,total_pages:2,page_size:6,snapshot:'2026-12-14T12:00:00+00:00'};},escapeHTML:String,empty:()=>'',DQA11y:{status(){},focus(){}},toast(){},Intl,Date,URL,URLSearchParams,location:{origin:'https://fixture.test'}};
 vm.createContext(ctx);vm.runInContext(source,ctx);
 await ctx.loadNotifications();
 assert.equal($('#notifications-pagination').hidden,false);
 assert.match($('#notification-list').innerHTML,/Aviso 1</);
 assert.match($('#notification-list').innerHTML,/Aviso 6</);
 assert.doesNotMatch($('#notification-list').innerHTML,/Aviso 7</);
 await ctx.setNotificationPage(2);
 assert.match($('#notification-list').innerHTML,/Aviso 7</);
 assert.match($('#notification-list').innerHTML,/Aviso 8</);
 assert.doesNotMatch($('#notification-list').innerHTML,/Aviso 6</);
});
