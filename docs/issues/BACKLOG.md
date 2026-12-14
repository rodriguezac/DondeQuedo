# Backlog — seguimiento de DóndeQuedó

Seguimiento detallado local, vinculado a los issues públicos #1–4 y PR #5 de https://github.com/rodriguezac/DondeQuedo.

## Estado actual — 14 de diciembre de 2026

- **Completado:** aplicación pública en Railway Free sin tarjeta, Supabase privado, Gemini limitado a objetos ficticios, correo externo Brevo HTTPS activo y verificado en producción (`external_delivery: true`, [#4](https://github.com/rodriguezac/DondeQuedo/issues/4)), persistencia comprobada tras reinicio, login corregido y PR #8–10 con CI.
- **Evaluación IA completada (#3 y #12):**
  - **Ollama local (`gemma3:4b`) [#3](https://github.com/rodriguezac/DondeQuedo/issues/3):** baseline real `4/6` ([baseline](../evidence/evaluation-2026-12-14-ollama-baseline.json)) → restricción de IDs por `enum` en esquema local + comprobación determinista de conflictos explícitos (`match_consistency.py`) → reevaluación real **`6/6`** ([consistency](../evidence/evaluation-2026-12-14-ollama-consistency.json)), resolviendo E02/E03 sin alterar el corpus ni las expectativas congeladas (`0` falsos positivos, `0` errores, `0` violaciones de seguridad).
  - **Gemini en nube (`gemini-3.5-flash-lite`) [#12](https://github.com/rodriguezac/DondeQuedo/issues/12):** evaluador aislado (`cloud_evaluation.py`) sobre los 6 pares sintéticos congelados con MCP stdio real; **`6/6`** en ambas corridas reales ([corrida 1](../evidence/evaluation-2026-12-14-gemini.json) y [corrida 2](../evidence/evaluation-2026-12-14-gemini-consistency.json)), sin enviar reportes reales ni evidencia privada.
- **Publicados y comprobados:** papelera y Deshacer para avisos propios, contador actualizado y Google/Microsoft ocultos mientras estén inactivos [#11](https://github.com/rodriguezac/DondeQuedo/issues/11); panel responsable [#14](https://github.com/rodriguezac/DondeQuedo/issues/14), foco [#15](https://github.com/rodriguezac/DondeQuedo/issues/15), Reencuentros/lugares/paginación visual [#16](https://github.com/rodriguezac/DondeQuedo/issues/16). Código publicado: c6134be. [Mapa de commits e issues](COMMIT-ISSUE-MAP.md).
- **Ubicaciones y cinco fotos #20:** publicadas en Railway mediante PR #21, integración 0005776; 156 pruebas Python y 37 JavaScript, CI aprobada y formulario público comprobado.
- **Correcciones #17 y #18:** paginación real de reportes/avisos con búsqueda en servidor, permisos y corte temporal; celebración tolerante a JSON inválido. Prueba de navegador local con más de 200 registros ficticios completada; publicación y cierre se registran en [#17](https://github.com/rodriguezac/DondeQuedo/issues/17) y [#18](https://github.com/rodriguezac/DondeQuedo/issues/18).
- **Presentación actualizada:** cinco láminas con nube, fotos de contexto, pruebas y notas. **Pendiente humano:** ensayar, confirmar plazo y entregar en Teams. El issue #2 se eliminó a solicitud de la estudiante; la presentación y el guion se conservan en docs/presentation/.
- **Fuera del alcance actual por decisión de Angélica:** activar Google/Microsoft. La integración permanece disponible en servidor, pero no se ofrece una opción inactiva en la interfaz.

## Cierre documental — 13 de diciembre de 2026

Se contrastó el PDF original aportado por Angélica. Consigna, mapa de laboratorios, API y criterios quedaron actualizados, con specs explícitas de acceptance criteria y ai-log. La presentación mantiene cinco láminas y muestra cuatro entregables además del AI Development Log; preguntas de defensa preparadas. El índice de entrega está en [CONSIGNA.md](../CONSIGNA.md).

Pendiente humano: confirmar el envío inicial, ensayar, defender el proyecto, asistir y realizar la entrega en Teams. La fecha efectiva debe aclararse por la diferencia entre PDF y consulta histórica de Teams. No se garantiza puntuación ni se declara una entrega realizada.

## Actualización 0.4 — 6 de diciembre de 2026

- **CR-021 · Evaluación de IA · COMPLETADA como evaluación técnica inicial.** Seis pares sintéticos, corpus con hashes y esperado previo. Dos corridas reales: 5/6, E02 sigue falso positivo medium y debe mejorarse; no se declara calibración o calidad de piloto.
- **CR-022 · Ciclo de cuenta · IMPLEMENTADO LOCALMENTE.** Verificación/recuperación por token, protección de sesiones, validación de contraseña y confirmación/visibilidad. SMTP preparado; activación y recepción real pendientes de credenciales/remitente.
- **CR-023 · Google/Microsoft · IMPLEMENTADOS, OPCIONES INACTIVAS OCULTAS.** Code/PKCE/state/nonce/JWT y vinculación explícita. Activación opcional fuera del alcance actual; si se retoma, requiere aplicaciones registradas y prueba real. No cuenta como SSO institucional validado.
- **CR-024 · Skill propia · COMPLETADA.** `.agents/skills/dondequedo-review`, referencias, helper probado y validación estructural; uso independiente del revisor registrado en la ronda lifecycle.
- **CR-025 · Contraseña · COMPLETADA.** Mayúscula y número en servidor, 12–128 caracteres, confirmación en creación/reset y botones mostrar/ocultar en web.

## Completados en la iteración anterior

- **CR-004 · Coordinación DevSoft multiagente · COMPLETADO en primera ronda.** Análisis, desarrollo, revisión y QA independientes; criterios, cambios y aprobaciones técnicas trazados en `docs/agents/runs/2026-12-05/TRACEABILITY.md`. No completa agentes de IA dentro del producto.
- **CR-015 · Revisión de laboratorios · COMPLETADO.** Leídas las 16 guías completas (112 páginas), fuentes verificadas y mapa en `docs/course/LABORATORIOS.md`. Completa revisión/selección, no la ejecución de todas las prácticas.
- **CR-018 · Fecha contractual · COMPLETADO.** Formato ASCII YYYY-MM-DD con calendario/no futuro; regresiones de dominio/API y revisión/QA independientes. R-01 resuelto.
- **CR-019 · Auditoría de rechazos automáticos · COMPLETADO.** Evento individual por pendiente del mismo reporte, actor responsable, sin evidencia privada; rollback íntegro probado. AN-CA-01…08 y 25 pruebas verificadas en conjunto con CR-018.

- **CR-001 · P0 · Dominio de reportes.** Registrar y consultar objetos perdidos/encontrados con SQLite. Criterios CA-01 y BR-01/02. Evidencia: pruebas de dominio y API.
- **CR-002 · P0 · Reclamación y devolución.** Evidencia privada, revisión por responsable, bloqueo de autoaprobación, transacciones y auditoría. Criterios CA-03/04/05. Evidencia: pruebas incluyendo aprobaciones concurrentes.
- **CR-003 · P0 · Base documental y repositorio.** README, consigna, specs, backlog, roles y log. Git local y rama de trabajo. Remoto y PR #5 publicados.

## Seguimiento de funcionalidades — prioridad P0

- **CR-005 · Interfaz web y navegación · IMPLEMENTADO LOCALMENTE.** Portada, acceso, catálogo, Mis reportes, fotos, coincidencias con progreso y explicación, reclamación y bandeja del responsable. CUA verificó registro/login/logout, perfil comunidad, subida y resultado real de IA. Móvil de 390px sin desbordamiento. Revisión de accesibilidad completada con alcance y límites en docs/ACCESSIBILITY.md; ampliar dispositivos y tecnologías de asistencia.
- **CR-006 · Identidad real y permisos · IMPLEMENTADO LOCALMENTE.** Cuentas con Argon2id, sesiones persistentes de 12h, logout, CSRF y permisos del servidor. Personal creado únicamente por CLI. Verificación implementada; activación externa de Google/Microsoft/SMTP pendiente.
- **CR-007 · Fotografías privadas · IMPLEMENTADO.** JPEG/PNG/WebP validados, máximo 6MiB/16MP y cinco por reporte abierto; normalización JPEG sin EXIF y almacenamiento fuera de web. Lectura solo con sesión de la comunidad; subida por dueño o responsable. La evidencia de reclamación continúa restringida y no llega al modelo. Criterio CA-07.
- **CR-008 · MCP · IMPLEMENTADO.** SDK oficial v1, transporte stdio real, dos herramientas de solo lectura, actor/fuente fijados por servidor, SQLite mode=ro. Pruebas reales de initialize/list_tools/call_tool.
- **CR-009 · IA generativa multiagente del producto · IMPLEMENTADO Y SMOKE LIVE COMPLETADO.** Ollama local y modelo con visión; analista de atributos y comparador en pipeline fijo. Esquemas estrictos, candidatos autorizados, razones/diferencias, persistencia de ejecuciones y estados. No es un bucle autónomo. Las pruebas automatizadas simulan el modelo; dos ejecuciones reales del mismo caso positivo sintético, incluida la web, completaron la coincidencia esperada; evidencias separadas en docs/evidence. Evaluación inicial de seis casos sintéticos completada; ampliar fotografías naturales. Criterios CA-08/09/10/11.
- **CR-010 · Revisión independiente · COMPLETADA PARA ESTA INTEGRACIÓN LOCAL.** Revisión backend independiente, dos hallazgos corregidos, QA de 62 casos y comprobaciones posteriores al prompt/JS. Informes en auth-photos-ai. No equivale a aceptación humana, auditoría completa de seguridad o certificación de producción.

- **CR-020 · Enlaces profundos tras 100 reportes · CORREGIDO.** showDetail consulta GET /api/reports/{id}, sin depender de state.reports, y muestra errores. La nueva API prueba consulta individual autenticada. El detalle sigue siendo independiente del catálogo; #17 añade ahora páginas del servidor más allá de cien, con total y filtros.

## Posteriores — prioridad P1

- **CR-011 · Notificaciones · BANDEJA INTERNA COMPLETADA.** Coincidencias y reclamaciones, aislamiento por destinatario, lectura y eventos idempotentes. Papelera reversible y permisos por destinatario añadidos en #11. Reintentos duraderos y correo de coincidencias están implementados; recepción externa Brevo verificada el 14 de diciembre; ver evidencia brevo-live-verification-2026-12-14.json.
- **CR-012 · Reportes vinculados y métricas · IMPLEMENTADO.** Personal vincula pérdida del reclamante aprobado con hallazgo; cierre de ambos, auditoría/avisos atómicos y métricas distinguiendo pares/entregas sin vínculo. Falta recopilar datos de un piloto real.
- **CR-013 · CI y despliegue · COMPLETADO EN NUBE.** GitHub Actions con pruebas y build/smoke; Railway Free público y Supabase privado verificados, incluida persistencia después de reiniciar. Evidencia en docs/evidence/railway-public-verification-2026-12-14.json. Brevo HTTPS activo y verificado.
- **CR-014 · Remoto, issues y PRs · COMPLETADO.** Repositorio público rodriguezac/DondeQuedo, cuatro issues y PR #5 real con CI.
- **CR-016 · Presentación · PREPARADA.** Cinco diapositivas editables, arquitectura original/final, cuatro evidencias y guion de 3:40 con demo aislada e IA real persistida. Ensayo personal y exposición pendientes de la estudiante.
- **CR-017 · Evidencia final · PREPARADA.** Diagrama final PNG/SVG/draw.io, documentación, trazabilidad, capturas y tests; entrega al profesor y confirmación de fecha pendientes de la estudiante.

Próximo paso humano: ensayar presentación y preguntas, confirmar plazo y realizar la entrega. Brevo, reevaluaciones y actualización de las cinco láminas ya tienen evidencia. No se da por cerrado ningún trabajo pendiente para cumplir solo con el nombre del entregable.
