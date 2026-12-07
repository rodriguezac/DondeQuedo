'use strict';
const form=document.querySelector('#account-form'),button=document.querySelector('#account-submit');
const mode=location.pathname==='/verify-email'?'verify':location.pathname==='/reset-password'?'reset':'forgot';
let token=location.hash.slice(1);if(token)history.replaceState(null,'',location.pathname);
const content={verify:['Confirma tu correo.','Confirma que quieres verificar el correo de tu cuenta.','Verificar mi correo'],reset:['Una nueva contraseña.','Elige una contraseña nueva. Al guardarla se cerrarán tus sesiones anteriores.','Guardar contraseña'],forgot:['Vuelve a tu espacio.','Escribe tu correo. Si existe una cuenta, prepararemos las instrucciones para recuperar el acceso.','Enviar instrucciones']}[mode];
document.querySelector('#account-heading').textContent=content[0];document.querySelector('#account-intro').textContent=content[1];button.textContent=content[2];
document.querySelector('#account-email-field').hidden=mode!=='forgot';form.elements.email.required=mode==='forgot';
document.querySelector('#new-password-fields').hidden=mode!=='reset';form.elements.password.required=mode==='reset';form.elements.password_confirmation.required=mode==='reset';
for(const input of [form.elements.password,form.elements.password_confirmation])input.addEventListener('input',()=>DQPassword.refresh(form.elements.password,form.elements.password_confirmation));
if(mode!=='forgot'&&!/^[A-Za-z0-9_-]{43}$/.test(token)){button.disabled=true;document.querySelector('#account-error').textContent='El enlace está incompleto. Solicita uno nuevo desde el acceso o tu cuenta.';}
form.addEventListener('submit',async event=>{event.preventDefault();button.disabled=true;document.querySelector('#account-error').textContent='';try{
 const body=mode==='forgot'?{email:form.elements.email.value}:{token};
 if(mode==='reset'){if(!DQPassword.valid(form.elements.password.value))throw new Error(DQPassword.message);if(form.elements.password.value!==form.elements.password_confirmation.value)throw new Error('Las contraseñas no coinciden.');Object.assign(body,{password:form.elements.password.value,password_confirmation:form.elements.password_confirmation.value});}
 const response=await fetch('/api/auth/'+({verify:'verify-email',reset:'reset-password',forgot:'forgot-password'}[mode]),{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const data=await response.json();if(!response.ok)throw new Error(data.error||'No se pudo completar la solicitud.');
 document.querySelector('#account-result').textContent=data.message||'Solicitud completada.';if(mode!=='forgot'){token='';form.hidden=true;}form.reset();DQA11y.focus(document.querySelector('#account-result'));
}catch(error){DQA11y.error(document.querySelector('#account-error'),error.message);}finally{button.disabled=false;}});
fetch('/api/auth/config').then(r=>r.json()).then(c=>{document.querySelector('#mail-mode').textContent=c.mail?.transport==='local'?'Modo de desarrollo: las instrucciones se guardan en el buzón local privado; no se envía correo externo.':'';}).catch(()=>{});
