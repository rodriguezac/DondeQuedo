# QA independiente — cuentas, fotografías, MCP e IA

**Agente y rol:** `/root/qa`, QA independiente de los implementadores.  
**Fecha efectiva de validación:** 6 de diciembre de 2026, America/Panama. Se conserva el directorio de ronda `2026-12-05/auth-photos-ai` indicado por el coordinador.  
**Rama:** `feat/auth-private-photos-multimodal`.  
**Base Git observada:** aa20c6ec6041f2da2a86fb072d1b7748c2a4533a, más los cambios de trabajo de la ronda aún no confirmados por commit.

## Alcance y entradas

Se leyeron código y pruebas de autenticación, medios, aplicación HTTP, coordinación de coincidencias y MCP, además de `review-plan.md`, `security-review.md`, `INTEGRATION.md` y `ai-mcp.md`. Se contrastaron los controles HTTP con sus pruebas reales. La aplicación de interfaz y el recorrido de navegador corresponden a desarrollo/coordinación; este rol no se atribuye sus interacciones de CUA ni sus futuras consultas a Ollama.

No se modificó código ni tests durante esta actuación. No se añadieron tests solo para aumentar el contador: no se encontró un defecto nuevo reproducible que requiriera tal regresión. El cambio de default de CLI y su regresión fueron añadidos por el desarrollador durante la validación y se identifican por separado.

## Ejecuciones reales de QA

### Suite integrada antes del último ajuste de prompt

```sh
.venv/bin/python -m unittest discover -s tests -v
```

Código de salida **0**. Resumen literal final:

```text
Ran 62 tests in 16.736s

OK
```

Todos los casos terminaron en `ok`. Desglose: 14 de dominio, 6 de API anterior, 5 de demo ficticia, 11 de autenticación, 10 de fotografías, 3 de MCP, 9 del coordinador de coincidencias y 4 de la aplicación HTTP con cuentas.

La primera corrida de este rol, anterior a la nueva regresión del default CLI, terminó con **60 tests OK en 15.303s**. Al inspeccionar el estado se detectó que el desarrollador había añadido `test_cli_default_database_is_separate_from_demo`, por lo que se volvió a ejecutar la suite integrada tras confirmar con el coordinador que el backend estaba estable. Esa segunda corrida terminó con **61 tests OK en 15.328s**. Después, el coordinador añadió un timeout de 30 segundos a toda la recuperación de contexto MCP y una regresión de cancelación/liberación de capacidad. Se inspeccionó ese cambio y, tras recibir confirmación de backend estable, se ejecutó la suite de nuevo: el resultado vigente es **62 casos**, no la suma de las tres corridas. Los tiempos pertenecen al runner y no prueban aceleración frente a trabajo humano ni latencia de inferencia.

### Sintaxis y diff

Se ejecutaron por separado:

```sh
node --check campus_recupera/web/app.js
node --check campus_recupera/web/home.js
node --check campus_recupera/web/auth.js
git diff --check
```

Cada comando devolvió código **0**, sin diagnóstico. Los hashes de los tres scripts JS permanecían sin cambios durante la corrección final del timeout, por lo que no se repitieron sus chequeos de sintaxis. `git diff --check` se comprobó también después de ese cambio. Estos chequeos no ejecutan los eventos del navegador.

Entorno de dependencias observado en `.venv`: MCP 1.30.0, Pillow 12.3.0, argon2-cffi 25.1.0 y Pydantic 2.14.4.

## Controles contrastados con pruebas ejecutadas

### Autenticación y autorización HTTP

