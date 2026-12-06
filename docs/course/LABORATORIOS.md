# Los 16 laboratorios y su aplicación a DóndeQuedó

**Fecha:** 5 de diciembre de 2026. **Curso:** DSAIA-1GS242-II2026, Prof. Regis Rivera.

Se revisaron las dieciséis guías completas, 112 páginas en total. El [catálogo de fuentes](SOURCES.md), el [manifiesto](sources-manifest.json) y las [notas de lectura](notes/) permiten contrastar el contenido. Esta revisión completa el estudio y la selección de conceptos; **no afirma que las dieciséis prácticas estén ejecutadas dentro del proyecto**.

La guía final permite tema, lenguaje y modalidad local/nube/híbrida. Los ejercicios enseñan modalidades distintas; sus restricciones específicas no se trasladan todas literalmente a una aplicación web. No se sustituirán los requisitos del producto por el gestor de tareas o los documentos ficticios de sus ejemplos.

## Cómo leer los estados

- **Aplicado en una tarea concreta:** existe evidencia de la ejecución identificada; no implica completar toda la práctica.
- **Parcial:** hay conceptos transferidos al proceso o código, pero faltan partes o la modalidad exacta de la guía.
- **Pendiente/propuesto:** está diseñado o recomendado, sin implementación observada.
- **Selección por justificar:** herramienta/modalidad que se evaluará antes de incorporarla; no se añade solo para acumular nombres.

## Lab 1 — Autocompletado generado por IA en IDE

**Fuente:** [guía, pp. 1–6](sources/lab01.pdf). Enseña aceptar/rechazar sugerencias inline con criterio, aportar contexto mediante nombres/docstrings, probar casos normales y límites y registrar decisiones. El ejercicio excluye chat y agentes para aislar la modalidad.

**Aplicación:** conservar pruebas unitarias y decisiones sobre cambios generados, revisando cada sugerencia antes de incorporarla. **Estado parcial del principio de validación; modalidad de autocompletado no ejecutada en esta ronda.** Los 25 tests y los informes de revisión son evidencia de verificación, no de haber aceptado sugerencias con Tab. No se atribuyen a la estudiante rechazos o revisiones manuales que no constan.

## Lab 2 — Desarrollo asistido por chat web

**Fuente:** [guía, pp. 1–5](sources/lab02.pdf). Construcción por etapas, contexto y restricciones explícitas, explicación antes de aceptar, depuración con caso reproducible, separación de lógica e interfaz y regresiones. La práctica usa chat en navegador y transferencia manual al editor, sin agentes.

**Aplicación:** los pedidos sucesivos de tema, backend, demo web, nombre, portada y perfiles están trazados en el AI Development Log. El dominio está separado de HTTP/UI y dispone de pruebas. **Principios aplicados; modalidad literal de copiar desde chat web no demostrada:** esta tarea usa agentes en Codex Desktop con herramientas. No se presenta este proceso como si la estudiante hubiera pegado y ejecutado manualmente cada archivo.

## Lab 3 — Editor con IA

**Fuente:** [guía, pp. 1–7](sources/lab03.pdf); detalle en [nota 3–5](notes/conceptos-03-05.md). Contexto del workspace, selección de archivos, cambios limitados, diff, validación y control de alcance con un editor asistido por IA.

**Aplicación:** asignaciones por archivos, mejora acotada, inspección de diff y pruebas independientes. **Parcial:** esta evidencia no demuestra una sesión específica de Cursor/otro editor ni aprobación manual de cada cambio. El producto ya construido se mantiene; no es necesario reescribirlo para reproducir el ejemplo.

## Lab 4 — Web Builder

**Fuente:** [guía, pp. 1–6](sources/lab04.pdf); ruta principal Bolt.new, alternativas Lovable/Replit; publicación opcional según p. 6.

**Aplicación:** especificar usuarios y flujos, construir una versión web, iterar a partir de feedback y verificar responsive. La portada y los tres perfiles surgieron de solicitudes reales de la estudiante; los registros 004 y 005 y los archivos HTML/CSS/JS muestran los cambios. **Conceptos parcialmente aplicados; no se ha ejecutado una sesión de Bolt/Lovable/Replit.** Sites se usó como procedimiento local, no como un despliegue ni como prueba de esas plataformas.

## Lab 5 — IA local y offline

**Fuente:** [guía, pp. 1–6](sources/lab05.pdf). Inferencia local con Ollama, modelo/cliente local, contexto, evaluación de salida y comprobación del comportamiento sin conectividad.

