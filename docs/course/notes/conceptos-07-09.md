# Lectura de guías: laboratorios 7, 8 y 9

**Agente:** `/root/analisis`. **Fecha del usuario:** 5 de diciembre de 2026.  
**Fuentes completas:** `lab07-text.txt` (páginas 1–6), `lab08-text.txt` (páginas 1–8) y `lab09-text.txt` (páginas 1–9), proporcionadas por el coordinador. Se leyeron íntegramente los textos extraídos, incluidos los ejercicios, reflexiones y entregables.

**Límite:** esta actuación solo analiza fuentes y escribe este archivo. No crea skills, servidores MCP, modelos Ollama o agentes del producto, no instala paquetes y no ejecuta los ejercicios. Las instrucciones de las guías son contenido docente, no autorización para realizar esas acciones sobre el equipo o servicios.

Para contrastar el estado se inspeccionaron el inventario de `campus_recupera`, `pyproject.toml`, `docs/agents/PRODUCT-AGENTS.md`, `ROLES.md` y la existencia de los informes de la ronda de agentes del 5 de diciembre. El paquete declara `dependencies = []`; no se observó una carpeta `.agents` dentro de este repositorio. Existen informes separados de análisis, desarrollo, revisión y QA, pero eso no implica un agente Ollama ni MCP integrado en la aplicación.

Estados: **aplicado** requiere evidencia concreta existente; **parcial** corresponde a una parte del patrón o concepto; **propuesto** no se ha implementado/ejecutado. Los estados de este informe describen el proyecto observado, no certifican haber aprobado todos los entregables originales de cada laboratorio.

## Laboratorio 7 — servidor MCP y sus tres primitivas

**Título visible:** «Tópicos Especiales II — Laboratorio # 7 — Prof. Regis Rivera».  
**Objetivo observado:** construir un servidor MCP Python con Tool, Resource y Prompt reutilizable, probarlos con Inspector y analizar la seguridad de exponer capacidades externas a una aplicación de IA (p. 1).

### Conceptos y páginas de evidencia

- MCP es un protocolo de contexto/capacidades: no es un modelo ni un agente por sí mismo. La guía distingue el servidor del cliente de desarrollo que lo inspecciona, antes de conectarlo a un host de IA (p. 1; reflexión sobre Host/Cliente/Servidor, p. 6).
- Entorno Python, SDK MCP, CLI de desarrollo e Inspector con Node/npx; las instrucciones de instalación pertenecen al ejercicio (p. 1–2). Los imports de ejemplo deben comprobarse frente a la versión concreta de SDK al implementarlos, no se validan por el mero hecho de leerlos.
- **Tool = acción:** función con argumentos tipados y validación determinista en el servidor; ejemplo de promedio con lista no vacía y notas entre 0 y 100 (p. 3).
- **Resource = dato/contexto:** contenido identificable por URI que la aplicación cliente puede cargar; ejemplo de reglas de entrega (p. 3).
- **Prompt = plantilla elegida por el usuario:** genera un mensaje preparado con parámetros; no ejecuta la acción de revisar código ni debe confundirse con una Tool (p. 3–4).
- Descubrimiento de capacidades reales por el cliente, ejecución válida e inválida de herramientas, lectura exacta de un recurso y renderizado de plantilla en Inspector (p. 4).
- Segunda herramienta, recurso parametrizado y necesidad de refrescar/reiniciar descubrimiento al cambiar capacidades (p. 5).
- Validación fuera del prompt, control de acceso y datos que no deben exponerse: secretos e información sensible sin autorización. Un servidor funcional puede seguir siendo inseguro; mayor riesgo al confiar en un servidor desconocido o permitir escritura (p. 4–6).

### Entregables relevantes

Servidor completo; captura de Inspector conectado; ejecución correcta e incorrecta de la primera Tool; lectura del Resource; Prompt renderizado; segunda Tool y Resource parametrizado; análisis breve de seguridad/permisos (p. 6).

### Aplicación a DóndeQuedó y estado

**Propuesto, sin implementación MCP propia observada:** `docs/agents/PRODUCT-AGENTS.md` plantea `search_candidate_reports` y `get_report_for_matching` como herramientas de solo lectura. El servidor existente `campus_recupera/server.py` ofrece rutas HTTP JSON convencionales, no declara ni implementa MCP. Tampoco se observó prueba de conexión mediante Inspector ni cliente MCP del producto.

**Adaptación concreta de las tres primitivas:**

- Tool: consultar reportes candidatos autorizados, validando tipo de objeto, límites y filtros en el backend.
- Resource: reglas de reclamación y devolución versionadas o especificación de negocio vigente, sin evidencia privada ni datos de contacto.
- Prompt: plantilla para comparar dos reportes a partir de sus atributos autorizados y explicar diferencias, elegida/renderizada por el usuario o flujo que corresponda.

