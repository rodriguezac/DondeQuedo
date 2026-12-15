# API de DóndeQuedó — cuentas, fotografías, MCP y coincidencias

## Extensión 0.4

Las rutas nuevas usan sesión/CSRF/Origin salvo los POST públicos de recuperación/verificación, que requieren Origin y token de acción cuando corresponde.

- GET `/api/auth/config`: modo local/SMTP y proveedores configurados, sin secretos.
- POST `/api/auth/register`: añade `password_confirmation` obligatorio; política 12–128, mayúscula y número.
- POST `/api/auth/forgot-password`: `{email}`, respuesta genérica aun inexistente/limitado; prepara mensaje privado.
- POST `/api/auth/reset-password`: `{token,password,password_confirmation}`; un uso, revoca sesiones, sin auto-login.
- POST `/api/auth/verify-email`: `{token}`; un uso, confirma email. GET de la página no consume.
- POST `/api/auth/request-verification`: sesión + CSRF, prepara/reenvía instrucciones con límite.
- GET `/api/auth/oauth/{google|microsoft}/start` y `/callback`: code flow con PKCE, nonce, state ligado al navegador. `?link=1` exige sesión y conserva su hash como ancla; callback requiere que siga vigente. Proveedor no configurado: 503.
- GET `/api/notifications?page=1&page_size=6`: `{items,unread_count,page,page_size,total,total_pages,snapshot}`, solo destinatario y sin avisos eliminados. POST `/api/notifications/{id}/read`: idempotente propio, 404 ajeno/eliminado.
- POST `/api/notifications/{id}/dismiss` y `/restore`: `{ok:true}`, con sesión y CSRF, solo destinatario (también para personal). Eliminación reversible mediante dismissed_at; no elimina el evento ni reportes. Restaurar conserva read_at; un reintento del evento no resucita un aviso eliminado.
- GET `/api/claims/{id}/recovery-candidates`: solo personal, pérdidas abiertas del reclamante aprobado.
- POST `/api/report-links`: `{lost_report_id,found_report_id}`, personal, pares abiertos/únicos y reclamante aprobado coincidente.
- GET `/api/metrics`: solo personal, totales globales agregados sin evidencia.

`return` cierra ambos reportes si hay vínculo válido y envía avisos dentro de la misma transacción. Se conserva entrega sin vínculo. Google/Microsoft inactivos se ocultan en acceso/vinculación; Brevo externo requiere activación real; ver guía de correo/SSO.


Estado documental revisado al **13 de diciembre de 2026**. Aplicación principal: `python -m campus_recupera.app_server`, base `http://127.0.0.1:8765`. Desarrollo en loopback; el perfil ASGI/Docker/HTTPS está descrito en `../../deploy/DEPLOYMENT.md` y no constituye una publicación pública ni SSO institucional.

## Sesión y controles HTTP

La aplicación principal autentica con cookie `dq_session` HttpOnly, SameSite=Strict, vida máxima de 12 horas y token almacenado en base solo como hash. Los POST exigen un `Origin` exacto autorizado; producción fija el origen HTTPS de despliegue. Tras login/registro, los POST autenticados exigen además `X-CSRF-Token`, entregado por el servidor al iniciar/consultar sesión. No se acepta el rol por un encabezado de demo.

JSON UTF-8, máximo 32 KiB salvo carga binaria de fotografías. Cada cuenta pública expone `id`, `name`, `email`, `role`, `profile`, `email_verified`; nunca el hash de contraseña o sesión. `email_verified` empieza en false y se confirma al consumir un token de verificación válido.

### Acceso público

- `GET /`, `/app`, `/login` y recursos estáticos: documentos y recursos de la interfaz; consultar datos requiere sesión.
- `GET /health`: salud HTTP. Su indicador `ai_configured` describe la integración habilitada en código; **no prueba que el modelo esté instalado, disponible o que se haya realizado una inferencia**.
- `POST /api/auth/register`: JSON `name`, `email`, `password`, `password_confirmation`, `profile` opcional (`student` o `finder`). Crea siempre miembro y sesión; 201. Un rol/ID/verificación enviado por el cliente no eleva permisos.
- `POST /api/auth/login`: JSON `email`, `password`; 200 con `user` y `csrf_token`, cookie de sesión. Intentos limitados por correo y cliente, ventana de 15 minutos; error genérico ante credenciales incorrectas.

### Sesión autenticada

- `GET /api/auth/me`: devuelve `user` y `csrf_token` de la sesión vigente.
- `POST /api/auth/logout`: revoca la sesión y elimina cookie.
- `POST /api/auth/profile`: `profile` (`student`/`finder`) para miembros. Cambia experiencia de usuario, **no** el rol. El personal responsable se administra por CLI.

Las contraseñas deben tener entre 12 y 128 caracteres, una mayúscula y un número, y se guardan con Argon2id. Crear personal responsable no es una ruta web: `python -m campus_recupera.manage create-custodian --name ... --email ...`, con contraseña pedida de forma oculta y base predeterminada `var/app.sqlite3`.

## Reportes y reclamaciones

