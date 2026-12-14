# Historial de cambios

## 2026-12-14 — Demo pública sin tarjeta, Brevo activo y evaluación 6/6

- Publicar DóndeQuedó en Railway Free con PostgreSQL y fotos privadas en Supabase; comprobar persistencia tras reinicio.
- Activar y verificar correo transaccional Brevo HTTPS en Railway (`external_delivery: true`), incluyendo verificación, recuperación, coincidencias, coordinación de retiro, agradecimiento por reencuentro y reintento en `mail_outbox` (#4).
- Resolver el falso positivo histórico E02 en Ollama (`gemma3:4b`) mediante restricción `enum` de IDs en esquema local y verificación determinista de conflictos explícitos (`match_consistency.py`), alcanzando `6/6` en los casos sintéticos congelados (#3).
- Implementar evaluador aislado de nube (`cloud_evaluation.py`) y completar dos corridas reales de Gemini (`gemini-3.5-flash-lite`) sobre los 6 pares sintéticos congelados con `6/6` aprobados y cero filtración de datos reales (#12).
- Rediseñar panel del responsable, coordinación de retiro, pestaña Reencuentros, catálogo de edificios UTP con autocompletado, confetti y paginación en servidor (#14–#19).
- Render no se activó por requerir tarjeta. Google/Microsoft OIDC permanecen ocultos mientras no estén configurados.


## Preparación del semestral — 2026-12-13

- Navegación con botón flotante y encabezado que reaparece al detener el scroll.
- Guía original contrastada; nombre del curso, specs y mapa de laboratorios actualizados.
- Presentación alineada con cuatro entregables más AI Development Log, con preguntas y guion para ensayo.

## 0.5.0 — Entrega final — 2026-12-06

- Repositorio GitHub público con README, historial, ramas e issues.
- Revisión de accesibilidad, arnés axe local y correcciones de teclado, foco, nombres y contraste.
- Servidor ASGI de producción, Docker no root, Compose local y configuración HTTPS con Caddy.
- Workflow de CI con pruebas, validación de skill, JavaScript, Compose y construcción/smoke de imagen.
- Diagrama final editable, presentación de cinco diapositivas y guion de 3:40 con demo aislada real.
- 112 pruebas Python y 6 pruebas Node aprobadas localmente. Activación externa OAuth/SMTP y hosting público pendientes.

## Revisión de curso y primera ronda multiagente — 2026-12-05

- Revisión de 16 guías, 112 páginas, con fuentes, hashes y aplicación de conceptos.
- Ejecución separada de análisis, desarrollo, revisión y QA con informes y trazabilidad.
- Fecha de reporte estricta YYYY-MM-DD; auditoría individual de rechazos automáticos sin evidencia privada y con rollback transaccional.
- 25 pruebas aprobadas por desarrollo, revisión y QA independientes; 21 en baseline.
- Enlace profundo fuera de los primeros 100 reportes registrado como pendiente R-02/CR-020.


## Estilo unificado de perfiles — 2026-12-04

- Estudiante, comunidad y responsable comparten marca, navegación horizontal, fondo blanco, azul eléctrico, naranja y amarillo.
- Reportes, reclamaciones, panel de revisión, información, formularios y estados actualizados al estilo de la portada.
- Mensajes adaptados al perfil y formulario de hallazgo preseleccionado para comunidad.
- Verificación de las tres identidades, vistas y formulario en navegador; 21 pruebas aprobadas.


## Página principal — 2026-12-04

- Inicio editorial con collage original, tipografía grande, azul eléctrico, naranja y amarillo.
- Explicación del proyecto, pasos, preguntas frecuentes y reportes recientes desde la API.
- Catálogo conservado en `/app`, con enlaces directos a registro de pérdida, hallazgo y detalle de objeto.
- Verificación de rutas, navegación y diseño en escritorio y móvil.


## Cambio de nombre — 2026-12-04

- Nombre público actualizado a **DóndeQuedó**: cabecera, pie, título de pestaña y documentación.
- Se conserva la estructura interna y los datos existentes. Sin cambios funcionales.

## 0.2.0 — 2026-12-04

- Demo web local con catálogo ilustrado, búsqueda, filtros y formulario de reportes.
- Reclamaciones privadas y panel del responsable con aprobación y devolución.
- Tres perfiles simulados; no se presentan como autenticación real.
- Listado de reclamaciones autorizado por actor.
- Datos de demostración persistentes en base separada y comprobaciones de Host/origen.
- 21 pruebas aprobadas y recorrido manual en navegador, desde reclamación hasta devolución.

## 0.1.0 — 2026-12-04

- Consigna leída desde Teams y PDF adjunto; diferencia de fechas documentada.
- Tema y arquitectura original incorporados al proyecto.
- Especificaciones, backlog y roles de agentes definidos.
- Dominio y API local de reportes, reclamaciones y devoluciones.
- Persistencia SQLite, restricciones de concurrencia, permisos y auditoría.
- Pruebas unitarias e integración HTTP.
- IA generativa, MCP y frontend pendientes; no se presentan como funcionales.

## 0.3.0 — 6 de diciembre de 2026

Cuentas persistentes y permisos reales, sesiones/cookies/CSRF, CLI de responsables, fotografías privadas saneadas, servidor/cliente MCP stdio y coincidencias multimodales explicadas con Ollama/Gemma3. Portada y perfiles mantienen estilo; acceso, fotos, Mis reportes y Coincidencias integrados. Demo ficticia aislada en 8767. QA: 62 casos; pruebas posteriores de prompt/JS y dos ejecuciones reales del caso sintético, incluida interfaz. Evidencias y aportes en AI Development Log y carpeta de ronda auth-photos-ai.

## 0.4.0 — 6 de diciembre de 2026

- Contraseña con mayúscula/número, confirmación y botones mostrar/ocultar.
- Verificación y recuperación por token de un uso, buzón local y SMTP configurable.
- Google/Microsoft OIDC implementados; activación pendiente de credenciales y prueba externa.
- Avisos internos de coincidencias/reclamaciones, lectura aislada e idempotencia.
- Pérdidas/hallazgos vinculados, devolución atómica de ambos e indicadores.
- Skill propia portable creada, validada y usada en revisión independiente.
- 94 pruebas únicas; evaluación real de seis casos, dos corridas con 5/6 y falso positivo E02 conservado.

## 2026-12-14 — preparación de nube

- Render Free: contenedor Python/ASGI, origen HTTPS de plataforma y arranque que rechaza persistencia efímera.
- Adaptador PostgreSQL (Supabase), esquema privado, parámetros SQL, auditoría con identidad y MCP READ ONLY; SQLite continúa disponible en local.
- Bucket Supabase privado, acceso autenticado mediante backend y autorización opcional por foto para IA externa.
- Proveedor Groq multimodal con JSON validado y cuota/error controlados; confirmación antes de iniciar búsquedas externas.
- Transporte Brevo HTTPS y cola de correo PostgreSQL recuperable al reiniciar; SMTP local conservado.
- Migración con snapshot, cantidades verificadas, destino vacío y exclusión de sesiones/tokens; no modifica datos locales.
- CI con PostgreSQL real y nueve nuevas pruebas de nube; 126 Python + 10 JavaScript aprobadas localmente. Docker probado sin privilegios con 512 MiB.
- Arquitectura/guías actualizadas como **preparadas**, sin afirmar publicación o inferencia real externa. Activación de cuentas/secretos todavía pendiente.
