'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const source=fs.readFileSync('campus_recupera/web/auth.js','utf8');
function node(value='') {return {value,hidden:false,required:false,disabled:false,message:'',handlers:{},classList:{toggle(){}},attrs:{},setAttribute(key,value){this.attrs[key]=value;},setCustomValidity(message){this.message=message;},addEventListener(type,fn){this.handlers[type]=fn;}};}
function setup(options={}){
 const nodes=new Map();const query=id=>{if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);};
 const form=query('#auth-form');form.elements={name:node('Nombre ficticio'),email:node('fixture@example.test'),password:node('Cuenta ficticia 2026!'),password_confirmation:node(),profile:node('student')};
 let requests=[],assigned='';const rules={message:'Contraseña inválida',valid:()=>true,refresh(input,confirmation){if(confirmation)confirmation.setCustomValidity(confirmation.value&&confirmation.value!==input.value?'Las contraseñas no coinciden.':'');}};
 const document={querySelector:query};const location={search:'',assign(url){assigned=url;}};
 async function fetch(url,requestOptions){if(url==='/api/auth/config')return {json:async()=>({providers:options.providers||{},mail:{transport:'local'}})};requests.push({url,payload:JSON.parse(requestOptions.body)});return options.response?await options.response():{ok:true,json:async()=>({})};}
 vm.runInNewContext(source,{document,location,URLSearchParams,fetch,DQPassword:rules,DQA11y:{error(el,text){el.textContent=text;}}});
 return {form,query,requests,get assigned(){return assigned;},input(){form.elements.password.handlers.input();},mode(name){query('#'+name+'-mode').handlers.click();},async submit(){
  // Native HTML validation ignores disabled controls, even if hidden controls retain custom errors.
  if(Object.values(form.elements).some(input=>!input.disabled&&(input.message||(input.required&&!input.value))))return false;
  await form.handlers.submit({preventDefault(){}});return true;
 }};
}
test('login accepts submit after registration mismatch, switching modes and editing password',async()=>{
 const s=setup();s.mode('register');s.form.elements.password_confirmation.value='Otra contraseña';s.input();assert.ok(s.form.elements.password_confirmation.message);
 s.mode('login');s.form.elements.password.value='Contraseña anterior 2026!';s.input();
 assert.equal(await s.submit(),true);assert.equal(s.requests.length,1);assert.equal(s.requests[0].url,'/api/auth/login');assert.equal(s.assigned,'/app');
});
test('login ignores an autofilled hidden confirmation from the first page load',async()=>{
 const s=setup();s.form.elements.password_confirmation.value='Autorrelleno distinto';s.input();
 assert.equal(await s.submit(),true);assert.equal(s.requests[0].url,'/api/auth/login');
});
test('registration still blocks a mismatched confirmation and requires name',async()=>{
 const s=setup();s.mode('register');s.form.elements.password_confirmation.value='No coincide';s.input();assert.equal(await s.submit(),false);assert.equal(s.requests.length,0);
 s.form.elements.password_confirmation.value=s.form.elements.password.value;s.input();s.form.elements.name.value='';assert.equal(await s.submit(),false);
});

test('pending login announces progress and a server error restores the button',async()=>{
 let release;const response=new Promise(resolve=>{release=resolve;});const s=setup({response:()=>response});
 const submitted=s.submit();assert.equal(s.query('#auth-submit').disabled,true);assert.equal(s.query('#auth-submit').textContent,'Entrando…');assert.equal(s.form.attrs['aria-busy'],'true');
 release({ok:false,json:async()=>({error:'Correo o contraseña incorrectos'})});await submitted;
 assert.equal(s.query('#auth-submit').disabled,false);assert.equal(s.form.attrs['aria-busy'],'false');assert.equal(s.query('#auth-error').textContent,'Correo o contraseña incorrectos');assert.equal(s.assigned,'');
});

test('unconfigured Google and Microsoft are hidden together with their section',async()=>{
 const s=setup();await new Promise(resolve=>setImmediate(resolve));
 assert.equal(s.query('#google-login').hidden,true);assert.equal(s.query('#microsoft-login').hidden,true);assert.equal(s.query('#social-auth').hidden,true);
});
test('only an enabled provider is visible',async()=>{
 const s=setup({providers:{google:true,microsoft:false}});await new Promise(resolve=>setImmediate(resolve));
 assert.equal(s.query('#google-login').hidden,false);assert.equal(s.query('#microsoft-login').hidden,true);assert.equal(s.query('#social-auth').hidden,false);
});
