# QA documental — fuentes del curso y trazabilidad

- **Fecha del cliente:** 5 de diciembre de 2026, America/Panama.
- **Agente y rol:** `/root/qa`, validación documental independiente.
- **Encargo:** contrastar el mapa de laboratorios, catálogo y manifiesto con los PDF conservados y con la evidencia real de la ronda. No repetir la suite ni modificar fuentes, código, tests u otros documentos.
- **Herramienta de lectura:** Python bundled de Codex con `pypdf`, `hashlib`, `json`, `re` y `ast` de lectura/inspección; terminal para consultar los archivos.

## Documentos comprobados

Se inspeccionaron `docs/course/LABORATORIOS.md`, `SOURCES.md`, `sources-manifest.json`, las cuatro notas de lectura disponibles, `TRACEABILITY.md`, `qa-final.md` y el estado actualizado de README, ROLES y BACKLOG. También se consultaron las reglas y modelo de datos actualizados y la identidad del código ya validado.

Los PDF se trataron como fuentes de lectura. No se ejecutaron sus instrucciones de instalación, descarga de modelos, cambio de red, creación de cuentas, publicación o entrega de ejercicios.

## Integridad de las dieciséis fuentes

Se ejecutó una comprobación independiente mediante el intérprete:

```text
/Users/angie/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
```

El código de inspección hizo `PdfReader` sobre cada archivo del manifiesto, calculó `sha256` de sus bytes, contrastó páginas y hashes, comprobó la numeración de laboratorio de la primera página y extrajo texto de cada página. Todos los asserts finalizaron correctamente, con salida 0.

Resultados observados:

- Exactamente **16 archivos**, todos PDF, con nombres `lab01.pdf` a `lab16.pdf` en `docs/course/sources`.
- Exactamente **16 entradas** en el manifiesto, con laboratorios 1 a 16 una vez cada uno y fecha de lectura `2026-12-05`.
- Páginas reales, en orden de laboratorio: **6, 5, 7, 6, 6, 9, 6, 8, 9, 6, 7, 6, 8, 6, 8, 9**. Total verificado: **112**.
- Los **16 hashes SHA-256** reales coinciden con `sources-manifest.json` y con la sección correspondiente de `SOURCES.md`.
- Los 16 PDF abrieron sin error del lector y todas sus páginas produjeron texto no vacío.
- La primera página de cada archivo identifica el laboratorio esperado; los objetivos extraídos corresponden a los temas enumerados en el mapa.

Esto confirma integridad y correspondencia del inventario local. La declaración de cómo se recuperaron los materiales de Teams/Downloads pertenece al coordinador y a sus evidencias de lectura; este QA no volvió a acceder a Teams ni autentica por sí solo el origen remoto de cada copia.

## Enlaces y referencias

Se analizaron las referencias Markdown locales de `LABORATORIOS.md`, `SOURCES.md` y `TRACEABILITY.md`, resolviendo cada destino con respecto al archivo que lo contiene. Resultado: **44 destinos comprobados y 0 inexistentes**. Se incluyen los 16 PDF, las notas, el manifiesto, el catálogo y los informes enlazados de la ronda. El enlace al directorio de notas resuelve a un directorio existente.

Se contrastaron encabezados/objetivos de los 16 PDF y referencias puntuales del mapa con el texto de sus páginas, entre ellas:

- La publicación opcional del Lab 4 en su página 6.
- Recuperación Top-k, respuesta con fuentes y caso sin información del Lab 6.
- Tool, Resource, Prompt e Inspector del Lab 7.
- `SKILL.md`, frontmatter y portabilidad del Lab 9.
- Comprobación de formato estricto junto a `date.fromisoformat` del Lab 13, página 3.
- Parser estructurado, Switch y casos ambiguos del Lab 14.
- Las primitivas `choice/score/noul`, alternativa local y diferencia de calibración del Lab 15. Se conserva la terminología tal como aparece en la guía; no se verifica aquí una API comercial vigente.
- MCP, roles, revisión, CI, artefacto posmerge y distinción entre entrega y despliegue del Lab 16.

No se encontraron en estas comprobaciones citas de páginas fuera de la extensión real o discrepancias temáticas que requieran corregir el mapa. Esta es una revisión de coherencia documental y muestras de referencias; no una nueva certificación visual de las 112 páginas ni una ejecución de cada ejercicio.