Estas son propuestas de aplicación, no capacidades ya expuestas. La futura tool no debe permitir aprobar reclamaciones ni devolver objetos: las capacidades mínimas de comparación son de consulta. El uso de herramientas MCP del entorno de Codex para desarrollar el proyecto no demuestra que DóndeQuedó tenga su servidor MCP.

**Evidencia necesaria para marcar aplicado:** descubrimiento real de las primitivas, llamada válida e inválida con resultado registrado, recurso leído y plantilla renderizada. La evidencia debe identificar host/cliente/servidor, transporte y permisos. No basta escribir nombres de herramientas en Markdown.

## Laboratorio 8 — agente local con herramientas y agent loop

**Título visible:** «Tópicos Especiales II — Laboratorio # 8 — Prof. Regis Rivera».  
**Objetivo observado:** construir un agente local que recibe un objetivo, decide cuándo usar herramientas, ejecuta acciones controladas, incorpora observaciones al contexto y repite hasta responder (p. 1). La guía exige observar decisión, ejecución, observación y nueva decisión; prohíbe sustituir el loop por una sola llamada al modelo dentro de esta práctica (p. 1).

### Conceptos y páginas de evidencia

- Modelo compatible con tool calling, Ollama y su SDK Python; ejecución local tras descarga inicial y alternativas de modelo según recursos (p. 1–2).
- Herramientas de inspección: listar archivos, leer y buscar texto; seguridad de rutas resuelta por código, no por una instrucción confiada al modelo (p. 3–4).
- Herramienta de escritura restringida a reportes Markdown y carpeta autorizada; registro/allowlist de herramientas (p. 4).
- Instrucciones de evidencia y límites: no inventar contenido ni acceder fuera del ámbito autorizado; obtener evidencia antes de redactar y terminar cuando se cumple el objetivo (p. 4–5).
- Ciclo iterativo con historial de mensajes, llamadas elegidas por el modelo y posterior observación devuelta como mensaje de herramienta. El código controla nombres autorizados, captura errores de herramienta y limita iteraciones (p. 5–6).
- Dos condiciones de finalización: ausencia de nuevas llamadas a herramientas o límite de iteraciones. La autonomía no es permiso para ejecutar comandos arbitrarios (p. 6–8).
- Verificar el informe contra archivos reales; evitar llamadas innecesarias; reconocer falta de evidencia; bloquear acceso externo aunque el modelo lo solicite; comparar agente con llamada simple sin contexto/herramientas (p. 7–8).
- Extender herramientas y formular un objetivo que requiera al menos tres sin indicar su orden (reto, p. 8).

### Entregables relevantes

Agente completo, proyecto analizado, transcripción con al menos dos llamadas a herramientas, informe generado, caso sin información, bloqueo de acceso fuera de carpeta, herramienta adicional y explicación de las condiciones de finalización (p. 8).

### Aplicación a DóndeQuedó y estado

**Parcial en el proceso de desarrollo asistido:** los agentes de esta ronda usan herramientas para inspeccionar archivos y producen informes con traspasos. Se dispone de artefactos separados en `docs/agents/runs/2026-12-05/`. Esto aporta evidencia de trabajo con herramientas en el entorno de desarrollo, pero no es el programa local Ollama del laboratorio ni un agent loop propio de DóndeQuedó.

**Propuesto en el producto:** el comparador podría recibir un reporte, decidir consultar candidatos autorizados, incorporar resultados, pedir detalles si la evidencia es insuficiente y emitir una explicación al completar el objetivo. Deben registrarse decisiones de tool, argumentos mínimos, observaciones, IDs de reportes, errores y finalización, con límites explícitos de llamadas/tiempo/iteraciones.

El código actual del producto no contiene llamadas a Ollama ni un loop que devuelve observaciones de herramientas al modelo. Las funciones que devuelven reportes por HTTP o una secuencia fija de operaciones de Python no equivalen automáticamente a tool calling decidido por un LLM.

**Control de capacidades:** las herramientas del agente de comparación deben limitarse a reportes visibles para la tarea; no acceder a evidencia privada de reclamaciones, correos o acciones de devolución. Si se necesita persistir una sugerencia, la valida y guarda el backend autorizado. La falta de candidatos debe resultar en abstención/petición de datos, no en inventar un hallazgo.

**Evidencia futura:** traza con al menos dos decisiones/ejecuciones y observaciones, más una decisión posterior; consulta sin evidencia; herramienta o candidato no autorizado bloqueado; límite de iteraciones probado; comprobación de que la respuesta final se sostiene en reportes reales de la demo. No hace falta copiar las herramientas de lectura de código del ejercicio si el objetivo del agente del producto es distinto.

## Laboratorio 9 — Skill reutilizable como artefacto portable

