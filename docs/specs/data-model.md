# Modelo de datos inicial

SQLite: esquema ejecutable en `campus_recupera/service.py`. Las conexiones activan claves foráneas.

- **reports**: id PK, reporter_id, kind, title, description, category, location, event_date, status, created_at.
- **claims**: id PK, report_id FK a reports, claimant_id, evidence privada, status, reviewed_by, created_at.
- **audit**: id PK autoincremental, actor_id, action, entity_id, created_at.

Relaciones: un reporte tiene cero o muchas reclamaciones. Cada reclamación corresponde a un reporte. El actor de una operación genera eventos de auditoría. Los actores provienen de credenciales de desarrollo en el servidor; aún no existe tabla de usuarios.

Restricciones: CHECK para tipos y estados, índice único parcial por reporte para reclamaciones aprobadas/devueltas e índice único parcial por reporte y persona para reclamaciones activas. Las transiciones críticas usan `BEGIN IMMEDIATE` y se confirman o revierten completas.

Evolución prevista: usuarios institucionales, fotografías con referencias privadas, coincidencias y su evidencia no sensible, relación reporte perdido-encontrado, ejecuciones de agentes, versiones de prompts y notificaciones.

## Auditoría individual de cierre — 2026-12-05

La devolución registra object.returned y un claim.rejected_on_return por cada reclamación pendiente rechazada del mismo reporte. El entity_id del segundo es el ID de la reclamación, con actor responsable y fecha, sin evidencia privada. Se confirma en la misma transacción de estados; un fallo revierte toda la operación. No requirió migración del esquema.
