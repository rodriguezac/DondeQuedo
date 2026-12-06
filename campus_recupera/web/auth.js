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
  document.querySelector('#profile-field').hidden = !register;
  document.querySelector('#register-note').hidden = !register;
  form.elements.password.autocomplete = register ? 'new-password' : 'current-password';
  document.querySelector('#auth-heading').innerHTML = register ? 'Tu próximo<br><em>reencuentro.</em>' : 'Qué bueno<br><em>verte por aquí.</em>';
  document.querySelector('#auth-intro').textContent = register ? 'Crea tu cuenta y conecta con tu comunidad.' : 'Entra para seguir la pista de tus objetos.';
  document.querySelector('#auth-submit').textContent = register ? 'Crear mi cuenta' : 'Entrar a mi cuenta';
  document.querySelector('#auth-error').textContent = '';
  modeButtons.forEach((button,index) => {const active=(index===1)===register;button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));});
}
modeButtons[0].addEventListener('click',()=>setMode('login'));
modeButtons[1].addEventListener('click',()=>setMode('register'));
form.addEventListener('submit',async event=>{
  event.preventDefault();
  const button=document.querySelector('#auth-submit');
  button.disabled=true;
  document.querySelector('#auth-error').textContent='';
  try {
    const payload={email:form.elements.email.value,password:form.elements.password.value};
    if(mode==='register'){payload.name=form.elements.name.value;payload.profile=form.elements.profile.value;}
    const response=await fetch('/api/auth/'+mode,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const body=await response.json();
    if(!response.ok)throw new Error(body.error||'No se pudo acceder a la cuenta.');
    form.elements.password.value='';
    location.assign(next);
  } catch(error){document.querySelector('#auth-error').textContent=error.message||'No se pudo conectar. Intenta de nuevo.';}
  finally{button.disabled=false;}
});
if(new URLSearchParams(location.search).get('mode')==='register')setMode('register');