- Registro valida datos y contraseña, normaliza correo, conserva `email_verified=false` e ignora ID, rol y verificación que el cliente intente aportar. No permite convertir el perfil estudiante/finder en personal responsable.
- Argon2id y parámetros mínimos se comprueban sobre el hash guardado. Los tokens de sesión son aleatorios, tienen TTL y solo se persiste su SHA-256; logout y expiración invalidan el acceso.
- Errores de login son genéricos para usuario desconocido, contraseña errónea o correo malformado. Límites persistentes por correo y cliente se prueban entre instancias, con IP distinta y sin reiniciar el presupuesto al autenticar otra cuenta.
- Las respuestas HTTP de registro no devuelven el token de sesión en JSON. La cookie observada tiene `HttpOnly` y `SameSite=Strict`.
- Rutas de reportes y fotografías requieren sesión. `X-Demo-Role: custodian` no otorga acceso anónimo ni privilegios de revisión en el servidor real.
- POST exige Origin válido y CSRF de la sesión. Falta de CSRF, token no ASCII y ausencia de Origin son rechazadas. La regresión de CSRF comunicada por revisión devuelve 403, no error 500.
- Solo el responsable provisionado puede aprobar/devolver. El reportante no puede leer la evidencia privada de una reclamación ajena. Las pruebas HTTP completan aprobación y devolución con un responsable real de prueba.
- La CLI usa `getpass` y no imprime contraseñas. La regresión nueva confirma que, sin indicar ruta, crea en `var/app.sqlite3` y no en la base de demo.

### Fotografías y almacenamiento

- Subida requiere propietario del reporte o responsable y reporte abierto. Otro miembro no puede subir, aunque puede consultar fotografías del reporte autenticado: la privacidad implementada es respecto al público anónimo, no exclusividad del propietario.
- JPEG/PNG/WebP se decodifican y recodifican a JPEG, sin confiar solo en MIME. Los tests rechazan SVG/no imagen, formato declarado incorrecto, truncamiento, tamaño excesivo, píxeles excesivos y advertencias de descompresión.
- Recodificación elimina EXIF/ICC y aplica orientación. Rutas opacas, archivos 0600 fuera de web, rechazo de traversal y symlinks y ausencia de rutas físicas en las respuestas se comprueban con datos ficticios.
- El máximo de tres fotos se prueba con dos subidas concurrentes; fallo de inserción limpia archivo y metadatos.
- Por HTTP se comprobó que la URL no responde a anónimos y devuelve JPEG con `Cache-Control: no-store` a otro miembro autenticado. El reporte del propietario incluye la fotografía y `can_manage` no se concede al tercero.

### MCP y coincidencias

- Las pruebas MCP realizan **subproceso stdio real**, inicialización, descubrimiento y llamadas mediante el SDK. No son una emulación de endpoints HTTP ni una lista de herramientas escrita en Markdown.
- Solo se exponen `search_candidate_reports` y `get_report_for_matching`, con actor y fuente fijados por el backend. Se rechazan actor falsificado, límites inválidos, candidato ajeno a lo recuperado y herramienta de devolución inexistente.
- La conexión es de solo lectura y se revalida usuario/disponibilidad. La salida no contiene identidad, correo de cuenta, contraseña, evidencia privada, `storage_name` ni rutas de disco en las comprobaciones con datos señuelo.
- El pipeline se prueba con **MCP real y respuestas del modelo explícitamente simuladas**, además de un proveedor de imagen de prueba. Se comprueba esquema estricto, IDs permitidos, duplicados, campos de acción extra, JSON malformado, descarte de similitud baja, persistencia, permisos, reintento y cola limitada a tres ejecuciones totales.
- La imagen de prueba se reduce a un máximo de 640 píxeles y no se almacena en la respuesta pública de la ejecución. Roles de extractor y comparador usan instrucciones distintas. Ninguna salida del modelo cambia reportes ni reclamaciones en el caso integrado.
- Indisponibilidad del modelo devuelve error controlado sin perder el reporte ni crear un run; sin candidatos no se hace una llamada al modelo. El endpoint de estado se comprueba como metadatos con caché, no como prueba de inferencia.
- La corrección final introduce `_bounded_mcp_context` con `asyncio.wait_for` y timeout de 30 segundos sobre toda la recuperación MCP. `test_stalled_mcp_times_out_and_releases_queue_capacity` sustituye el contexto por una coroutine bloqueada y usa 0.01 segundos: cuatro intentos sucesivos —más que las tres plazas— terminan `failed`, no generan sugerencias ni llamadas al modelo y confirman cancelación/liberación. Esta prueba no se presenta como un proceso MCP malicioso real; los otros tres tests MCP sí usan stdio real.

