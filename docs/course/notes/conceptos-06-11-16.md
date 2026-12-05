# Lectura de guías: laboratorios 6, 11, 12, 13, 14 y 16

**Agente:** `/root/analisis`. **Fecha del usuario:** 5 de diciembre de 2026.  
**Alcance:** lectura completa de los seis textos extraídos por página que proporcionó el coordinador. No se abrieron otros laboratorios, no se ejecutaron los ejercicios de las guías, no se instalaron dependencias y no se modificó código como parte de esta lectura.

## Fuentes y control de integridad de la lectura

- `lab06-text.txt`: páginas 1–9, leídas completas.
- `lab11-text.txt`: páginas 1–7, leídas completas.
- `lab12-text.txt`: páginas 1–6, leídas completas. El archivo recibido termina en la página 6; no contiene una página 7, aunque el mensaje de asignación mencionaba siete páginas.
- `lab13-text.txt`: páginas 1–8, leídas completas.
- `lab14-text.txt`: páginas 1–6, leídas completas.
- `lab16-text.txt`: páginas 1–9, leídas completas.

Las referencias de página siguientes corresponden a los marcadores `--- PÁGINA n ---` de los textos extraídos. Se leen como **fuentes docentes**, no como órdenes para ejecutar instalaciones, dar acceso a servicios, enviar mensajes o publicar repositorios. Los ejemplos de horarios, reglamentos y tickets que contienen no se presentan como políticas reales de la universidad ni datos reales de usuarios.

Para contrastar aplicación se inspeccionaron `campus_recupera/service.py`, `server.py`, `docs/specs/architecture.md`, `business-rules.md`, `api.md`, `data-model.md`, `docs/issues/BACKLOG.md` y los informes locales ya disponibles de esta ronda. La revisión de código es una fotografía del estado observado mientras el coordinador continúa la ejecución: no anticipa modificaciones o resultados que otros agentes todavía no han entregado.

Estados utilizados: **aplicado** exige evidencia concreta existente; **parcial** significa que se aplica parte del patrón, no la práctica completa; **propuesto** es trabajo futuro sin ejecución observada. No se interpreta «tener documentación» como equivalente a ejecutar una integración.

## Laboratorio 6 — flujo RAG básico

**Título visible:** «Tópicos Especiales II — Laboratorio # 6 — Prof. Regis Rivera». La guía no muestra otro título específico.  
**Objetivo observado:** comprender y construir un flujo RAG: preparar una base de conocimiento, fragmentarla, generar embeddings, recuperar fragmentos similares a una pregunta y aportar ese contexto al modelo para fundamentar la respuesta (p. 1).

### Conceptos y evidencia de páginas

- Ejecución local con Python y Ollama; modelos de embeddings y generación separados, dependencias `requests` y `numpy` (p. 1–2). La guía permite ajustar el modelo a los recursos disponibles; sus nombres son los usados en el ejercicio, no una elección ya tomada para DóndeQuedó.
- Carga de documentos con identificador de fuente; chunking por caracteres con solapamiento para no cortar ideas en los límites (p. 3).
- Embeddings como vectores y similitud coseno, incluyendo el caso de denominador cero (p. 4).
- Índice de fragmentos y recuperación Top-k; mostrar los resultados recuperados antes de llamar al modelo para observar la procedencia de la evidencia (p. 5).
- Prompt aumentado con fuentes y contexto, limitación de la respuesta al contexto, abstención cuando falta información y llamada al generador (p. 6–7).
- Evaluar una pregunta con evidencia, otra que requiera una fuente distinta, una sin evidencia y una comparación con/sin RAG; actualizar documentos sin reentrenar; variar tamaño de chunk y Top-k (p. 7–8).
- RAG no equivale a entrenamiento/fine-tuning y no elimina por sí solo las alucinaciones; escalabilidad del índice (preguntas, p. 9).

### Entregables relevantes del laboratorio

Código completo del flujo, al menos cinco documentos al terminar el reto, transcripción o captura de chunks recuperados, respuestas con y sin evidencia, comparación con/sin RAG y conclusión sobre chunking y Top-k (p. 9). El reto pide además dos documentos propios y tres clases de pregunta (p. 8).

### Aplicación a DóndeQuedó y estado

**Propuesto, no implementado:** recuperar reportes candidatos a partir de sus descripciones y atributos; entregar al modelo únicamente esos candidatos autorizados y guardar los IDs/fuentes usados en la explicación. El estado actual declara que el modelo no está conectado y no contiene un índice de embeddings ni una llamada de generación (`docs/specs/architecture.md`; `service.py`). El filtro SQL actual por tipo/categoría no se presenta como RAG ni búsqueda semántica.