**Aplicación propuesta:** evaluar un modelo local si los recursos y requisitos multimodales lo permiten. **Pendiente; modalidad por justificar.** Python, SQLite y la demo en 127.0.0.1:8765 son ejecución local de la aplicación, no evidencia de un LLM local ni de una prueba offline. No se declara instalado o usado Ollama.

## Lab 6 — RAG y embeddings

**Fuente:** [guía, pp. 1–9](sources/lab06.pdf); recuperación Top-k pp. 4–5, respuesta con fuentes/abstención pp. 6–8.

**Aplicación propuesta:** recuperar reportes candidatos por descripción/atributos, aportar únicamente candidatos autorizados y registrar sus IDs en la explicación. Para reportes cortos puede bastar una unidad por reporte; reservar chunking para documentos largos. **Pendiente:** los filtros SQL actuales no son RAG ni búsqueda semántica. Faltan embeddings reales, evaluación de recuperación, explicación sustentada y caso sin evidencia.

## Lab 7 — Servidor MCP e Inspector

**Fuente:** [guía, pp. 1–6](sources/lab07.pdf); notas en [lectura 7–9](notes/conceptos-07-09.md). Servidor/cliente MCP, tools, resources, prompts, esquemas y comprobación mediante cliente/Inspector.

**Aplicación propuesta:** herramientas de solo lectura para candidatos y detalles autorizados, sin evidencia privada ni operaciones de aprobación/devolución. **Pendiente:** la API HTTP existente no constituye MCP. Se requiere ejecutar una conexión real, demostrar descubrimiento/llamada y validar permisos y errores.

## Lab 8 — Agentes de IA y agent loop

**Fuente:** [guía, pp. 1–8](sources/lab08.pdf); decisión-herramienta-observación pp. 4–6, límites y verificaciones pp. 7–8.

**Aplicación:** agentes separados han inspeccionado código, implementado, revisado y ejecutado pruebas; existen informes por rol en la ronda del 5 de diciembre. **Parcial en el proceso DevSoft.** Todavía no hay un agent loop propio con LLM dentro del producto. Al implementarlo: permitir consultas autorizadas, incorporar observaciones y limitar herramientas, iteraciones y tiempo; no sustituirlo por una llamada fija y denominarla agente autónomo.

## Lab 9 — Skills reutilizables

**Fuente:** [guía, pp. 1–9](sources/lab09.pdf); estructura/frontmatter pp. 2–3, pruebas de activación y portabilidad pp. 5–9.

**Aplicación propuesta:** empaquetar una skill de revisión del proyecto con `SKILL.md`, checklist de permisos/fechas/transacciones, plantilla y comprobación determinista; probar activación pertinente y no activación, y reutilizarla. **Pendiente como artefacto propio:** ROLES.md, prompts e informes no equivalen por sí solos a una skill portable. Consultar skills instaladas del entorno tampoco demuestra que hayamos creado y validado una propia.

## Lab 10 — CLI Agent

**Fuente:** [guía, pp. 1–6](sources/lab10.pdf). Baseline, tarea acotada, lectura del repo, supervisión de comandos, revisión del diff, validación y decisión humana. La práctica distingue la modalidad CLI y su control de aprobaciones.

**Aplicación:** ronda delimitada de fechas/auditoría, baseline de 21 pruebas, entrega de desarrollo y validación separada de revisión/QA con 25 pruebas. **Parcial en modalidad:** es trabajo en Codex Desktop con terminal, no una sesión del CLI documentada. No se inventan aprobaciones/rechazos de comandos ni un commit manual de la estudiante. La autorización humana existente permite esta tarea; sus decisiones de producto se distinguen de las decisiones técnicas del coordinador.

## Lab 11 — Prompt Injection

**Fuente:** [guía, pp. 1–7](sources/lab11.pdf); defensas, esquemas y allowlists pp. 3–6.

**Aplicación:** permisos y transiciones sensibles permanecen en código determinista, fuera de una futura decisión del modelo. **Parcial en controles de arquitectura; experimento con LLM pendiente.** Descripciones, texto de fotografías y candidatos recuperados deberán tratarse como datos no confiables. Faltan pruebas benignas directa/indirecta, ID inventado y acción no autorizada sobre una integración real de IA.

## Lab 12 — Agente cloud

**Fuente:** [guía, pp. 1–6](sources/lab12.pdf). Delegación asíncrona en entorno remoto, issue preciso, rama/PR, revisión, corrección y validación local.

