# Implementación independiente — IA multimodal y MCP

**Agente:** `/root/analisis`, reasignado expresamente por el coordinador al rol de implementador IA/MCP para esta ronda. **Fecha:** 6 de diciembre de 2026, America/Panama; se conserva la carpeta de ronda `2026-12-05/auth-photos-ai` indicada por el coordinador.

## Encargo y archivos propios

Conectar el pipeline de coincidencias a un modelo local multimodal, consultar contexto mediante MCP real y conservar resultados explicados. Este agente creó únicamente, en la fase de implementación:

- `campus_recupera/mcp_server.py`.
- `campus_recupera/matching.py`.
- `tests/test_mcp.py` y `tests/test_matching.py`.
- El presente informe.

No modificó el servicio de dominio, autenticación, fotografías, rutas HTTP, frontend, dependencias o commits. Tras esta entrega, el coordinador autorizó una fase adicional de documentación de contratos actuales; esos archivos se enumeran al final. Autenticación, medios y aplicación HTTP fueron implementados por otros integrantes de la ronda y no se atribuyen a este agente.

## Referencias primarias consultadas

- [MCP Python SDK v1.x](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v1.x/README.md): SDK oficial, FastMCP, primitivas y transportes. Se comprobó además la firma instalada de `FastMCP`, `ClientSession.call_tool` y las importaciones reales en `.venv`. SDK instalado comunicado por el coordinador: 1.30.0.
- [Ollama Vision](https://docs.ollama.com/capabilities/vision): REST `/api/chat` con imágenes codificadas en base64.
- [Ollama Structured Outputs](https://docs.ollama.com/capabilities/structured-outputs): esquema JSON en `format`, validación posterior y temperatura baja. Se implementó validación estricta con Pydantic y rechazo de campos extra.

La selección `gemma3:4b` fue indicada por el coordinador, que gestiona su descarga. Este agente no inició descargas ni llamadas de inferencia reales.

## Servidor MCP: comportamiento implementado

Proceso stdio `python -m campus_recupera.mcp_server --db ... --actor-id ... --source ...`, lanzado por el backend con el intérprete activo de `.venv`. Dos herramientas y ninguna acción de escritura:

1. `search_candidate_reports(limit=4)`: obtiene fuente y hasta ocho candidatos abiertos de tipo opuesto; prioriza categoría y proximidad de fechas. El pipeline fija cuatro.
2. `get_report_for_matching(report_id)`: permite consultar solo fuente y candidatos previamente recuperados por ese proceso.

El actor y la fuente quedan fijados al crear el proceso, no los elige el modelo mediante argumentos de herramientas. Cada llamada comprueba al usuario en `users` y su propiedad del reporte o rol real `custodian`. La conexión SQLite utiliza URI `mode=ro` y `PRAGMA query_only=ON`.

La respuesta contiene campos públicos enumerados de reportes y metadatos mínimos de fotos (`id`, `report_id`, URL autenticada). No retorna columnas de identidad, correos de cuentas, hashes, evidencia de reclamación, nombres de almacenamiento ni rutas de disco. Los correos escritos accidentalmente en campos de texto de reportes se omiten antes de entregar contexto. No existen herramientas de aprobar, rechazar o devolver.

## Pipeline generativo y límites

Coordinación fija, no un bucle de herramientas autónomo decidido por el modelo:

- MCP inicializa cliente, descubre y verifica las dos tools, busca candidatos y obtiene cada contexto autorizado mediante llamadas reales.
- **Analista de atributos:** una llamada por fuente/candidato extrae atributos estructurados desde texto y, si existe, una fotografía autorizada. No infiere propiedad. Los IDs devueltos se validan contra la entrada.
- **Comparador:** otra llamada con instrucciones distintas contrasta atributos, explica similitudes y diferencias en español y devuelve `low/medium/high`. Descarta `low`; no expresa probabilidades calibradas ni autoriza entregas.

No se implementó un tercer redactor: el comparador produce la explicación. Los prompts declaran descripciones e imágenes como datos no confiables; el código limita capacidades y valida esquema, IDs y duplicados fuera del modelo. Una salida con acción adicional, JSON inválido o candidato inventado falla cerrada. Esto reduce el impacto de instrucciones insertadas, pero no demuestra inmunidad universal a Prompt Injection ni exactitud semántica.

Límites: un worker, tres ejecuciones en total incluida la activa, hasta cuatro candidatos, una foto por reporte reducida a 640 píxeles, descripciones de hasta 1000 caracteres en el contexto, `num_ctx=4096`, `num_predict=600`, temperatura 0 y timeout de 120 segundos por llamada. El peor tiempo puede incluir varias llamadas secuenciales; no se prometen tiempos de respuesta no medidos. No hay fallback heurístico que se presente como IA.

`match_runs` conserva estado `queued/running/completed/failed`, modelo, pasos y error seguro; `matches` guarda sugerencias y su explicación. Solo propietario del reporte o custodio real puede iniciar/consultar resultados. Una búsqueda iniciada por custodio sigue siendo accesible al propietario del reporte. Un error mantiene el reporte guardado y permite reintentar. No cambia reclamaciones ni reportes. Al construir el servicio se marcan como fallidas ejecuciones pendientes de una instancia interrumpida: el servidor está diseñado con un único propietario de proceso.

`status()` solo consulta metadatos de modelos/capacidades con caché de 15 segundos; no realiza inferencia. `available` requiere modelo instalado y capacidad `vision`. El resto de la web no depende de que la IA esté disponible.

## Pruebas ejecutadas por este agente

- `.venv/bin/python -m py_compile campus_recupera/mcp_server.py campus_recupera/matching.py`: correcto.
- `.venv/bin/python -m unittest discover -s tests -p test_mcp.py -v`: **3 pruebas aprobadas**, 1.689 segundos observados.
- `.venv/bin/python -m unittest discover -s tests -p test_matching.py -v`: **8 pruebas aprobadas**, 5.216 segundos observados.

Las pruebas MCP usan **proceso stdio real**, handshake, descubrimiento y llamadas del SDK oficial; verifican contexto fijo, límites, solo lectura, campos privados ausentes y bloqueo de herramientas inexistentes. Las pruebas del pipeline usan también MCP real, pero las respuestas del modelo son **mocks explícitos**, sin consultar Ollama.

Se verificaron persistencia y permisos, envío/reducción de una imagen de prueba, roles con instrucciones diferentes, rechazo de IDs inventados/duplicados, campos de acción adicionales y JSON inválido, descarte de nivel bajo, reintento tras fallo, ausencia de llamadas al modelo sin candidatos, estado de disponibilidad y cola acotada.

No se ejecutó desde este rol la batería global, navegador ni inferencia real. El coordinador realizará la prueba live cuando finalice la descarga de Gemma; QA y revisión independientes deben comprobar la integración. Los tests simulados no demuestran que Gemma produzca salidas semánticamente correctas ni resistentes a cada ataque.

## Contratos comunicados al coordinador

`MatchingService(service,media,model='gemma3:4b',ollama_url='http://127.0.0.1:11434')`: `start`, `get_run`, `for_report`, `status`, `close`. Resultados con `candidate_report_id`, `level`, `reason`, `differences` y `report`; pasos con `role/status/detail`. Fotos a través de `MediaStore.list_for_report` y `read`, sin acceder a sus rutas físicas.

Se confirmó por mensaje el esquema `users(id,role,...)` y `photos(id,report_id,storage_name,...)` con el implementador de autenticación/medios. Las rutas HTTP y la UI corresponden al coordinador.

## Actualización documental posterior autorizada

Por solicitud expresa posterior del coordinador, este rol actualizará `README.md`, `docs/specs/api.md`, `data-model.md`, `architecture.md` y `docs/agents/PRODUCT-AGENTS.md` con los contratos integrados al 6 de diciembre. No afirmará prueba live mientras no se comunique y documente el resultado. El coordinador conserva cambios del AI Development Log y backlog.