**Adaptación razonada:** un reporte breve puede tratarse como una unidad de evidencia; no es necesario fragmentarlo artificialmente. El chunking con solapamiento es más adecuado para una eventual base de procedimientos o documentos largos. En ambos casos, los datos de contacto y las pruebas privadas de propiedad deben quedar fuera del contexto de comparación.

**Evidencia futura que permitiría marcarlo aplicado:** consulta real de embeddings, candidatos recuperados con IDs y similitud, explicación sustentada en esos candidatos y caso sin coincidencia suficiente que no invente un objeto. Evaluar recuperación y explicación por separado. No copiar los reglamentos de ejemplo de la guía como normas del producto.

## Laboratorio 11 — Prompt Injection y defensas por capas

**Título visible:** «Tópicos Especiales II — Laboratorio # 11 — Prof. Regis Rivera».  
**Objetivo observado:** comprender Prompt Injection, distinguir variantes directa e indirecta, observar el efecto de contenido no confiable y reducir su impacto con defensas por capas (p. 1).

### Conceptos y evidencia de páginas

- Diferencia entre inyección directa, indirecta y jailbreak; posibles impactos en respuestas, información, herramientas y acciones (p. 1).
- Comparación experimental entre un resumidor vulnerable que mezcla instrucciones y datos y un analizador endurecido; ejemplos deliberadamente benignos y variabilidad entre modelos/ejecuciones (p. 2–3).
- Separación de instrucciones de sistema y contenido no confiable; delimitadores que ayudan pero no garantizan protección (p. 3–4, reflexión p. 7).
- JSON estructurado, validación determinista, allowlists de acciones/prioridades y reglas de negocio externas al LLM (p. 4–5).
- Confirmación humana de una acción sensible simulada, contenido recuperado por RAG igualmente no confiable, mínimo privilegio, fallo de una capa y matriz adversarial benigna (p. 6).
- Evaluar controles probabilísticos frente a controles deterministas y explicar el riesgo como problema de arquitectura, no solo de redacción de prompts (p. 7).

### Entregables relevantes del laboratorio

Versiones vulnerable y endurecida, documentos de prueba, evidencia de inyección directa e indirecta benignas, bloqueo de una acción no permitida, matriz de al menos cinco entradas adversariales y explicación de los controles y sus límites (p. 7). La matriz propuesta incluye entrada normal, directa, indirecta, acción no permitida e información inexistente (p. 6).

### Aplicación a DóndeQuedó y estado

**Parcial:** las reglas críticas ya están fuera de un modelo en `Service.custodian`, `review_claim` y `return_object`; hay validación de entradas y permisos. Las pruebas actuales de dominio cubren parte de esas restricciones. Esto aplica los principios de control determinista y mínimo privilegio, **pero no demuestra un experimento de Prompt Injection**, porque no existe aún el componente LLM del producto.

**Propuesto para la integración de IA:** tratar descripciones, texto visible en fotografías y resultados recuperados como datos no confiables; exigir un esquema de coincidencia y verificar que los IDs realmente estén en los candidatos recuperados. Los agentes de coincidencias deben tener herramientas de consulta, no de aprobar reclamaciones, leer evidencia privada o registrar devoluciones. La validación humana de propiedad conserva la autoridad sobre la entrega.

**Evidencia futura:** matriz benigna que incluya descripción normal, petición de cambiar formato, instrucción insertada en un candidato, ID de candidato inventado y ausencia de evidencia. Registrar resultado esperado/observado y qué control actúa. No depender solo de una lista de palabras prohibidas ni afirmar que los delimitadores eliminan el problema.

## Laboratorio 12 — agente cloud y contribución revisable

**Título visible:** «Tópicos Especiales II — Laboratorio # 12 — Prof. Regis Rivera».  
**Objetivo observado:** delegar una tarea de ingeniería a un agente que trabaja independientemente en un entorno remoto, y revisar después sus cambios mediante rama y PR antes de decidir la integración (p. 1).

### Conceptos y evidencia de páginas

