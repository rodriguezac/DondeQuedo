# Activar correo, Google y Microsoft

La versión 0.4 conserva las cuentas existentes y añade flujos de verificación, recuperación y acceso externo. Al cerrar esta implementación **no hay credenciales SMTP/OAuth configuradas**: el correo funciona en modo local y Google/Microsoft aparecen deshabilitados. No se afirma una prueba de login real contra esos proveedores.

## Probar correo local

Inicia `.venv/bin/python -m campus_recupera.app_server` desde la raíz del proyecto. Al registrarte se prepara un mensaje de verificación; «¿Olvidaste tu contraseña?» prepara uno de recuperación. Los mensajes son archivos `.eml` en `var/private-mailbox`, permisos de directorio 700 y archivo 600. Ábrelos localmente con un lector de correo para usar el enlace. El directorio no está servido por HTTP ni incluido en Git/ZIP. No se envía nada a buzones externos y esta prueba no demuestra titularidad de una cuenta institucional.

El enlace lleva el token en el fragmento, se retira de la barra al cargar la página y requiere pulsar el botón para consumirse por POST. Verificación: una hora; recuperación: treinta minutos; un solo uso. Restablecer cierra todas las sesiones y anula los enlaces anteriores. La nueva contraseña debe tener 12–128 caracteres, una mayúscula y un número; la interfaz pide confirmación y permite mostrar/ocultar.

## Activar envío real

Configura mediante variables de entorno los nombres de `.env.example`, sin publicar claves ni pegarlas en chats. La app no carga ese archivo automáticamente. Usa `DQ_MAIL_TRANSPORT=smtp`, el host/puerto, usuario/clave, un remitente autorizado y `DQ_SMTP_TLS=starttls` o `ssl`. No se permite SMTP sin TLS. `DQ_BASE_URL` fija el origen de los enlaces; para publicación debe usar HTTPS.

Resend es una opción SMTP: requiere clave y dominio verificado; también puedes usar otro proveedor con SMTP/TLS. [Configuración oficial de Resend](https://resend.com/docs/send-with-smtp).

El envío SMTP se procesa en una cola acotada. Los mensajes fallidos quedan privados como `.eml` para diagnóstico; no hay reintento automático duradero ni confirmación de entrega al destinatario. El estado público indica transporte configurado, no recepción garantizada. Antes de activar para personas reales, probar recepción y revisar el remitente/origen.

## Google

Registra DóndeQuedó como cliente OAuth para aplicación Web en Google Cloud y configura el consentimiento. Solo se solicitan `openid profile email`. Registra exactamente la URL de retorno del origen elegido; con el predeterminado:

`http://127.0.0.1:8765/api/auth/oauth/google/callback`

Configura `DQ_GOOGLE_CLIENT_ID` y `DQ_GOOGLE_CLIENT_SECRET` en el proceso del servidor y reinícialo. Verifica inicio, cancelación y retorno con una cuenta de prueba. [Guía oficial Google OpenID Connect](https://developers.google.com/identity/openid-connect/openid-connect).

## Microsoft

Registra una aplicación Web en Microsoft Entra. Para permitir cuentas organizacionales y personales selecciona esa audiencia y usa `DQ_MICROSOFT_TENANT=common`. Para limitar a una universidad necesitas su tenant real y la configuración/consentimiento que permita su administración. No basta aceptar un texto con el dominio universitario.

Con el origen predeterminado, registra el retorno:

`http://127.0.0.1:8765/api/auth/oauth/microsoft/callback`

Configura `DQ_MICROSOFT_CLIENT_ID`, `DQ_MICROSOFT_CLIENT_SECRET` y el tenant. Si la consola exige otro origen loopback, usa el origen admitido y actualiza **tanto** `DQ_BASE_URL` como las URL de retorno; navega siempre mediante ese mismo origen. La aplicación admite Host localhost y 127.0.0.1, pero no debes mezclarlos durante el acceso externo. [Registro de aplicaciones](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app), [OIDC Microsoft](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc).

## Cuentas y permisos

El acceso externo crea un miembro, nunca personal. Google debe confirmar `email_verified`; Microsoft usa identidad firmada issuer/subject/tenant y no se asume que su email esté verificado. Si ya hay una cuenta local con ese correo, se pide entrar a ella y vincular explícitamente el proveedor en «Sobre el proyecto». No hay fusión automática por email. Para vincular, el desafío queda ligado al navegador y a una sesión local que debe seguir vigente.

Las pruebas verifican firmas RSA, issuer/audience/expiración/nonce, PKCE, state, repetición y permisos con intercambio HTTP/JWK simulado. No sustituyen probar las aplicaciones registradas con los proveedores. El servidor actual continúa siendo local; activar variables no convierte `http.server` en un despliegue de producción.

Referencias de seguridad aplicadas: [OWASP recuperación](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html), [PyJWT](https://pyjwt.readthedocs.io/en/stable/usage.html).

## Correos de coincidencias

Una coincidencia persistida entre reportes abiertos de pérdida y hallazgo crea un aviso interno para la cuenta que registró la pérdida y prepara un correo a su email registrado, tanto si la búsqueda parte del hallazgo como de la pérdida. El enlace abre el hallazgo y exige iniciar sesión. No incluye correo del otro usuario, evidencia privada ni texto libre generado por el modelo.

Cada pareja pérdida/hallazgo genera un solo aviso y una sola preparación de correo durante el funcionamiento normal, aunque se repita la búsqueda en sentido inverso. La tabla privada match_alerts conserva el trabajo pendiente: si falla la preparación, se reintenta al iniciar el servicio o completar otra búsqueda. mail_queued solo confirma aceptación por el transporte, no entrega al buzón. Como en otros envíos SMTP, un fallo posterior conserva el .eml privado y requiere revisión manual. Un cierre abrupto entre preparar el mensaje y marcarlo puede producir un duplicado al recuperar; no se promete entrega exactamente una vez.

El transporte local no envía al correo real. Para probar recepción externa, configurar SMTP y un remitente autorizado. Las pruebas automatizadas usan un buzón temporal y no contactan personas reales. No se envían retroactivamente avisos para coincidencias históricas anteriores a esta función.