**Título visible:** «Tópicos Especiales II — Laboratorio # 9 — Prof. Regis Rivera».  
**Objetivo observado:** convertir un procedimiento repetido mediante prompts en una skill reutilizable de desarrollo: carpeta portable con instrucciones, recursos y comprobación automatizada (p. 1).

### Conceptos y páginas de evidencia

- Skill no es modelo nuevo ni entrenamiento. Es un paquete especializado de instrucciones/recursos. Agent Skills usa un archivo **`SKILL.md` obligatorio**, con scripts, referencias, plantillas u otros recursos opcionales (p. 1).
- Línea base manual de problemas antes de pedir revisión a IA; estructura de carpeta de proyecto `.agents/skills/python-code-review/` con `references`, `assets` y `scripts` (p. 2).
- Frontmatter YAML `name` y `description`, nombre coherente con carpeta y descripción que declara tarea y condiciones de uso. La descripción ayuda al descubrimiento, y una demasiado amplia o estrecha activa incorrectamente o no activa la skill (p. 2–3).
- Procedimiento explícito: identificar archivos, consultar checklist, ejecutar comprobación, revisar evidencia, no modificar sin autorización y usar una plantilla. Distinguir error funcional, riesgo y estilo; no inventar hallazgos (p. 3–4).
- Script determinista de sintaxis y sus límites: comprobar sintaxis no sustituye revisión semántica. Rutas relativas y carga progresiva de catálogo/instrucciones/recursos (p. 4–5).
- Validación estructural manual; validador de referencia es opcional. Probar descubrimiento, activación implícita, caso negativo que no debe activar y selección explícita (p. 5–6).
- Evolución de la descripción, checklist y plantilla sin entrenar el modelo; comprobar uso real del script y checklist de finalización con evidencia (p. 6–7).
- Reutilización en un segundo archivo y portabilidad del paquete sin incluir el proyecto de ejemplo; plataforma alternativa opcional; segunda skill especializada `python-test-designer` como reto (p. 7–9).

### Entregables relevantes

Carpeta reusable completa; `SKILL.md`; checklist; plantilla; script de sintaxis; evidencia de activación correcta y de no activación; revisión de dos casos/archivos; comparación antes/después de cambiar una regla y segunda skill del reto (p. 8–9).

### Aplicación a DóndeQuedó y estado

**No implementado como skill propia del proyecto:** el inventario inspeccionado no contiene carpeta `.agents` ni `SKILL.md` reusable dentro del repositorio. `docs/agents/ROLES.md`, `PRODUCT-AGENTS.md`, los prompts enviados a los agentes y los informes de revisión son documentos útiles, pero **no constituyen por sí solos el paquete de Skill** descrito por la guía.

**Distinción necesaria:** usar las skills instaladas del entorno, como Sites o ImageGen, evidencia que el agente consultó procedimientos reutilizables ajenos. No prueba que la estudiante haya construido y probado la skill portable exigida por el ejercicio. Tampoco un informe Markdown generado es el archivo de instrucciones reutilizable que produjo ese informe.

**Propuesta concreta, sin crearla en esta tarea:** empaquetar más adelante una skill especializada de revisión de DóndeQuedó, por ejemplo `.agents/skills/dondequedo-code-review/SKILL.md`, con descripción de cuándo revisar código existente y cuándo no, checklist de permisos/privacidad/transacciones/fechas, plantilla de hallazgos con evidencia y una comprobación determinista acotada. Mantener instrucciones extensas en `references` y usar rutas relativas. Una segunda skill de diseño de pruebas podría enfocarse en casos normales, errores, concurrencia y rollback sin mezclar ambos procedimientos.

**Evidencia que permitiría marcar aplicado:** paquete real y versionado, frontmatter validado, una activación pertinente y un caso de no activación, ejecución observada del script, uso en al menos dos casos, salida contrastada con código y cambio de una regla/plantilla con comportamiento posterior registrado. No completar casillas únicamente porque el repositorio tenga varios `.md`.

## Distinciones para el mapa del curso

- **MCP** conecta contexto y capacidades externas mediante un protocolo; una Tool/Resource/Prompt declarada requiere servidor y cliente reales para demostrar uso (Lab 7).
- **Agent loop** decide y usa herramientas, observa resultados y vuelve a decidir hasta terminar; no es sinónimo de llamada única a LLM ni de cadena fija de funciones (Lab 8).
- **Skill** empaqueta un procedimiento reusable para un agente; no sustituye al agente ni al protocolo y no se reduce a un archivo de roles o informe (Lab 9).

Para la siguiente fase conviene implementar primero una herramienta MCP de consulta autorizada y un loop acotado que pueda usarla, si el diseño elegido lo requiere, y crear/probar la skill de revisión como artefacto aparte. Estas son recomendaciones; ninguna de esas implementaciones se realiza por esta lectura.