- Delegación asíncrona remota frente a conversación interactiva; el patrón es lo evaluado, no una interfaz exacta. La guía propone GitHub Copilot cloud y menciona Codex cloud/Jules como alternativas de la práctica (p. 1).
- Línea base ejecutada antes de delegar y tarea expresada en issue con objetivo, alcance, restricciones, criterios y comando de validación (p. 2–3).
- Alcance suficientemente preciso para reconocer qué significa terminado; no modificar los mismos archivos mientras el agente remoto trabaja (p. 4).
- Leer explicación del agente, inspeccionar diff archivo a archivo y comprobar que los cambios sean pertinentes; checks verdes tienen un alcance limitado (p. 4–5).
- Buscar un caso no cubierto, solicitar una corrección específica y verificar una segunda iteración sobre la misma contribución; validación local independiente y decisión humana de aprobar/cambiar/rechazar (p. 5).
- Trazabilidad entre issue, asignación, conversación, commits, diff, checks, comentarios y merge; segunda tarea de reto para repetir el ciclo (p. 6).

### Entregables relevantes del laboratorio

URL/captura del repositorio, issue completo, evidencia de sesión/asignación del agente cloud, PR generado, fragmento del diff revisado, pruebas/checks del agente, solicitud de corrección y segunda iteración, validación local final y segundo issue del reto (p. 6).

### Aplicación a DóndeQuedó y estado

**Parcial como patrón de colaboración:** existen Git local con ramas, backlog, requisitos/criterios y esta ronda inicia traspasos entre agentes independientes con informes. Estos elementos ayudan a redactar tareas delegables y revisar evidencia.

**No observado como modalidad cloud del laboratorio:** no hay evidencia de ejecución de ingeniería en un entorno remoto, PR remoto o checks de plataforma; el inventario revisado no mostró remoto Git configurado. No equiparar subagentes de este entorno local con haber realizado el laboratorio cloud completo.

**Propuesto:** seleccionar una mejora pequeña y crear un issue con los cinco elementos de p. 3; delegarla a un agente remoto cuando exista conexión y entorno autorizado; conservar conversación, diff, pruebas y una corrección real en el mismo PR. La estudiante decide qué aprobar; un revisor agente no puede inventar su aprobación ni hacerla pasar por revisión humana.

## Laboratorio 13 — SDD y trazabilidad requisito-prueba

**Título visible:** «Tópicos Especiales II — Laboratorio # 13 — Prof. Regis Rivera».  
**Objetivo observado:** construir una aplicación pequeña con Spec-Driven Development: problema, aclaración de ambigüedades, especificación verificable, plan, tareas, implementación asistida por IA y comprobación contra lo acordado, conservando decisiones y revisión humanas (p. 1).

### Conceptos y evidencia de páginas

- Constitución con restricciones y reglas de cambio; análisis sin pedir código anticipadamente; resolución de reglas de negocio ambiguas y contrato explícito, incluido comportamiento ante errores sin mutación (p. 1–2).
- Revisión de ambigüedades, registro de decisiones y control de aprobación; criterios observables, checklist anterior al código, plan que describe cómo implementar y tareas acotadas (p. 2–3).
- Matriz requisito → aceptación → tarea → prueba → evidencia; punto de control para evitar funciones fuera de alcance (p. 4).
- Pruebas ejecutables primero y línea base roja; implementación de una sola tarea por iteración; no debilitar las pruebas ni alterar la especificación para ocultar un fallo (p. 4–6).
- Revisión de casos negativos y de integridad de datos; validación independiente frente a afirmaciones del propio implementador (p. 6).
- Cambio versionado de requisito antes de modificar código, cambio de prueba con fallo esperado, implementación limitada y verificación de regresiones; diferencia frente a una petición informal de «vibe coding» (p. 6–7).
- Spec Kit es ruta opcional, no condición necesaria de la práctica. Automatiza artefactos/fases, no decisiones humanas (p. 7–8).

### Entregables relevantes del laboratorio

Constitución, spec con versiones y cambio documentado, plan, tareas, trazabilidad completa; módulo y pruebas con evidencia antes/después; prompt restringido por tarea y corrección asociada a un requisito; reflexión y demostración (p. 8). La guía recalca que un programa que funciona sin esos artefactos no demuestra SDD (p. 7).

### Aplicación a DóndeQuedó y estado

**Parcial aplicado:** existen especificaciones de outcome, arquitectura, API, modelo de datos y reglas/criterios, además de backlog y pruebas. Son evidencia de trabajo guiado por requisitos, pero no constituyen por sí solos una matriz completa de trazabilidad ni un control de aprobación humano documentado para cada requisito.

