# Modelo de datos local — v0.3

## Extensión 0.4

`auth_tokens`: hash, usuario/email, propósito verify/reset, creado/vence; consumo transaccional. `auth_request_limits`: presupuestos persistentes por cuenta/cliente. `oauth_states`: state/browser hasheados, nonce/PKCE, proveedor, sesión ancla de vinculación y expiración. `oauth_identities`: clave proveedor/issuer/subject; no fusión por correo.

`notifications`: destinatario, clave de evento única por usuario, tipo/texto fijo del backend, destino interno, leído/creado. No contiene evidencia privada del reclamo ni texto libre del modelo.

`report_links`: pérdida/hallazgo/reclamación únicos, personal/fecha de vínculo, estado linked/returned y fecha de entrega. El propietario de la pérdida debe ser el reclamante aprobado. La devolución cambia ambos reportes, vínculo, reclamaciones, auditoría y avisos en una transacción.

Métricas: pares recuperados; entregas sin pérdida vinculada; tasa = pérdidas devueltas / pérdidas registradas ×100 (null sin denominador); tiempo mediano desde creación de pérdida hasta entrega vinculada (null sin pares). No son métricas de precisión del modelo ni de un piloto externo.


Estado documentado al **6 de diciembre de 2026**. SQLite en `var/app.sqlite3`; creación de tablas repartida entre `service.py`, `auth.py`, `media.py` y `matching.py`. Las conexiones del servicio activan claves foráneas. La demo anterior usa una base separada `var/demo-web.sqlite3`.

## Dominio

- **reports**: `id` PK, `reporter_id`, `kind`, `title`, `description`, `category`, `location`, `event_date`, `status`, `created_at`. Tipo `lost/found`; estado `open/returned`. `reporter_id` es vínculo lógico al usuario; el esquema histórico de reportes no declara FK a `users`.
- **claims**: `id` PK, `report_id` FK a reports, `claimant_id`, `evidence` privada, `status`, `reviewed_by`, `pickup_instructions` (opcional al aprobar), `created_at`. Estados `pending/approved/rejected/returned`. Las identidades se vinculan lógicamente con usuarios.
- **audit**: `id` PK autoincremental, `actor_id`, `action`, `entity_id`, `created_at`. No contiene evidencia ni imágenes.

Un reporte admite varias reclamaciones. Índices únicos parciales impiden más de una aprobada/devuelta por reporte y más de una activa por reporte/persona. Las transiciones críticas usan `BEGIN IMMEDIATE`, confirmación completa y rollback en errores.

La devolución crea `object.returned` y un `claim.rejected_on_return` por cada pendiente rechazada del mismo reporte, con ID de reclamación y actor responsable. Estados y auditoría se confirman juntos. El formato de fecha exige ASCII `YYYY-MM-DD` y calendario/no futuro; fechas de creación/auditoría son ISO UTC.

## Cuentas y sesiones

- **users**: `id` PK, `name`, `email` UNIQUE, `password_hash`, `role`, `profile`, `email_verified`, `created_at`. Rol `member/custodian`; perfil `student/finder`. Registro web crea miembro, sin aceptar privilegios del cliente. Hash Argon2id; correo normalizado. La bandera `email_verified` se crea en 0 y cambia al consumir un token de verificación válido.
- **sessions**: `token_hash` PK, `user_id` FK users con borrado en cascada, `csrf_token`, `created_at`, `expires_at`. Fechas numéricas epoch; sesión de 12 horas. El token de cookie no se almacena en claro.
- **login_limits**: `key_hash` PK, `attempts`, `window_start`. Presupuestos por correo/cliente en ventana de 15 minutos; no guarda el correo o dirección de cliente en claro dentro de esa clave.

El cambio de perfil no cambia el rol. Las cuentas de responsable se provisionan por CLI local. La aplicación principal resuelve el actor desde sesión, no desde un selector o encabezado arbitrario.

## Fotografías

- **photos**: `id` PK, `report_id` FK reports, `storage_name` UNIQUE, `width`, `height`, `mime_type`, `created_at`.

Máximo tres por reporte. Se reciben JPEG/PNG/WebP estáticos, hasta 6 MiB y 16 megapíxeles; se recodifican a JPEG limpio. Archivos en `var/private-photos`, fuera del directorio web, con nombres opacos. La API devuelve ID, URL autenticada, dimensiones y MIME; nunca `storage_name` o ruta física.

Las fotos del objeto están disponibles para comunidad autenticada. La evidencia de propiedad pertenece a la reclamación y mantiene permisos más restrictivos; no se reutiliza como contexto de coincidencias. Si falla el alta de una foto, se revierte la fila y se elimina el archivo recién creado.

## Búsquedas y coincidencias

- **match_runs**: `id` PK, `owner_id`, `source_report_id` FK reports, `status`, `steps` JSON, `error`, `model`, `created_at`, `updated_at`. Estados `queued/running/completed/failed`. `owner_id` conserva al dueño de la fuente incluso si un responsable inicia la búsqueda.
- **matches**: `id` PK, `run_id` FK match_runs, `candidate_report_id` FK reports, `level`, `reason`, `differences` JSON, `report` JSON. Unicidad `(run_id,candidate_report_id)`. Solo niveles `medium/high`; `low` no se persiste como sugerencia.

`steps` registra rol, estado y detalle acotado; `report` conserva una instantánea del contexto público permitido y metadatos de fotos, no bytes ni evidencia privada. El resultado explica similitudes/diferencias sin acreditar propiedad. No modifica reportes ni reclamaciones.

Un worker procesa hasta tres ejecuciones totales activas/en cola. En el arranque de esta aplicación de instancia única, ejecuciones pendientes de una instancia interrumpida pasan a fallo y se permite reintentar. `matches` y finalización del run se guardan en una transacción. En la lectura MCP se usa otra conexión estrictamente de solo lectura.

## Evolución pendiente

Activación externa de Google/Microsoft y SMTP, migraciones versionadas y evaluación con fotografías naturales. Verificación, recuperación, avisos, vínculo pérdida-hallazgo y métricas están implementados (ver extensión 0.4 al inicio). La evaluación real de seis pares sintéticos obtuvo 5/6 criterios, con falso positivo E02; no mide precisión poblacional. Evidencia y límites en `../evidence/`.

## Cola de avisos de coincidencias

`match_alerts(lost_report_id, found_report_id, user_id, mail_queued)` tiene clave primaria compuesta por pérdida/hallazgo. Se inserta junto al aviso interno y resultados; el correo se prepara después de confirmar la transacción. user_id corresponde al reporter_id real de la pérdida; el email y nombre se consultan en users al despachar y no se añaden al resultado público. mail_queued indica aceptación por el transporte, no entrega confirmada. Los pendientes se recuperan al iniciar/completar búsquedas y solo si ambos reportes siguen abiertos. Ver límites SMTP/reintento en CONFIGURACION-CORREO-SSO.md.

## Variante PostgreSQL / Supabase (preparada)

Las mismas tablas viven en el esquema privado `dondequedo`; audit.id usa identidad PostgreSQL y los tiempos Unix usan DOUBLE PRECISION. `photos.ai_consent` es 0 por defecto: autoriza adjuntar esa fotografía a la IA externa, sin conceder acceso público. El objeto JPEG vive en el bucket privado y la tabla conserva solo su clave opaca/medidas. `mail_outbox(id,payload,status,attempts,created_at)` conserva correo pendiente en PostgreSQL; el contenido se elimina al aceptar el proveedor el envío y no se expone por API. Sesiones/tokens de cuenta siguen en PostgreSQL y no dependen del disco de Render. La migración excluye sesiones y tokens locales.
