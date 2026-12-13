# Conceptos de los 16 laboratorios aplicados a DóndeQuedó

**Estado revisado:** 13 de diciembre de 2026. Se leyeron 16 guías, 112 páginas, con [fuentes y hashes](SOURCES.md), [manifiesto](sources-manifest.json) y [notas de lectura](notes/). Este mapa reemplaza los estados iniciales del 5 de diciembre, que quedaron superados por las integraciones posteriores.

El PDF final pide todos o la mayoría de los conceptos y permite modalidad local o nube y cualquier lenguaje/modelo. Se justifica la transferencia de conceptos al proyecto; no se afirma haber repetido literalmente las 16 prácticas ni usado todas sus herramientas.

## Lab 1 — Autocompletado generado por IA

[Guía, pp. 1–6](sources/lab01.pdf). **Aplicación parcial del concepto:** contexto claro, revisión de cambios y validación de código generado mediante pruebas. Evidencia: tests e informes de revisión en `docs/agents/runs/`. **Límite:** no se conservó una sesión de autocompletado inline aceptado/rechazado con Tab; no se acredita esa modalidad literal.

## Lab 2 — Desarrollo asistido por chat

[Guía, pp. 1–5](sources/lab02.pdf). **Conceptos aplicados:** requisitos por etapas, restricciones, depuración y feedback humano. Los pedidos de Angélica originaron nombre, portada, perfiles, cuentas y mejoras de navegación. Evidencia: [participación humana](../PARTICIPACION-HUMANA.md) y [AI Development Log](../AI-DEVELOPMENT-LOG.md). **Límite:** se trabajó con Codex Desktop y herramientas, no se acredita copiar manualmente desde un chat web como en el ejercicio.

## Lab 3 — Editor con IA

[Guía, pp. 1–7](sources/lab03.pdf). **Conceptos aplicados parcialmente:** contexto de workspace, tareas acotadas por archivos, inspección de diff y control de alcance. Evidencia: contratos de [roles](../agents/ROLES.md), commits y revisiones. No se afirma una sesión específica en Cursor u otro editor distinta del entorno utilizado.

## Lab 4 — Web Builder

[Guía, pp. 1–6](sources/lab04.pdf). **Conceptos transferidos:** usuarios/flujos, prototipo web, iteración visual mediante referencias de Angélica y revisión responsive. Evidencia: HTML/CSS/JS de `web/`, log y [accesibilidad](../ACCESSIBILITY.md). **Herramientas omitidas:** Bolt/Lovable/Replit; se mantuvo una aplicación propia para controlar backend, privacidad y permisos. No se registra como ejecución literal de un Web Builder.

## Lab 5 — IA local y offline

[Guía, pp. 1–6](sources/lab05.pdf). **IA local implementada:** Ollama y Gemma3:4b con visión, texto/fotografías y resultados persistidos. Evidencia: `../evidence/multimodal-live.json`, `multimodal-ui-live.json` y las dos evaluaciones reales. **Pendiente específico:** prueba formal con conectividad desconectada. Ejecutar en loopback no se presenta como evidencia de esa prueba offline.

## Lab 6 — RAG y embeddings

[Guía, pp. 1–9](sources/lab06.pdf). **Recuperación de candidatos autorizados implementada mediante MCP/SQL; embeddings y RAG semántico no implementados.** Para el prototipo se limitan candidatos por tipo opuesto y se priorizan categoría/fecha; el modelo compara sus atributos. Se conserva esta decisión por alcance y explicabilidad. Ampliar recuperación semántica requiere evaluar recall y escala; SQL no se denomina RAG ni se cuenta como embeddings.

## Lab 7 — MCP

[Guía, pp. 1–6](sources/lab07.pdf). **Implementado:** servidor/cliente stdio real con SDK oficial, dos herramientas de consulta, esquemas, actor/fuente fijados por servidor y conexión SQLite de solo lectura. Evidencia: `campus_recupera/mcp_server.py`, `matching.py` y `tests/test_mcp.py` (initialize, list_tools y call_tool reales). Se usó cliente de pruebas, no se acredita una sesión del Inspector ni recursos/prompts MCP no implementados.

## Lab 8 — Agentes y agent loop

[Guía, pp. 1–8](sources/lab08.pdf). **Aplicado al proceso:** agentes independientes de análisis, desarrollo, revisión y QA con traspasos y pruebas. **Producto:** dos roles generativos en pipeline fijo con herramientas autorizadas, esquemas y límites de tiempo/contexto/candidatos. Evidencia: [roles de producto](../agents/PRODUCT-AGENTS.md) y [trazabilidad](../agents/runs/2026-12-05/TRACEABILITY.md). No se describe el pipeline como un bucle autónomo decidido por el LLM.