Todas las rutas siguientes requieren sesión. Los POST requieren Origin y CSRF.

- `POST /api/reports`: `kind` (`lost`/`found`), `title`, `description`, `category`, `location`, `event_date`. Fecha ASCII exacta `YYYY-MM-DD`, calendario válido y no futura según America/Panama; se limpian espacios exteriores. 201.
- `GET /api/reports?page=1&page_size=9&kind=found&category=Botellas`: página de reportes autenticados. Devuelve `{items,page,page_size,total,total_pages,snapshot,summary}`. `summary` contiene los totales globales `open`, `found` y `returned` (hallazgos devueltos), sin identidades.
- Parámetros comunes de paginación: `page` desde 1 (máximo 1.000.000), `page_size` de 1 a 100 (por defecto 100) y `snapshot` UTC devuelto por la primera página. Orden estable `created_at DESC,id DESC`; el corte temporal evita que altas posteriores desplacen páginas existentes. Una página fuera del total se ajusta a la última; vacío es página 1 de 1. Datos inválidos devuelven 400.
- Filtros de reportes en servidor: `kind=lost|found`, `status=open|returned`, `category` exacta, `q` (título/descripción/lugar, hasta 200 caracteres) y `location` (hasta 200). Búsqueda sin distinción de mayúsculas o tildes; `%`, `_` y `!` son literales. Lugar normaliza también «Edificio No. 1»/«Edificio 1».
- `GET /api/me/reports` admite los mismos parámetros, fijando siempre el dueño desde la sesión; el cliente no puede sustituirlo con un `reporter_id`.
- `GET /api/notifications` admite los parámetros comunes y devuelve únicamente avisos activos del destinatario, incluso para personal. `unread_count` cuenta todos sus avisos sin leer, no solo la página. Borrar/restaurar ajusta el total y conserva lectura/idempotencia.
- El snapshot fija el límite de altas; no es una transacción duradera que congele cambios de estado o eliminaciones entre peticiones. Recargar/filtros inicia una vista nueva. El cliente descarta respuestas antiguas ante búsquedas o navegación concurrentes.
- `GET /api/reports/{id}`: detalle individual autenticado, independiente de la página del catálogo.
- `POST /api/reports/{id}/edit`: solo propietario del reporte o personal responsable y solo sobre reportes abiertos; actualiza `kind`, `title`, `description`, `category`, `location` y `event_date` con las mismas validaciones de alta y auditoría `report.updated` (`200`). Impide cambiar `kind` si el reporte ya tiene reclamaciones o vínculos (`409`).
- `POST /api/reports/{id}/claims`: `evidence` privada. Crea reclamación pendiente; 201.
- `GET /api/claims`: hasta cien reclamaciones propias; el responsable ve todas. Incluye datos públicos y fotografías del hallazgo (`report_photos`), título de pérdida vinculada si existe, `pickup_instructions` y, solo para personal responsable, `claimant_name`/`claimant_email`.
- `GET /api/claims/{id}`: reclamante o responsable.
- `POST /api/claims/{id}/review`: solo responsable; `decision` (`approved`/`rejected`) y `pickup_instructions` opcional (hasta 600 caracteres al aprobar). Prohíbe revisar reclamación propia. Al aprobar, prepara correo al reclamante con código de caso e instrucciones de retiro (sin evidencia privada).
- `POST /api/claims/{id}/return`: solo responsable; requiere aprobación previa y registra entrega. Cierra el hallazgo y rechaza reclamaciones pendientes del mismo objeto, con auditoría individual en una transacción; al cerrar prepara correo de agradecimiento y celebración del reencuentro al propietario (sin evidencia privada).

Reporte: `id`, `kind`, `title`, `description`, `category`, `location`, `event_date`, `status`, `created_at`, `photos` y `can_manage`. La identidad interna del reportante no se devuelve en el catálogo. Reclamación autorizada: `id`, `report_id`, `claimant_id`, `evidence`, `status`, `reviewed_by`, `created_at`. La evidencia no se entrega al modelo ni se publica en los reportes.

## Fotografías de reportes

- `POST /api/reports/{id}/photos`: cuerpo binario, no JSON/multipart; `Content-Type` JPEG, PNG o WebP coincidente con contenido. Hasta 6 MiB, 16 megapíxeles y cinco fotografías estáticas por reporte. Solo propietario o responsable y solo reporte abierto; 201.
- `POST /api/reports/{id}/photos/{photo_id}/delete`: solo propietario o responsable y solo reporte abierto; elimina la fotografía de la base y del almacenamiento privado (local o Supabase Storage) con auditoría `photo.deleted` (`200`).
- `GET /api/reports/{id}/photos`: `{ "items": [...] }` con metadatos.
- `GET /api/photos/{photo_id}`: bytes JPEG, solo sesión autenticada. No existe directorio estático público para estas imágenes.

Metadatos: `id`, `report_id`, `url`, `width`, `height`, `mime_type`. Los archivos se validan, orientan y recodifican a JPEG nuevo sin metadatos heredados; la ruta física y nombre de almacenamiento no se exponen. Las fotografías de objetos son compartidas con la comunidad autenticada; la evidencia privada de propiedad sigue siendo un campo separado de reclamación, no una foto pública.

