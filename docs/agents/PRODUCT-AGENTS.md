# Roles de IA del producto — pipeline implementado y verificado en la web

Estado al **6 de diciembre de 2026**. Estos roles ayudan a comparar objetos; los agentes de análisis/desarrollo/revisión/QA que construyen el software se documentan aparte en `ROLES.md` y los informes de ejecución.

## Implementación real y límite de la evidencia

`matching.py` implementa un pipeline fijo con **dos roles generativos**, prompts de sistema distintos y validación determinista. `mcp_server.py` y su cliente stdio están implementados con el SDK oficial y probados mediante llamadas reales. El modelo seleccionado es `gemma3:4b` mediante Ollama local.

El coordinador completó la descarga y ejecutó un primer smoke con inferencia multimodal local real. La ejecución terminó en `completed` y sugirió el candidato esperado sobre un caso con fotografías sintéticas (`docs/evidence/multimodal-live.json`). Las pruebas unitarias siguen usando respuestas LLM simuladas explícitamente; el smoke es una evidencia diferente. Un único caso positivo no demuestra exactitud semántica general, calibración ni resistencia universal a inyecciones. No se presenta el pipeline como un bucle autónomo de decisiones de herramientas ni como tres agentes si solo existen dos roles.

## Analista de atributos

Entrada: reporte y, cuando existe, una fotografía de objeto autorizada, reducida a 640 píxeles. Salida JSON tipada: `report_id`, `object_type`, `colors`, `distinctive_features`, `unknowns`. Hasta seis colores/detalles y cuatro incógnitas, con longitudes acotadas.

Debe describir solo lo observable, conservar el ID de entrada y no inferir identidad o propiedad. Los textos recibidos y los de imágenes se tratan como datos no confiables, nunca instrucciones. El rol no dispone de herramientas de reclamación/entrega. Un reporte sin foto se analiza solo por texto y esa limitación queda en los pasos registrados.

## Comparador de candidatos y explicación

Entrada: atributos de la fuente y hasta cuatro candidatos recuperados por MCP, con contexto público autorizado. Salida JSON: candidatos por ID, nivel `low/medium/high`, explicación en español y lista de diferencias.

El nivel es similitud orientativa, no probabilidad calibrada de propiedad. Solo compartir tipo/color no debería bastar para nivel alto. Si falta evidencia, devuelve nivel bajo o lista vacía. Los niveles bajos se descartan al persistir. El código bloquea IDs inventados, duplicados, campos de acción extra y JSON fuera del esquema.

El comparador **solo recibe atributos y contexto de texto**, no las fotos directamente; no debe afirmar inspección visual propia ni igualdad exacta de imágenes. `differences` debe estar vacío cuando no hay diferencias observables, sin marcadores `unknown`/N/A. Esta precisión se añadió al prompt tras observar esos problemas en la primera ejecución live; la segunda ejecución desde la interfaz completó la coincidencia esperada con explicación en español basada en atributos y lista de diferencias vacía (`../evidence/multimodal-ui-live.json`).

La explicación la produce **este mismo rol**. El redactor separado contemplado en la propuesta original no se implementó; no se incluye en el conteo ni se simulan sus trazas.

## Coordinador determinista

El backend fija la secuencia: recuperar contexto MCP → analizar fuente/candidatos → comparar → validar/persistir. No delega al LLM elección de comandos, permisos o acciones operacionales.

- Un worker; tres ejecuciones máximas en total, incluida la activa.
- Hasta cuatro candidatos; una foto por reporte; descripción recortada a 1000 caracteres en contexto.
- Temperatura 0, contexto 4096, salida de hasta 600 tokens, timeout de 120 segundos por llamada al modelo y límite de 30 segundos para la recuperación MCP.
- Esquemas con campos extra prohibidos, límites de listas/textos y comprobación de IDs autorizados fuera del modelo.
- Ejecuciones persistentes `queued/running/completed/failed`, trazas por rol y resultados con razones/diferencias.
- Modelo no disponible o fallo de generación: reporte conservado, búsqueda manual disponible y reintento posible; no se presenta una heurística como respuesta generativa.

Iniciar y leer resultados requiere ser propietario del reporte fuente o tener rol real de responsable. Las sugerencias no aprueban, rechazan ni devuelven objetos.

## Herramientas MCP implementadas

Proceso stdio de contexto fijo, base SQLite `mode=ro` y `query_only`:

- `search_candidate_reports(limit=4)`: fuente y candidatos abiertos de tipo opuesto, priorizados por categoría y fecha; límite permitido de uno a ocho.
- `get_report_for_matching(report_id)`: solo fuente o candidato recuperado previamente en esa sesión.

El proceso valida usuario real y propiedad/rol en cada consulta. No retorna cuentas, correos de usuarios, contraseñas, sesiones, evidencia privada o rutas físicas. Las fotografías se entregan al rol desde el almacén privado autorizado, no mediante lectura de archivos elegidos por el modelo. No existen herramientas de escritura de reclamaciones/devoluciones.

## Pruebas y siguientes comprobaciones

Implementadas: MCP real stdio, bloqueo de actor/contexto ajeno, solo lectura, ausencia de campos privados, pipeline con imagen reducida y modelo simulado, permisos/persistencia, JSON inválido, ID inventado/duplicado, acción extra, nivel bajo, modelo ausente, reintento y cola acotada.

Primer smoke live completado por el coordinador: fotos sintéticas, MCP y dos roles generativos, candidato esperado recuperado. Se observó y corrigió la instrucción sobre diferencias y acceso visual del comparador.

Pendientes: evaluación etiquetada de objetos parecidos/distintos, ambigüedad, cobertura de instrucciones insertadas en texto e imagen y medición real de latencia. Ninguna capa aislada garantiza que una explicación sea cierta; se conserva la decisión humana y el control del backend.

## Evaluación ampliada 0.4

Seis pares sintéticos, expectativas previas y dos corridas completas con inferencia local/MCP reales: 5/6 cumplen, dos positivos recuperados, un falso positivo entre tres negativos y un ambiguo sugerido como medium. El ajuste de contradicciones distintivas no resolvió E02; sigue pendiente. JSON, hashes y límites en `docs/evidence/evaluation-2026-12-06*.json`. Los avisos se producen en el backend al persistir el resultado, sin pasarle al modelo facultad para notificar destinatarios arbitrarios, aprobar o devolver objetos.
