# Backlog — issues locales

Estos registros viven en el repositorio; todavía no son issues publicados en GitHub u otra plataforma.

## Completados en esta iteración

- **CR-004 · Coordinación DevSoft multiagente · COMPLETADO en primera ronda.** Análisis, desarrollo, revisión y QA independientes; criterios, cambios y aprobaciones técnicas trazados en `docs/agents/runs/2026-12-05/TRACEABILITY.md`. No completa agentes de IA dentro del producto.
- **CR-015 · Revisión de laboratorios · COMPLETADO.** Leídas las 16 guías completas (112 páginas), fuentes verificadas y mapa en `docs/course/LABORATORIOS.md`. Completa revisión/selección, no la ejecución de todas las prácticas.
- **CR-018 · Fecha contractual · COMPLETADO.** Formato ASCII YYYY-MM-DD con calendario/no futuro; regresiones de dominio/API y revisión/QA independientes. R-01 resuelto.
- **CR-019 · Auditoría de rechazos automáticos · COMPLETADO.** Evento individual por pendiente del mismo reporte, actor responsable, sin evidencia privada; rollback íntegro probado. AN-CA-01…08 y 25 pruebas verificadas en conjunto con CR-018.

- **CR-001 · P0 · Dominio de reportes.** Registrar y consultar objetos perdidos/encontrados con SQLite. Criterios CA-01 y BR-01/02. Evidencia: pruebas de dominio y API.
- **CR-002 · P0 · Reclamación y devolución.** Evidencia privada, revisión por responsable, bloqueo de autoaprobación, transacciones y auditoría. Criterios CA-03/04/05. Evidencia: pruebas incluyendo aprobaciones concurrentes.
- **CR-003 · P0 · Base documental y repositorio.** README, consigna, specs, backlog, roles y log. Git local y rama de trabajo. No incluye repositorio remoto ni PR publicado.

## Próximos — prioridad P0

- **CR-005 · Interfaz web y navegación · PARCIAL.** Implementados catálogo, búsqueda, filtros, detalle, registro, reclamación y bandeja del responsable en demo local. Pendientes coincidencias, fotos, sesiones reales y una revisión completa de accesibilidad y dispositivos.
- **CR-006 · Identidad real y permisos.** Sustituir actores de demostración, sesiones, roles y acceso institucional; impedir asignación de privilegios por el cliente.
- **CR-007 · Fotografías privadas.** Subida, formato/tamaño, referencias, permisos y entrega controlada al análisis multimodal. Criterio CA-07.
- **CR-008 · MCP.** Implementar herramientas reales de consulta de candidatos con permisos, esquemas y pruebas; verificar especificación oficial.
- **CR-009 · IA generativa multiagente del producto.** Seleccionar proveedor, conectar modelo, validar salidas, generar explicaciones y registrar ejecuciones. Criterios CA-08/09/10/11.
- **CR-010 · Revisión independiente · PARCIAL.** Primera revisión independiente y posterior de fechas/auditoría completadas por /root/revision y /root/qa. Falta revisión integral al incorporar IA/MCP/identidad; no se atribuye aceptación humana ni revisión total del producto.

- **CR-020 · Enlaces profundos tras 100 reportes · PENDIENTE.** Hallazgo R-02 del revisor: showDetail busca solo en state.reports y falla silenciosamente si un objeto válido no está en el listado inicial. Resolver consulta individual y estado de error; no se corrigió en la ronda actual.

## Posteriores — prioridad P1

- **CR-011 · Notificaciones.** Avisos de coincidencias y cambios de estado; reintentos y control de duplicados.
- **CR-012 · Reportes vinculados y métricas.** Cerrar pérdida y hallazgo confirmados, calcular indicadores con datos de piloto.
- **CR-013 · CI y despliegue.** Ejecutar pruebas en cada cambio, configurar almacenamiento/secretos y publicar entorno de demo con autenticación real.
- **CR-014 · Remoto, issues y PRs.** Crear remoto en la plataforma elegida, publicar issues y abrir PR revisable. Las ramas locales no cuentan como PR remoto.
- **CR-016 · Presentación.** Hasta 5 diapositivas y 4 minutos, arquitectura original/final, cuatro entregables de la guía, AI Development Log y demo.
- **CR-017 · Evidencia final.** Revisar documentación, pruebas, diagrama actualizado, logs y empaquetado; aclarar diferencia entre fecha de Teams y PDF.

Orden sugerido tras completar la revisión de fuentes y primera ronda: CR-005/006/007 para el flujo web, CR-008/009 para inteligencia y MCP, skill propia según Lab9, después revisión integral, CI, demo y entrega final. CR-020 requiere corrección acotada adicional. No se da por cerrado ningún trabajo pendiente para cumplir solo con el nombre del entregable.