**Aplicación:** los encargos de esta ronda están separados y tienen criterios, archivos y evidencias. **Patrón parcialmente aplicado; cloud pendiente/por justificar.** Los subagentes locales no prueban ejecución remota. No hay remoto Git ni PR/check cloud observado. Se evaluará una tarea remota concreta si aporta al proyecto; no es necesario migrar toda la aplicación para incorporar este concepto.

## Lab 13 — Spec-Driven Development

**Fuente:** [guía, pp. 1–8](sources/lab13.pdf); criterios y trazabilidad pp. 3–4; especificación de formato de fecha estricto en p. 3.

**Aplicado a la tarea acotada de esta ronda:** análisis AN-CA-01…08 → encargo de desarrollo → implementación/pruebas → revisión → QA. La [trazabilidad de la ronda](../agents/runs/2026-12-05/TRACEABILITY.md) identifica tests y resultados. **Parcial para el proyecto completo:** faltan constitución y control de cambios integral, cobertura de todos los requisitos y aceptación humana final. No se afirma TDD rojo/verde porque no se conservó una ejecución roja previa de esos tests.

## Lab 14 — Flujos con IA en n8n

**Fuente:** [guía, pp. 1–6](sources/lab14.pdf); parser estructurado p. 3, Switch determinista p. 4, ambigüedad/inyección p. 5.

**Aplicación propuesta:** nuevo reporte → interpretación estructurada → validación → búsqueda/revisión → aviso. **Principio parcialmente presente en reglas deterministas; n8n no implementado y por justificar.** Decidir si aporta frente al coordinador Python; un endpoint HTTP o una cadena de funciones no se registrarán como workflow n8n. Notificaciones reales siguen pendientes.

## Lab 15 — Decisiones tipadas con JEV y comparación con LLM

**Fuente:** [guía, pp. 1–8](sources/lab15.pdf); `choice/score/noul` p. 1, umbrales/evaluación pp. 4–6, alternativa LLM y diseño híbrido pp. 6–8.

**Aplicación propuesta:** salida validada «sin candidato / información insuficiente / candidato para revisión», con política explícita y pruebas etiquetadas. La entrega conserva revisión humana. **Pendiente como integración/evaluación de modelos.** La guía admite justificar ruta local alternativa; JEV no está ejecutado. Ni similitud coseno ni un número generado por LLM se presentarán como probabilidad calibrada de propiedad sin evaluación.

## Lab 16 — Multiagentes, planificación, PR, CI/CD y MCP

**Fuente:** [guía, pp. 1–9](sources/lab16.pdf); MCP pp. 3–4, roles y traspasos pp. 4–6, CI/artefacto pp. 6–8. El ejercicio distingue artefacto de entrega y despliegue externo.

**Aplicado a la colaboración de esta ronda:** análisis, desarrollo, revisión y QA son agentes independientes con informes, criterios y pruebas. Se conservó el baseline, la corrección y su revisión posterior. **Parcial para el conjunto del laboratorio:** MCP propio, PR remoto, GitHub Actions/checks y artefacto posmerge siguen pendientes. No se declaran ejecutados por tener esta ronda local. La guía final admite PR o equivalente, pero esta ronda local no inventa un PR de GitHub ni un merge.

## Selección propuesta para el proyecto final

Priorizar: instrucciones y alcance claros; validación de sugerencias con pruebas; iteración web con feedback; SDD; agents/tool calling; MCP; skill propia; recuperación de candidatos con fuentes; defensas ante Prompt Injection; salidas estructuradas e incertidumbre; revisión multiagente; CI y artefacto de entrega. Son conceptos transferibles a DóndeQuedó.

Evaluar antes de añadir: Ollama offline, modalidad cloud y n8n. Si se omite alguna herramienta específica, documentar la razón y la alternativa que conserva el concepto útil, sin afirmar ejecución literal. No se promete «los 16 laboratorios completos» a partir de esta selección.

## Resultado de esta revisión

- Revisión de fuentes y selección de conceptos: completada para las dieciséis guías.
- Primera ronda de agentes DevSoft independientes: ejecutada, con dos mejoras de dominio verificadas.
- Integración de IA generativa/MCP y resto de pendientes del producto: no se da por realizada en esta tarea.

## Actualización de aplicación — 6 de diciembre de 2026, versión 0.4

La skill propia del Lab9 ya existe en `.agents/skills/dondequedo-review`, con recursos portables, helper probado y uso real por revisión independiente. La evaluación de IA añade corpus sintético y dos corridas reales con expectativas congeladas, sin ocultar E02 fallido. Evidencias y aportes concretos en AI Development Log registro008 e informe de ronda lifecycle. Las filas anteriores conservan la lectura/selección original; esta ampliación no significa que se ejecutaron todos los laboratorios.
