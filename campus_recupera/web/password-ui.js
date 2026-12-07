'use strict';
window.DQPassword={
  valid(value){return value.length>=12&&value.length<=128&&/\p{Lu}/u.test(value)&&/[0-9]/.test(value);},
  message:'Usa de 12 a 128 caracteres, al menos una mayúscula y un número.',
  refresh(input,confirmation){
    const value=input.value;
    const rules={length:value.length>=12&&value.length<=128,uppercase:/\p{Lu}/u.test(value),number:/[0-9]/.test(value)};
    document.querySelectorAll('[data-password-rule]').forEach(item=>{const ok=rules[item.dataset.passwordRule];item.classList.toggle('rule-met',ok);const mark=item.querySelector('.rule-mark');mark.textContent=ok?'✓':'○';mark.setAttribute('aria-hidden','true');let status=item.querySelector('.rule-status');if(!status){status=document.createElement('span');status.className='rule-status sr-only';item.append(status);}status.textContent=ok?' (cumplido)':' (pendiente)';});
    if(confirmation)confirmation.setCustomValidity(confirmation.value&&confirmation.value!==value?'Las contraseñas no coinciden.':'');
  }
};
document.addEventListener('click',event=>{
 const button=event.target.closest('[data-password-target]');if(!button)return;
 const input=document.getElementById(button.dataset.passwordTarget);if(!input)return;
 const reveal=input.type==='password';input.type=reveal?'text':'password';
 button.setAttribute('aria-pressed',String(reveal));button.textContent=reveal?'Ocultar':'Mostrar';
 button.setAttribute('aria-label',(reveal?'Ocultar ':'Mostrar ')+(input.name==='password_confirmation'?'confirmación de contraseña':'contraseña'));
});