## Dictamen técnico

**QA aprobado para la batería integrada de 62 casos, la comprobación de sintaxis observada y las 9 pruebas de coincidencias repetidas tras el último ajuste exclusivo del prompt, sin fallos bloqueantes nuevos detectados en el alcance probado.** Esto permite al coordinador integrar el cambio local; no equivale a aceptación humana, auditoría exhaustiva ni aprobación de un despliegue público.

Los dos hallazgos de revisión ya están contemplados en el contenido validado: CSRF no ASCII rechazado con 403 y default de CLI alineado con la base de aplicación. Se mantienen las decisiones de revisión sobre cuentas sin correo verificado, fotografías compartidas con miembros y ejecución del servidor solo en loopback.

## Límites y pendientes que no se dan por cerrados

- Este rol no ejecutó CUA ni una inferencia real de Gemma/Ollama. El coordinador informó después una inferencia real completada y conservó `docs/evidence/multimodal-live.json`; QA comprobó que existe y es JSON con claves de estado/resultado, pero no se atribuye esa inferencia ni certifica por su cuenta la calidad del modelo. La nueva corrida visual posterior al ajuste de prompt queda a cargo del coordinador. **Los mocks no prueban disponibilidad o calidad semántica del modelo instalado.**
- No se demuestra inmunidad universal a Prompt Injection, probabilidad calibrada de propiedad ni exactitud de coincidencias. Los niveles son orientativos y la entrega sigue requiriendo revisión humana.
- Se probaron controles concretos HTTP, pero no una auditoría de seguridad completa, pruebas de carga, fuzzing, cobertura cuantitativa o escenarios de múltiples procesos de servidor.
- El servidor usa HTTP en loopback y cookie sin `Secure` para ese entorno. HTTPS y cookie Secure son necesarios antes de una publicación externa; no se da por desplegado en producción.
- No se completan verificación de correo/identidad institucional, recuperación de contraseña, correo de avisos o multitenancy.
- La recuperación completa de contexto MCP tiene ahora timeout de 30 segundos, comprobado con la coroutine bloqueada de la regresión. Las llamadas al modelo tienen timeout individual de 120 segundos; no existe un presupuesto total único para todas las llamadas secuenciales. El servicio asume un único proceso propietario. No se ejecutó un subprocess MCP malicioso que ignore cancelación.
- La UI fue revisada por lectura y sintaxis, no mediante interacción de QA. Las pruebas visuales y de carga de archivos en navegador del coordinador no se atribuyen a este informe.

## Huella del contenido revisado

SHA-256 observados al cerrar la inspección (los cambios de UI posteriores requieren volver a comprobar el archivo afectado):

```text
campus_recupera/app_server.py 0349ac2ae3a5aab522c3541af8c86834866043bfe058ecf4ec068d0f14dc94d0
campus_recupera/auth.py 191db337687d7d45810dacff4f04092a132c72f3d6e45b052ce3d28a81366c5a
campus_recupera/media.py 5929d28e3b1fb3958b0605f36a559b1e3b35cbc655770c5d54dca7c916406f76
campus_recupera/manage.py 0e1426e3e99b4bf606fbb8a60f1e04f500b2179ad02b2ce3cd1f85a74ba6aa7e
campus_recupera/matching.py 90a0663b09c345dd28072bd14c4e20258cb2c81400e01b426e300df17cc0e1c4
campus_recupera/mcp_server.py c0c35354f2a9400ae8e4f3ec3b10730f3dc0147b88d00322b33dc0067363ad56
campus_recupera/web/app.js 78fa1c3985596c065a60ede12b29740d58fba855fd3a570499b14d0e0dbb8ad6
campus_recupera/web/home.js 0f26e3fda90b4bcc7e904be3474aa7f2cea166a63988c282ae6ea89700adfe51
campus_recupera/web/auth.js c45b82ef20469aebd735b46fce217b5c40e21b1bd5dabf812478409375c6eb11
```