## Estados de aplicación y afirmaciones de ejecución

El mapa distingue explícitamente revisión de dieciséis guías y aplicación de conceptos de la ejecución literal de las dieciséis prácticas. Los estados son acotados:

- Los Labs 8, 10, 13 y 16 se relacionan con la colaboración DevSoft y la ronda delimitada, indicando las diferencias de modalidad y lo todavía pendiente.
- No se declara que la aplicación tenga un agent loop propio, IA generativa para coincidencias o inferencia local/offline. La portada generada y la demo local no se usan como prueba de esas capacidades.
- MCP propio y sus conexiones/pruebas permanecen pendientes; la API HTTP no se presenta como MCP.
- Crear/validar una skill propia permanece pendiente; ROLES.md, informes y uso de skills del entorno no se equiparan a ese artefacto.
- Los subagentes locales no se presentan como cloud; remoto, PR/check cloud y entrega posmerge no se dan por ejecutados.
- n8n y JEV permanecen propuestos o por justificar, sin ejecución afirmada.
- Las decisiones y aprobaciones técnicas se atribuyen a agentes/coordinador. No se atribuyen a la estudiante aceptación manual de código, pruebas personales, TDD rojo/verde o ahorros de tiempo no observados.

## Coherencia con la ronda validada y el estado del proyecto

La primera lectura detectó README/ROLES/BACKLOG todavía con el estado previo de 21 pruebas y agente único. Se notificó al coordinador sin editar esos documentos. Tras su actualización se volvieron a consultar y el estado actual es coherente:

- README: fecha del 5 de diciembre, 25 pruebas, revisión de 16 guías y ronda real de cuatro roles; mantiene pendientes los agentes/IA del producto, fotografías, MCP propio, correo e identidad real.
- ROLES: distingue iteraciones de agente único hasta el 4 de diciembre de los cuatro agentes independientes del 5; enlaza la trazabilidad y no confunde trabajo local con cloud.
- BACKLOG: CR-004 y CR-015 completados con alcance acotado; CR-018/019 completados para fecha/auditoría; CR-010 parcial para la revisión integral del producto; R-02 conservado como CR-020 pendiente.
- TRACEABILITY: baseline 21 y ejecuciones finales de 25 coherentes con los informes; criterios AN-CA-01…08 y aprobación técnica, no humana. Los nombres de tests referenciados existen.
- Modelo y reglas describen los eventos individuales sin evidencia privada y el rollback transaccional que QA ya verificó.

Sin repetir la suite, se calcularon nuevamente los SHA-256 de `service.py`, `test_service.py` y `test_api.py`: **los tres coinciden con los registrados en `qa-final.md`**. Una inspección AST encontró las mismas **25 definiciones de tests**: 14 de dominio, 6 de API y 5 de demo. Esto comprueba identidad y correspondencia documental; el resultado ejecutado sigue siendo el de QA final, **25 tests OK en 3.325s**, no una nueva ejecución en esta tarea.

El registro 006 del AI Development Log se incorporó durante la consolidación y se leyó después. Es coherente con las fuentes e informes observados: atribuye las lecturas y aportes por rol, conserva 21 pruebas de baseline y 25 casos finales sin sumar ejecuciones, registra el rollback y R-02 pendiente, distingue decisiones técnicas de aprobación humana y declara pendientes IA/MCP propios, skill propia, cloud, n8n y las demás integraciones. No presenta la revisión de guías como ejecución de las dieciséis prácticas. La corrección de selección de un adjunto personal se declara como incidencia del coordinador; la carpeta de fuentes verificada contiene solo las dieciséis guías.

## Dictamen y límites

**QA documental aprobado para el inventario de fuentes, los enlaces comprobados, la distinción lectura/ejecución y el mapeo observado.** No se encontraron errores que requieran modificar los documentos principales después de la actualización de estado del coordinador.

No certifica haber completado los 16 laboratorios ni el producto final. No se repitieron pruebas de aplicación, no se revisaron nuevas interacciones de navegador y no se ejecutaron IA del producto, MCP propio, cloud, n8n o skills propias. No se verificaron servicios o versiones externas vigentes. La aprobación es técnica de este rol, no aceptación humana ni entrega a Teams.

Este QA escribió únicamente `course-qa.md` en esta actuación; las fuentes se mantuvieron de solo lectura y no se crearon commits ni subagentes.