## Lab 9 — Skills reutilizables

[Guía, pp. 1–9](sources/lab09.pdf). **Implementado:** `.agents/skills/dondequedo-review` con SKILL.md, referencias y verificador portable. El revisor independiente utilizó la skill y registró sus resultados en `../agents/runs/2026-12-06/lifecycle/review.md` y `final-delivery/review.md`. Existe implementación propia, además de Markdown de documentación.

## Lab 10 — CLI Agent

[Guía, pp. 1–6](sources/lab10.pdf). **Conceptos transferidos:** lectura del repositorio, comandos acotados, baseline, diffs, validación e integración por commits. Evidencia: rondas y comandos documentados en el log. **Modalidad parcial:** Codex Desktop utilizó terminal; no se afirma una ejecución separada del CLI Agent ni aprobaciones manuales de comandos que no constan.

## Lab 11 — Prompt injection

[Guía, pp. 1–7](sources/lab11.pdf). **Controles implementados:** tratar texto/imágenes como datos, herramientas de solo lectura, candidatos autorizados y validación de IDs, acciones y JSON. La entrega queda fuera del modelo. Evidencia: `test_invented_ids_duplicate_ids_extra_actions_and_malformed_json_are_blocked` en `tests/test_matching.py` y permisos MCP. **Pendiente:** batería adversarial real con el LLM; estos controles no prueban inmunidad a toda inyección.

## Lab 12 — Agente cloud

[Guía, pp. 1–6](sources/lab12.pdf). **No ejecutado en esa modalidad.** Los agentes del proceso trabajaron en el entorno del proyecto. GitHub Actions sí ejecuta CI remoto, pero CI no es un agente cloud. Se eligió ejecución local y coordinación separada sin añadir otra plataforma antes de la entrega. Remoto, issues y PR existen como evidencias de colaboración.

## Lab 13 — Spec-Driven Development

[Guía, pp. 1–8](sources/lab13.pdf). **Aplicado:** requisitos y criterios, tareas acotadas, implementación, pruebas, revisión y QA. Evidencia: [specs](../specs/), [criterios](../specs/acceptance-criteria.md) y trazabilidad AN-CA-01…08 de la primera ronda. No se afirma TDD rojo/verde sin corrida roja conservada ni aceptación final del profesor.

## Lab 14 — Flujos con IA en n8n

[Guía, pp. 1–6](sources/lab14.pdf). **Conceptos transferidos parcialmente:** secuencia de extracción/comparación, validación estructurada y transiciones deterministas. **n8n no implementado:** se eligió el coordinador Python para conservar permisos y transacciones en un mismo backend. Notificaciones internas implementadas; correo externo y reintentos duraderos siguen pendientes. Una cadena de funciones no se registra como workflow n8n.

## Lab 15 — Decisiones tipadas y comparación con LLM

[Guía, pp. 1–8](sources/lab15.pdf). **Alternativa LLM aplicada:** JSON estricto, niveles low/medium/high, diferencias, ausencia de candidato y validación fuera del modelo. Dos corridas reales con corpus congelado de seis pares obtuvieron 5/6; E02 se conserva como falso positivo. Evidencia: [evaluación v2](../evidence/evaluation-2026-12-06-v2.json). **JEV no utilizado** y niveles sin calibración probabilística; no se dice que la similitud demuestre propiedad.

## Lab 16 — Multiagentes, PR, CI y MCP

[Guía, pp. 1–9](sources/lab16.pdf). **Aplicado:** roles separados, ramas, issues, [PR #5](https://github.com/rodriguezac/DondeQuedo/pull/5), MCP, revisión y workflow GitHub Actions. CI ejecuta pruebas y construye/comprueba Docker. Existe despliegue local persistente. Evidencia: `.github/workflows/ci.yml`, `deploy/DEPLOYMENT.md` e [integración](../agents/runs/2026-12-06/final-delivery/INTEGRATION.md). Hosting público y artefacto de release descargable no se presuponen completados por el build de CI.

## Justificación de selección para la exposición

DóndeQuedó combina requisitos y feedback humanos, contexto del repositorio, specs y criterios, agentes con roles, IA multimodal local, MCP, skill propia, salidas estructuradas, controles deterministas, revisión independiente, pruebas, Git/PR y CI/despliegue local. Esa selección cubre conceptos del ciclo de desarrollo que la guía solicita defender.

Se omiten por alcance embeddings/RAG semántico, agente cloud y n8n; las modalidades de autocompletado, chat web, editor, Web Builder y CLI no se equiparan a las herramientas efectivamente usadas. No se inventa un porcentaje de laboratorios completados a partir de conceptos compartidos. Angélica debe poder explicar estas decisiones y sus alternativas ante el profesor.
