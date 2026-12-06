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

## Seguimiento de funcionalidades — prioridad P0

- **CR-005 · Interfaz web y navegación · IMPLEMENTADO LOCALMENTE.** Portada, acceso, catálogo, Mis reportes, fotos, coincidencias con progreso y explicación, reclamación y bandeja del responsable. CUA verificó registro/login/logout, perfil comunidad, subida y resultado real de IA. Móvil de 390px sin desbordamiento. Pendiente auditoría completa de accesibilidad y más dispositivos.
- **CR-006 · Identidad real y permisos · IMPLEMENTADO LOCALMENTE.** Cuentas con Argon2id, sesiones persistentes de 12h, logout, CSRF y permisos del servidor. Personal creado únicamente por CLI. No se ha conectado SSO institucional, SMTP ni verificación de correo; esa ampliación sigue pendiente.
- **CR-007 · Fotografías privadas · IMPLEMENTADO.** JPEG/PNG/WebP validados, máximo 6MiB/16MP y tres por reporte abierto; normalización JPEG sin EXIF y almacenamiento fuera de web. Lectura solo con sesión de la comunidad; subida por dueño o responsable. La evidencia de reclamación continúa restringida y no llega al modelo. Criterio CA-07.
- **CR-008 · MCP · IMPLEMENTADO.** SDK oficial v1, transporte stdio real, dos herramientas de solo lectura, actor/fuente fijados por servidor, SQLite mode=ro. Pruebas reales de initialize/list_tools/call_tool.
- **CR-009 · IA generativa multiagente del producto · IMPLEMENTADO Y SMOKE LIVE COMPLETADO.** Ollama local y modelo con visión; analista de atributos y comparador en pipeline fijo. Esquemas estrictos, candidatos autorizados, razones/diferencias, persistencia de ejecuciones y estados. No es un bucle autónomo. Las pruebas automatizadas simulan el modelo; dos ejecuciones reales del mismo caso positivo sintético, incluida la web, completaron la coincidencia esperada; evidencias separadas en docs/evidence. Pendiente evaluación con casos etiquetados. Criterios CA-08/09/10/11.
- **CR-010 · Revisión independiente · COMPLETADA PARA ESTA INTEGRACIÓN LOCAL.** Revisión backend independiente, dos hallazgos corregidos, QA de 62 casos y comprobaciones posteriores al prompt/JS. Informes en auth-photos-ai. No equivale a aceptación humana, auditoría completa de seguridad o certificación de producción.

- **CR-020 · Enlaces profundos tras 100 reportes · CORREGIDO.** showDetail consulta GET /api/reports/{id}, sin depender de state.reports, y muestra errores. La nueva API prueba consulta individual autenticada. El catálogo conserva su límite de cien; no se introduce paginación todavía.

## Posteriores — prioridad P1

- **CR-011 · Notificaciones.** Avisos de coincidencias y cambios de estado; reintentos y control de duplicados.
- **CR-012 · Reportes vinculados y métricas.** Cerrar pérdida y hallazgo confirmados, calcular indicadores con datos de piloto.
- **CR-013 · CI y despliegue.** Ejecutar pruebas en cada cambio, configurar almacenamiento/secretos y publicar entorno de demo con autenticación real.
- **CR-014 · Remoto, issues y PRs.** Crear remoto en la plataforma elegida, publicar issues y abrir PR revisable. Las ramas locales no cuentan como PR remoto.
- **CR-016 · Presentación.** Hasta 5 diapositivas y 4 minutos, arquitectura original/final, cuatro entregables de la guía, AI Development Log y demo.
- **CR-017 · Evidencia final.** Revisar documentación, pruebas, diagrama actualizado, logs y empaquetado; aclarar diferencia entre fecha de Teams y PDF.

Próximo orden: evaluación de coincidencias con casos etiquetados y accesibilidad, skill propia según Lab9, avisos, CI, despliegue y entrega final. No se da por cerrado ningún trabajo pendiente para cumplir solo con el nombre del entregable.