Este rol solo escribe este informe de QA; no altera la base persistente del usuario, no crea cuentas personales, no usa fotografías personales y no hace commits.


## Adenda — ajuste exclusivo del comparador después de la inferencia del coordinador

El coordinador comunicó que la inferencia real previa produjo una coincidencia esperada, pero usó una afirmación sobre fotografías idénticas y el marcador `unknown` como diferencia. Esta observación de calidad pertenece a su ejecución, no a una llamada de este QA. Ajustó únicamente `COMPARATOR_PROMPT` para exigir español, impedir afirmar identidad de imágenes cuando el comparador solo recibe atributos extraídos y usar `differences: []` sin diferencias observables en lugar de marcadores.

QA leyó las nuevas instrucciones. Como comprobación de alcance, se sustituyó **solo en memoria** el nuevo fragmento por su versión anterior y se recalculó SHA-256: coincidió con el hash de `matching.py` validado en la suite de 62 casos. Resultado de la comprobación: `SOLO_CAMBIO_PROMPT_DESDE_SUITE62 True`. No se alteró el archivo durante esta comparación.

Tras ese ajuste se ejecutó:

```sh
.venv/bin/python -m unittest discover -s tests -p test_matching.py -v
```

Código de salida **0**; resumen literal:

```text
Ran 9 tests in 5.740s

OK
```

Las nueve pruebas incluyen pipeline con MCP real/modelo simulado, esquemas/IDs, persistencia/permisos, cola y timeout. `git diff --check` continuó sin diagnósticos. No se repitió toda la suite al cambiar solo instrucciones del comparador y no se suman estos nueve casos a los 62. La huella de `matching.py` en el bloque anterior ya corresponde al prompt actualizado.

Esta regresión confirma que el cambio no rompe los contratos comprobados; no evalúa si el LLM obedecerá siempre la nueva redacción o producirá mejores explicaciones. Esa evaluación necesita la corrida real posterior del coordinador y más casos etiquetados.


## Adenda — sincronización de Coincidencias tras la carga inicial

El coordinador comunicó un caso visual reproducido en CUA: al abrir «Coincidencias» antes de que terminara la carga inicial, el selector recibía un reporte, pero el área de resultados conservaba el estado vacío anterior. Aplicó una línea al final de `load()`, después de actualizar los datos y renderizar los controles:

```js
if(state.view==='matches')await openMatches(state.matchSource);
```

QA inspeccionó el contexto del cambio y verificó su alcance por hash: quitar **solo en memoria** esa línea con su indentación y salto de línea reproduce exactamente el SHA-256 anterior de `app.js`. La función solo vuelve a sincronizar Coincidencias cuando esa vista está activa, después de que sus datos ya estén disponibles. No modifica backend, sesiones, fotos, MCP ni permisos.

Se ejecutó independientemente `node --check campus_recupera/web/app.js`: salida **0**, sin diagnóstico. Se comprobó `git diff --check` sin incidencias. La huella de `app.js` del bloque anterior ya está actualizada; los seis módulos de backend de esa huella siguen sin cambios respecto al cierre postprompt.

El coordinador informó que repitió el clic rápido tras recargar y observó el estado correcto «Una pista puede conectar todo»; esa interacción de CUA se atribuye a `/root`, no a QA. La nueva búsqueda real iniciada en UI estaba en curso cuando se recibió el encargo de esta adenda; no se certifica su resultado aquí.

No se repitió unittest por este cambio de sincronización de interfaz ni se añadieron casos que reflejen únicamente la línea implementada. El último resultado integrado permanece 62 pruebas; después se comprobaron las 9 de coincidencias por el ajuste exclusivo del prompt. Esta adenda aporta inspección, hash y sintaxis sobre la corrección de UI, y mantiene el límite de no haber ejecutado personalmente un navegador de QA.