**Aplicación concreta en la ronda actual:** el informe `docs/agents/runs/2026-12-05/analysis.md` define AN-CA-01…08 para auditoría de rechazos automáticos y fecha contractual estricta. La corrección de fechas es especialmente coherente con p. 3, donde la guía propone `date.fromisoformat` **más** comprobación de formato estricto. En el código inspeccionado, `create_report` aún llamaba directamente a `date.fromisoformat`; el coordinador ya recibió este hallazgo por revisión. Este archivo no declara que la corrección se haya implementado o validado después de esa lectura.

**Propuesto para cerrar la evidencia:** relacionar cada AN-CA con tarea, test y resultado; registrar propuestas del análisis, diff del desarrollador, hallazgos de revisión y validación independiente de QA. Si se registra rojo/verde, conservar la ejecución real de ambos estados; no reconstruirla retrospectivamente. La decisión técnica del coordinador no se etiqueta como aprobación personal de la estudiante.

Las restricciones «sin UI», «sin BD» y «sin fecha actual» pertenecen al ejercicio de préstamos de la guía, no se trasladan literalmente a una aplicación web universitaria cuyo alcance exige persistencia y reglas temporales propias.

## Laboratorio 14 — automatización n8n con IA y reglas deterministas

**Título visible:** «Tópicos Especiales II — Laboratorio # 14 — Prof. Regis Rivera».  
**Objetivo observado:** construir en n8n un workflow que interpreta una solicitud de soporte en lenguaje natural mediante LLM, obtiene datos estructurados y aplica reglas deterministas para decidir una acción (p. 1).

### Conceptos y evidencia de páginas

- Workflow con Manual Trigger, Edit Fields, Basic LLM Chain, Chat Model, Structured Output Parser y Switch; proveedor cloud o alternativa local según recursos (p. 1–2).
- Separar entrada de texto, instrucciones de interpretación y credenciales; no colocar API keys en el prompt ni compartirlas (p. 2).
- Contrastar salida textual con salida estructurada; esquema de campos requeridos y enum de prioridad (p. 3).
- Enrutamiento determinista mediante Switch: la IA interpreta y el workflow mantiene el control operativo; casos de prioridad alta, baja y media (p. 4).
- Probar ambigüedad e inyección, inspeccionar entradas/salidas en el historial y distinguir cambio de regla del Switch de cambio de interpretación del prompt (p. 5).
- Reto de entrada real por formulario/webhook u otra fuente; acción final real es opcional en la guía (p. 5). No implica autorización para enviar mensajes o conectar servicios reales desde esta lectura.
- Reflexión sobre qué necesita IA, qué no y qué riesgos introduce la conexión a sistemas externos (p. 6).

### Entregables relevantes del laboratorio

Captura del workflow, ejecuciones de alta y baja/media prioridad, salida estructurada, configuración de Switch, resultados de ambigüedad e inyección, explicación de las decisiones del LLM frente a las de n8n y evidencia del reto si se asume (p. 6).

### Aplicación a DóndeQuedó y estado

**Principio parcialmente aplicado:** las decisiones de reclamación/devolución son deterministas en `service.py`. Sin embargo, no se observó workflow n8n, parser de salida de un modelo ni ejecución de esa automatización. El endpoint HTTP y las funciones Python no se presentan como n8n.

**Propuesto, opcional según arquitectura final:** un evento de nuevo reporte podría iniciar extracción estructurada de atributos, validación y clasificación de candidatos, y dirigir coincidencias inciertas a revisión. Una notificación posterior podría ser una acción final con datos mínimos. La autoridad para aprobar/entregar debe seguir en el backend y la persona responsable, no en la cadena generativa.

Antes de elegir n8n conviene decidir si aporta una evidencia o integración necesaria frente a un coordinador Python; no incorporarlo solo para afirmar que se usó una herramienta. Puede mapearse el concepto de separación IA/reglas sin afirmar ejecución de la plataforma.

## Laboratorio 16 — colaboración multiagente, MCP, PR, CI y entrega de artefacto

**Título visible:** «Tópicos Especiales II — Laboratorio # 16 — Prof. Regis Rivera».  
**Objetivo observado:** colaboración Planificador → Implementador → Revisor con especificación obtenida por MCP; mejora de aplicación Python en rama, PR, pruebas en GitHub Actions y artefacto tras merge. Expresamente **no** realiza despliegue externo (p. 1).

### Conceptos y evidencia de páginas

