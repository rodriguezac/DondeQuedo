# Railway Free + Supabase + Gemini demo

Ruta alternativa elegida al rechazar tarjeta. El 14 de diciembre de 2026, Render pidió tarjeta con Free seleccionado antes de crear el servicio; no se introdujeron datos financieros ni se publicó allí. Railway ya tenía una cuenta con prueba vencida y cero proyectos: se cambió al plan Free sin tarjeta y se creó DondeQuedo desde su repositorio público. El primer build detectó una instrucción Docker VOLUME incompatible; se retiró. La publicación quedó activa en [DóndeQuedó](https://dondequedo-production.up.railway.app/).

La [documentación Free actual](https://docs.railway.com/pricing/free-plan) indica $5 de recursos mensuales, 1 proyecto, hasta 3 servicios y 0.5 GB de RAM por servicio, sin tarjeta. Los servicios duermen cuando no hay tráfico saliente y despiertan al recibir una solicitud; se detienen al agotar el crédito. Consultar la cuota que figure en la cuenta, no prometer disponibilidad permanente. No activar Hobby, Pro, cobro ni tarjeta. No crear otra base: usar Supabase ya migrado.

## Configuración

Se usa el Dockerfile raíz, rama main, una réplica, sin disco persistente ni base Railway. El puerto sale de PORT y el comando del CMD del contenedor. En Settings configurar Healthcheck Path `/health`, timeout 300 segundos y dominio generado `*.up.railway.app`. Railway fija `RAILWAY_PUBLIC_DOMAIN`, que se valida como origen HTTPS; las credenciales de nube son obligatorias. El dominio `healthcheck.railway.app` solo se admite en GET `/health`, nunca en cuentas, reportes o POST. No confiar en cabeceras Forwarded para construir enlaces.

Variables no secretas:

```dotenv
DQ_DEPLOY_MODE=production
DQ_DATA_DIR=/tmp/dondequedo
DQ_STORAGE_BACKEND=supabase
DQ_SUPABASE_BUCKET=dondequedo-photos
DQ_AI_PROVIDER=gemini-demo
DQ_GEMINI_MODEL=gemini-3.5-flash-lite
DQ_MAIL_TRANSPORT=local
PORT=8766
```

Guardar como variables privadas del servicio (no en Git): `DQ_DATABASE_URL`, `DQ_SUPABASE_URL`, `DQ_SUPABASE_SERVICE_ROLE_KEY`, `DQ_GEMINI_API_KEY`. El URI PostgreSQL conserva `sslmode=verify-full`. DQ_PUBLIC_ORIGIN y DQ_BASE_URL se pueden omitir cuando Railway publica RAILWAY_PUBLIC_DOMAIN. Si se especifican, deben coincidir con su dominio HTTPS.

El sistema guarda cuentas, sesiones, reportes, reclamaciones, resultados, avisos y cola de correo en PostgreSQL; las fotos quedan en Storage privado. `/tmp` solo es temporal. SQLite y Ollama se conservan para uso local. La eliminación de VOLUME del Dockerfile no elimina el volumen explícito de compose.yaml para Docker local.

## Alcance actual de IA y correo

Gemini gratuito solo admite los dos ejemplos ficticios fijados por catálogo y hash. Ya se completó una búsqueda real con MCP, ambos análisis multimodales y una sugerencia persistida en Supabase; no equivale a medir precisión poblacional. Los reportes reales no se envían a Gemini. Ver [evidencia](../docs/evidence/gemini-demo-pipeline-2026-12-14.json).

Brevo HTTPS está activo en Railway (`DQ_MAIL_TRANSPORT=brevo`, `external_delivery: true`) con clave privada transaccional y remitente verificado; se comprobó aceptación HTTP 201, recepción real en buzón, rechazo/reintento en `mail_outbox` y enlaces HTTPS públicos ([evidencia](../docs/evidence/brevo-live-verification-2026-12-14.json)). Al usar remitente `@gmail.com` sin dominio propio autenticado (DKIM/DMARC), algunos correos pueden clasificarse como spam; en producción universitaria se recomienda dominio institucional. Google/Microsoft OIDC conservan su implementación, sin credenciales de producción verificadas.

## Verificación y siguientes despliegues

El servidor público ejecuta el commit `3539aeb` integrado mediante PR #9, con CI aprobada: 134 pruebas Python y diez Node. Se comprobó portada 200, login de miembro y responsable 200, fotos autenticadas 200/anónimas 401, cookies Secure/HttpOnly/SameSite, reclamaciones e indicadores del responsable 200. La búsqueda iniciada mediante HTTPS público terminó en Railway con una coincidencia ficticia; no necesitó el modelo de la Mac.

El repositorio se añadió por URL pública; la interfaz indica **Auto deploy unavailable**. Tras integrar un cambio en main, abrir Settings → Source → Check for updates → Update y aplicar los cambios pendientes con Deploy. No afirmar publicación automática por cada push. Dockerfile se detecta automáticamente, aunque el selector muestre Railpack como valor por defecto.

Se reinició el contenedor y se compararon IDs de reportes y hash de fotografía autenticada antes/después: sin cambios. El login y /health siguieron funcionando. La [evidencia resumida](../docs/evidence/railway-public-verification-2026-12-14.json) no incluye claves ni cuentas.
