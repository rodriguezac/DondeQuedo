# API v0.1 — local

Base: `http://127.0.0.1:8765`. JSON UTF-8, máximo 32 KiB por petición JSON. Rutas protegidas con `Authorization: Bearer <token-de-desarrollo>`. Los tokens se configuran en entorno; no se aceptan identidades ni roles elegidos por el cliente.

## Rutas implementadas

- `GET /health`: público, devuelve `status`, `iteration`, `ai_enabled: false`.
- `POST /api/reports`: miembro o responsable. Campos `kind` (`lost`/`found`), `title`, `description`, `category`, `location`, `event_date` (formato ASCII exacto `YYYY-MM-DD`, fecha de calendario válida y no futura según America/Panama; se conserva la limpieza previa de espacios exteriores). Responde 201.
- `GET /api/reports?kind=found&category=Botellas`: lista de hasta 100 reportes, más recientes primero. Responde `{ "items": [...] }`. Filtros opcionales.
- `GET /api/reports/{id}`: reporte visible para miembros, sin identidad interna del reportante.
- `POST /api/reports/{id}/claims`: campo `evidence` privado. Crea reclamación pendiente; responde 201.
- `GET /api/claims`: lista hasta 100 reclamaciones propias; el responsable ve todas. Incluye título y ubicación del reporte.
- `GET /api/claims/{id}`: reclamante o responsable.
- `POST /api/claims/{id}/review`: solo responsable. Campo `decision`: `approved` o `rejected`.
- `POST /api/claims/{id}/return`: solo responsable, sin cuerpo; registra devolución de una reclamación aprobada.

Un reporte devuelve `id`, `kind`, `title`, `description`, `category`, `location`, `event_date`, `status`, `created_at`. Una reclamación autorizada devuelve `id`, `report_id`, `claimant_id`, `evidence`, `status`, `reviewed_by`, `created_at`. Fechas de auditoría y creación en UTC.

## Errores

400 validación; 401 credencial ausente/inválida; 403 permiso insuficiente; 404 recurso o ruta desconocida; 409 conflicto de estado; 413 cuerpo vacío o superior al límite de este prototipo; 415 tipo de contenido distinto de JSON. Forma: `{ "error": "mensaje" }`.

## Pendientes

Paginación completa, OpenAPI, fotografías, coincidencias de IA, notificaciones, autenticación real y protección para despliegue. Esta API no ofrece operaciones MCP todavía.

## Adaptador de demo web

`demo_server.py` sirve HTML, CSS y JS y reutiliza esta API. El encabezado `X-Demo-Role` selecciona exclusivamente uno de tres actores ficticios. Este adaptador de demostración no es autenticación y no se utiliza en `server.py`. Comprueba Host y origen de escrituras, y solo escucha en loopback. No habilita CORS.