## Coincidencias generativas

- `GET /api/ai/status`: `{ "available": bool, "model": "gemma3:4b", "vision": bool }`. Metadatos de Ollama, caché de 15 segundos, sin inferencia. `available` requiere modelo instalado con visión.
- `POST /api/reports/{id}/match-runs`: fuente propia o permiso real de responsable; reporte abierto. Inicia búsqueda asíncrona; 202 con `{ "id", "status", "source_report_id" }`. Si ya hay ejecución activa para la misma fuente devuelve esa ejecución. Sin modelo disponible, 503; límite de ejecuciones, 429.
- `GET /api/match-runs/{run_id}`: propietario de la fuente o responsable. Devuelve `id`, `source_report_id`, `status`, `steps`, `matches`, `error`, `model`.
- `GET /api/reports/{id}/matches`: última ejecución autorizada, o `{ "status": "not_started", "matches": [] }`.

Estados de búsqueda: `queued`, `running`, `completed`, `failed`. Paso: `role`, `status`, `detail`. Sugerencia: `id`, `candidate_report_id`, `level` (`medium`/`high`), `reason` en español, `differences`, `report` con contexto público. El nivel es similitud orientativa, **no probabilidad de propiedad**. Salidas `low`, inventadas, duplicadas o fuera de esquema no se publican como coincidencias válidas.

La implementación usa MCP real y roles generativos con esquema JSON. Las pruebas unitarias del modelo son simuladas. Por separado, el primer smoke multimodal real del coordinador terminó en `completed` y recuperó el candidato esperado con fotos sintéticas; evidencia: `docs/evidence/multimodal-live.json`. La segunda ejecución posterior al ajuste del prompt también se completó desde la interfaz con el candidato esperado y explicación basada en atributos (`docs/evidence/multimodal-ui-live.json`). Ambos smoke tests usan el mismo caso positivo sintético; no demuestran exactitud general.

## MCP interno — stdio, no endpoint web

El backend inicia `python -m campus_recupera.mcp_server --db ABS --actor-id ID --source UUID`. Actor y fuente son contexto fijo del proceso y se verifican en base; no son elecciones del modelo. SQLite abre `mode=ro` y `query_only`.

- `search_candidate_reports(limit=4)`: rango 1…8; fuente y candidatos abiertos de tipo opuesto, priorizados por categoría/fechas.
- `get_report_for_matching(report_id)`: solo fuente o candidatos previamente recuperados en la sesión.

Son únicamente dos herramientas de lectura; no hay operaciones MCP de aprobar/devolver. Excluyen usuarios, correos de cuenta, hashes, evidencia de reclamación y rutas de disco. El pipeline fija cuatro candidatos y recibe metadatos de fotos, no archivos arbitrarios.

## Errores y límites pendientes

Forma `{ "error": "mensaje" }`: 400 validación; 401 sesión ausente/caducada; 403 permisos/Origin/CSRF; 404 recurso; 409 estado o duplicado; 413 tamaño; 415 formato de contenido; 429 límite de acceso/cola; 503 modelo/servicio no disponible. Un fallo del análisis conserva reportes y permite reintentar.

Pendientes: OpenAPI, activación de Brevo y recepción real de correos, evaluación ampliada Gemini con datos ficticios. Google/Microsoft quedan opcionales fuera del alcance actual. Railway HTTPS público ya funciona con Supabase privado. Verificación, recuperación, vínculo pérdida-hallazgo y perfil ASGI/HTTPS ya están implementados.

## Compatibilidad con demostraciones anteriores

`demo_server.py` conserva actores ficticios y `X-Demo-Role` en **8767**, base `var/demo-web.sqlite3`, frontend separado en `demo_web/`; no es la aplicación autenticada ni prueba de IA. `server.py` conserva la API antigua de tokens de desarrollo. No confundir sus credenciales o contratos con sesiones de `app_server.py`.

### Destinatarios de coincidencias

Al completar una búsqueda se conserva match.completed para su dueño. Por cada pareja pérdida/hallazgo abierta, match.found notifica a quien registró la pérdida, con destino `/app?object=<hallazgo>`. Se prepara correo a su email de cuenta mediante el transporte configurado, fuera de la transacción de resultados. La deduplicación se mantiene por pareja, independientemente del sentido de la búsqueda. No se exponen emails entre usuarios ni se cambia el proceso de reclamación humana.

### Variante de nube

Las rutas del navegador se conservan. Subir una fotografía acepta `X-DQ-AI-Consent: true` para permitir su uso externo; se valida un único encabezado y se devuelve ai_consent. Para iniciar match-runs con proveedor Groq el JSON debe incluir `cloud_ai_consent: true`, además de sesión/CSRF. `/api/ai/status` identifica provider=groq; la cuota o fallo externo no cambia reportes ni permite acciones del responsable. Storage y proveedores solo se acceden desde backend, con claves fuera de respuestas públicas. `/health` y los callbacks usan el origen HTTPS fijo de Render.
