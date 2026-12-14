# Criterios de aceptación y evidencia

Estado documental: 14 de diciembre de 2026. Aplicación principal autenticada de DóndeQuedó. Los nombres de pruebas permiten encontrar la evidencia en `tests/`; los resultados de IA real están separados de los tests simulados. Los IDs CA-01…13 conservan la trazabilidad original de las reglas.

## Reportes y permisos

- **CA-01:** al registrar un reporte válido, el miembro recibe un identificador y puede consultarlo. Evidencia: `test_app_server.py` y `test_service.py`, creación y filtros. Implementado.
- **CA-02:** una solicitud sin sesión no obtiene los datos de reportes de la API principal. Evidencia: `test_authentication_csrf_and_no_role_escalation` en `test_app_server.py`. Implementado. La API antigua de demostración no define el contrato principal.
- **CA-03:** un tercero no lee evidencia de una reclamación ajena. Evidencia: `test_evidence_visible_only_to_claimant_and_staff` en `test_service.py` y controles HTTP en `test_app_server.py`. Implementado.
- **CA-04:** dos aprobaciones concurrentes para el mismo objeto no producen dos reclamaciones aprobadas. Evidencia: `test_two_simultaneous_approvals_only_one_succeeds` en `test_service.py`. Implementado.
- **CA-05:** una devolución autorizada cierra el hallazgo y registra rechazos automáticos/auditoría en una transacción. Evidencia: `test_return_closes_report_rejects_pending_and_audits` y pruebas de rollback en `test_service.py`. Implementado; CA-12 amplía al par vinculado.
- **CA-06:** JSON malformado produce 400 sin crear datos. Evidencia: `test_malformed_json_and_non_object` en `test_api.py` y validación de encuadre/cuerpo en `test_deployment.py`. Implementado.

## Fotografías e IA

- **CA-07:** se validan contenido, tamaño, dimensiones, cantidad y acceso de fotografías privadas. El límite es de cinco por reporte; una sexta se rechaza incluso ante subidas concurrentes. Evidencia: `test_media.py` y `test_private_photo_and_report_ownership` en `test_app_server.py`. Implementado.
- **CA-08:** una ejecución real del modelo puede guardar una coincidencia explicada para reportes autorizados. Evidencia: `../evidence/evaluation-2026-12-14-ollama-consistency.json` (Ollama `gemma3:4b`, `6/6` con control determinista de conflictos) y `../evidence/evaluation-2026-12-14-gemini.json` / `evaluation-2026-12-14-gemini-consistency.json` (Gemini `gemini-3.5-flash-lite`, `6/6` en dos corridas reales). Implementado y probado con seis pares sintéticos congelados; no acredita precisión poblacional ni rendimiento con fotografías naturales.
- **CA-09:** el modelo no dispone de herramientas para aprobar o entregar y el código rechaza IDs, acciones y esquemas inválidos. Evidencia: `test_invented_ids_duplicate_ids_extra_actions_and_malformed_json_are_blocked` en `test_matching.py`. Controles implementados. Resistencia a todas las formas de prompt injection y un experimento adversarial amplio siguen sin demostrarse.
- **CA-10:** MCP consulta candidatos/detalles autorizados sin evidencia de propiedad ni operaciones de escritura. Evidencia: `test_stdio_initialize_list_and_calls_are_real_and_read_only` y contexto no falsificable en `test_mcp.py`. Implementado con MCP stdio real.
- **CA-11:** si falta el modelo, el reporte sigue guardado y se conserva la búsqueda manual. Evidencia: `test_model_unavailable_preserves_report_and_creates_no_run` en `test_matching.py`. Implementado.

## Recuperación y cuentas

- **CA-12:** vincular pérdida/hallazgo requiere personal autorizado y reclamación aprobada; devolver cierra ambos y cuenta una recuperación. Evidencia: `test_requires_staff_approved_claim_and_matching_owner`, `test_link_then_return_closes_both_and_counts_once` y rollback en `test_lifecycle.py`. Implementado.
- **CA-13:** autenticación y permisos reales para comunidad y personal del prototipo de un campus. Evidencia: `test_auth.py`, `test_app_server.py`, `test_deployment.py`. Implementado. La propuesta inicial mencionaba permisos «por institución»: multitenencia entre universidades y SSO institucional no forman parte de la implementación actual y no se dan por aprobados.
- **CA-14:** contraseñas con mayúscula/número, confirmación y tokens verify/reset de un uso; restablecer revoca sesiones. Evidencia: `test_lifecycle.py`, `test_http_lifecycle.py` y `../evidence/brevo-live-verification-2026-12-14.json` (Brevo HTTPS activo en Railway con recepción confirmada y reintento en `mail_outbox`).
- **CA-15:** cada miembro consulta sus avisos y el personal accede a métricas según su rol. Evidencia: privacidad, idempotencia y permisos de métricas en `test_lifecycle.py`. Implementado.

- **CA-16:** cada destinatario puede quitar sus avisos, deshacer y actualizar el contador; un tercero, incluido el personal, no puede quitarlos o restaurarlos. Requiere sesión/CSRF. Se conserva el evento para evitar duplicados y el estado leído al restaurar. Evidencia: test_notification_dismissal.py, HTTP lifecycle, PostgreSQL y notification-dismissal.test.cjs.
- **CA-17:** Google/Microsoft solo aparecen como opciones de acceso/vinculación si su estado del servidor es true; sin configuración o ante error no se ofrecen controles inactivos. Evidencia: auth-form.test.cjs y comprobación de interfaz.

## Límites de aceptación

La suite automática no sustituye la comprobación de propiedad física ni la aceptación final de la estudiante/profesor. Tras incorporar la restricción de IDs por esquema y la comprobación determinista de conflictos explícitos (`match_consistency.py`), la evaluación de seis pares sintéticos congelados obtiene `6/6` tanto en Ollama (`gemma3:4b`) como en Gemini (`gemini-3.5-flash-lite`), manteniendo el corpus congelado y sin afirmar precisión poblacional ni desempeño con fotografías naturales. La demo pública se ejecuta en Railway/Supabase con correo Brevo HTTPS activo y Gemini limitado a objetos ficticios; no se declara un piloto universitario real. Google/Microsoft no activos se ocultan por decisión de Angélica.

- **CA-18:** reportes y avisos se recorren con páginas del servidor, orden estable, total y snapshot. Buscar/filtrar encuentra reportes fuera de los primeros cien; Mis reportes y avisos conservan el alcance de sesión. Pruebas con 207 registros en SQLite/PostgreSQL verifican recorrido sin duplicados/omisiones y altas posteriores al snapshot; la interfaz muestra 9 reportes/6 avisos por página y descarta respuestas antiguas. Cambios de estado/eliminaciones no quedan congelados entre páginas.
- **CA-19:** celebrar una devolución tolera JSON malformado, null, objetos o arrays con tipos inesperados en localStorage; conserva solo IDs de texto, guarda una lista válida y no repite una celebración ya registrada. No cambia el cierre ni los permisos del servidor.
