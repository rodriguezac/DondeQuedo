'use strict';
const form = document.querySelector('#auth-form');
const modeButtons = [document.querySelector('#login-mode'),document.querySelector('#register-mode')];
let mode = 'login';
const requestedNext = new URLSearchParams(location.search).get('next') || '/app';
const next = /^\/app(?:[?#]|$)/.test(requestedNext) ? requestedNext : '/app';
function setMode(value) {
  mode = value;
  const register = mode === 'register';
  document.querySelector('#name-field').hidden = !register;
  form.elements.name.required = register;
  form.elements.name.disabled = !register;
  document.querySelector('#profile-field').hidden = !register;
  form.elements.profile.disabled = !register;
  document.querySelector('#register-note').hidden = !register;
  document.querySelector('#confirmation-field').hidden=!register;
  document.querySelector('#password-rules').hidden=!register;
  form.elements.password_confirmation.required=register;
  form.elements.password_confirmation.disabled=!register;
  form.elements.password_confirmation.setCustomValidity('');
  document.querySelector('#forgot-link').hidden=register;
  form.elements.password.autocomplete = register ? 'new-password' : 'current-password';
  document.querySelector('#auth-heading').innerHTML = register ? 'Tu próximo<br><em>reencuentro.</em>' : 'Qué bueno<br><em>verte por aquí.</em>';
  document.querySelector('#auth-intro').textContent = register ? 'Crea tu cuenta y conecta con tu comunidad.' : 'Entra para seguir la pista de tus objetos.';
  document.querySelector('#auth-submit').textContent = register ? 'Crear mi cuenta' : 'Entrar a mi cuenta';
  document.querySelector('#auth-error').textContent = '';
  modeButtons.forEach((button,index) => {const active=(index===1)===register;button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));});
  refreshPasswordRules();
}
function refreshPasswordRules(){
  DQPassword.refresh(form.elements.password,mode==='register'?form.elements.password_confirmation:null);
  if(mode!=='register')form.elements.password_confirmation.setCustomValidity('');
}
modeButtons[0].addEventListener('click',()=>setMode('login'));
modeButtons[1].addEventListener('click',()=>setMode('register'));
form.addEventListener('submit',async event=>{
  event.preventDefault();
  const button=document.querySelector('#auth-submit');
  button.disabled=true;
  button.textContent=mode==='register'?'Creando cuenta…':'Entrando…';
  form.setAttribute('aria-busy','true');
  document.querySelector('#auth-error').textContent='';
  try {
    const payload={email:form.elements.email.value,password:form.elements.password.value};
    if(mode==='register'){if(!DQPassword.valid(payload.password))throw new Error(DQPassword.message);if(payload.password!==form.elements.password_confirmation.value)throw new Error('Las contraseñas no coinciden.');payload.password_confirmation=form.elements.password_confirmation.value;payload.name=form.elements.name.value;payload.profile=form.elements.profile.value;}
    const response=await fetch('/api/auth/'+mode,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const body=await response.json();
    if(!response.ok)throw new Error(body.error||'No se pudo acceder a la cuenta.');
    form.elements.password.value='';form.elements.password_confirmation.value='';
    location.assign(next);
  } catch(error){DQA11y.error(document.querySelector('#auth-error'),error.message||'No se pudo conectar. Intenta de nuevo.');}
  finally{button.disabled=false;button.textContent=mode==='register'?'Crear mi cuenta':'Entrar a mi cuenta';form.setAttribute('aria-busy','false');}
});
setMode(new URLSearchParams(location.search).get('mode')==='register'?'register':'login');

form.elements.password.addEventListener('input',refreshPasswordRules);
form.elements.password_confirmation.addEventListener('input',refreshPasswordRules);
fetch('/api/auth/config').then(r=>r.json()).then(config=>{
 for(const provider of ['google','microsoft']){const button=document.querySelector('#'+provider+'-login');button.disabled=!config.providers?.[provider];button.title=button.disabled?'Requiere configurar las credenciales del proveedor':'';button.addEventListener('click',()=>location.assign('/api/auth/oauth/'+provider+'/start'));}
 document.querySelector('#provider-note').textContent=Object.values(config.providers||{}).some(Boolean)?'Usa tu cuenta para entrar. Los permisos los administra DóndeQuedó.':'Google y Microsoft estarán disponibles al configurar sus credenciales.';
 document.querySelector('#mail-mode').textContent=config.mail?.transport==='local'?'Modo de desarrollo: los mensajes se guardan en un buzón local privado; no se envían a tu correo.':'';
}).catch(()=>{document.querySelector('#provider-note').textContent='No pudimos consultar las opciones de acceso.';});
if(new URLSearchParams(location.search).has('oauth_error'))document.querySelector('#auth-error').textContent='No se pudo completar el acceso externo. Intenta de nuevo o usa tu contraseña.';