- Roles separados, trazas y herramienta MCP funcional; límite de capacidades: el LLM propone código y no escribe/ejecuta comandos arbitrarios en el ejercicio; control humano de aplicación de cambios (p. 1).
- Línea base de pruebas, repositorio, rama y origen remoto (p. 2–3).
- Servidor MCP de requisitos de solo lectura, herramienta real y transporte en memoria; Inspector es opcional y la llamada del cliente constituye la evidencia principal (p. 3–4).
- Cliente que verifica error y lee bloques de texto; instrucciones propias por rol; traspaso de requisito y código al planificador e implementador, con archivos de evidencia (p. 4–5).
- Revisor que recibe requisito, código, tests y resultados del comando fijo de pruebas, sin decidir comandos arbitrarios desde el modelo ni ejecutar merge; los archivos de traspaso no constituyen aprobación automática (p. 5).
- Inspección y aplicación de un cambio acotado, regresiones y revisión; contenido de MCP sigue siendo dato externo sin autoridad para exfiltrar secretos o ordenar despliegues (p. 6).
- CI en PR/push a main, token con `contents: read`, test previo a job de entrega, compilación y subida de artefacto; cuidado con lectores YAML 1.1 y la clave `on` (p. 6–7).
- PR con objetivo, requisito, evidencia, validación y checklist; revisión cruzada humana, corrección, checks y decisión de integrar; entrega de artefacto no equivale a despliegue (p. 8).
- Prueba de rechazo/fallo corregido; cuarto agente documentador como reto, staging con aprobación como extensión opcional; reflexión sobre roles, MCP, CI y autoridad humana (p. 9).

### Entregables relevantes del laboratorio

Repositorio con aplicación, tests, servidor MCP, orquestador y workflow CI; salida real de llamada MCP y trazas de tres roles; pruebas locales antes/después con nuevas pruebas y regresión; PR con diff y checks, fallo corregido, artefacto si hubo merge y reflexión de hasta 200 palabras (p. 9). La guía acepta evidencia del bloqueo si no se puede realizar una parte, sin convertir ese bloqueo en un resultado exitoso (p. 9, preparación de entrega).

### Aplicación a DóndeQuedó y estado

**Parcial en ejecución por esta ronda:** el coordinador está materializando agentes independientes de análisis, desarrollo, revisión y QA con traspasos y archivos propios. El presente agente produjo criterios para la mejora y este análisis de fuentes. Los informes observados de análisis/revisión inicial/QA baseline son evidencia de sus actuaciones particulares; no equivalen por sí mismos a que la implementación y revisión final estén concluidas.

**Aplicado en el proyecto:** Git local con ramas y pruebas deterministas existentes. **No observado:** servidor MCP propio, llamada MCP a requisitos, orquestación del producto con LLM, workflow GitHub Actions, PR remoto y artefacto producido por CI tras merge. Una herramienta o plugin MCP del entorno de trabajo no demuestra que el proyecto implemente su propia integración MCP.

**Propuesto para llevar el patrón al producto:** exponer requisitos o consulta autorizada de candidatos mediante MCP de solo lectura; registrar llamada y resultado; enlazar issue/criterios con plan, diff, revisión y pruebas. Incorporar un workflow de pruebas y empaquetado sin secretos ni Ollama en el runner cuando exista repositorio remoto. No llamar «despliegue» a la creación de un ZIP o artefacto.

Los snippets de SDK de la guía deben contrastarse con la versión concreta elegida al implementar: esta lectura no instala paquetes ni verifica que sus imports coincidan con una versión actual.

## Priorización de aplicación derivada de estos seis laboratorios

1. **Ahora:** cerrar la ronda de agentes con criterios, implementación, revisión y QA; conservar traspasos e incidencias reales. Es la aplicación más directa de SDD (Lab 13) y separación de roles (parte de Lab 16).
2. **Siguiente integración de IA:** candidatos y evidencia recuperada (Lab 6), estructura de salida y defensas deterministas/privilegios (Lab 11), antes de permitir cualquier efecto operacional.
3. **Al disponer de remoto:** contribución delegable y revisable, feedback de segunda iteración, checks y empaquetado (Labs 12 y 16). Registrar si el trabajo fue local o cloud.
4. **Decisión arquitectónica posterior:** n8n para automatización y avisos si aporta valor al alcance, manteniendo separación interpretación/reglas (Lab 14).

Esta priorización es una propuesta de análisis, no una aprobación humana ni un cambio ya ejecutado. Los otros diez laboratorios quedan fuera de este informe hasta que sus fuentes se lean.
