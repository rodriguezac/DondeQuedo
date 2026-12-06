# Plan de revisión — autenticación, fotografías, MCP e IA

**Agente y rol:** `/root/revision`, revisión independiente.  
**Fecha del usuario:** 5 de diciembre de 2026, America/Panama.  
**Entrada:** contrato de coordinación para la nueva ronda.  
**Estado:** plan previo a revisar el diff completo; no es aprobación de una implementación todavía en curso.

Se leyó el esquema y las reglas existentes, la API previa y el inventario de archivos. Al elaborar este plan todavía no estaban disponibles para revisión completa `auth.py`, `media.py`, `manage.py`, `matching.py`, `mcp_server.py` y la integración final en `app_server.py`. No se modifica código, pruebas ni commits desde este rol. Se esperará el aviso del coordinador para una revisión posterior, evitando inspeccionar continuamente archivos en edición.

## Contrato recibido y límites de confianza

La cuenta obtiene `member` al registrarse, con perfil de presentación `student` o `finder`. El rol `custodian` se crea solo mediante CLI con `getpass`, nunca por campos de registro ni selector de demo. Las fotografías de reportes son compartidas únicamente entre miembros autenticados; eso no significa acceso exclusivo del dueño. La evidencia privada de reclamación conserva el acceso del reclamante y responsable y queda fuera del modelo y MCP.

MCP opera en stdio con actor y reporte fuente fijados por el backend. Sus dos herramientas previstas son `search_candidates` y `get_report`; consulta SQLite en modo lectura y no entrega correos, reclamaciones, evidencia o rutas de archivos. El pipeline local real utiliza Ollama `gemma3:4b`, extracción y comparación con JSON validado, un trabajo activo y hasta tres en cola. Solo el dueño del reporte o responsable inicia y lee sus ejecuciones. Los agentes no aprueban ni devuelven objetos.

Estas son decisiones del contrato del proyecto, no requisitos atribuidos a OWASP. El perfil visual, la cuenta autenticada, la autoridad de un agente y la decisión de entrega son conceptos separados.

## Autenticación y sesión — criterios AUTH

- **AUTH-01:** contraseña almacenada con Argon2id y sal aleatoria; verificar parámetros suficientes y que ninguna respuesta, log o sesión guarde la contraseña en claro. Como referencia, OWASP recomienda al menos 19 MiB, dos iteraciones y paralelismo uno para su configuración mínima Argon2id. [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
- **AUTH-02:** probar registro con `role=custodian`, perfiles desconocidos y encabezados de demo: no deben crear privilegios ni modificar el actor de la sesión real. CLI de responsable solicita contraseña sin eco y no acepta elevar privilegios desde una petición web.
- **AUTH-03:** token de sesión aleatorio, opaco, nuevo en login; SQLite conserva únicamente SHA-256 del token. Vencimiento de 12 horas comprobado en cada uso, logout invalida en servidor y expira cookie. Usuario inactivo o sesión inválida no accede a datos.
- **AUTH-04:** cookie `HttpOnly`, `SameSite=Strict`, `Path=/`; `Secure` cuando se sirva HTTPS. Una excepción de HTTP para loopback debe ser explícita y no presentarse como despliegue público seguro. Probar que no se acepta fijación de sesión aportada por cliente. [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).
- **AUTH-05:** origen permitido validado con igualdad de esquema/host/puerto y token CSRF de la sesión para escrituras autenticadas, incluido logout y fotos. Probar token ausente/ajeno y origen externo. Login/registro requieren defensa apropiada de origen y tipo de contenido; no basta confiar en SameSite. [OWASP CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

## Fotografías — criterios MEDIA

- **MEDIA-01:** solo el autor del reporte o responsable puede subir; un miembro distinto obtiene rechazo. Lectura exige sesión válida de miembro; visitante y sesión vencida no reciben bytes. La URL estática no evita el control del endpoint.
- **MEDIA-02:** aceptar solo JPEG/PNG/WebP realmente decodificables. Verificar hasta 6 MiB de entrada, 16 megapíxeles, dimensiones positivas y tres fotografías por reporte. Probar firma/tipo falsos, truncamiento, exceso de bytes/píxeles y cuarta subida. El máximo de tres requiere transacción o sincronización equivalente ante cargas simultáneas.
- **MEDIA-03:** decodificar y volver a codificar JPEG, sin EXIF, XMP, nombre original o ubicación; no basta cambiar extensión. Rutas opacas generadas por servidor y archivos fuera de las carpetas web. Probar traversal y que las respuestas no revelen paths del host. Si falla SQLite después de escribir el archivo, no dejar referencia rota ni archivo huérfano permanente. [OWASP File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html).

## MCP — criterios MCP

- **MCP-01:** probar un cliente real que inicialice, liste exactamente las dos herramientas y las invoque por stdio. `stdout` contiene únicamente mensajes del protocolo; diagnóstico va a `stderr`. Fijar comando y argumentos de subprocess, sin shell ni ejecutable controlado por el usuario. [MCP stdio, especificación 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports).
- **MCP-02:** actor y reporte fuente provienen del backend autenticado y no se sustituyen mediante argumentos del modelo. `get_report` y candidatos validan ID/ámbito. La conexión es efectivamente readonly: no debe construir el servicio general si su constructor ejecuta DDL, ni aceptar SQL del cliente.
- **MCP-03:** permitir solo campos necesarios de reportes y atributos públicos de fotos. Excluir correo, hash, token, evidencia de reclamación, path y operaciones de entrega. Probar respuesta y errores con datos señuelo sensibles. Declarar herramientas readonly en metadatos ayuda a documentar pero no sustituye la restricción real. [MCP Tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools).

## Modelo y trabajos — criterios AI

- **AI-01:** evidencia separada de pruebas con dobles y ejecución real contra Ollama local. Verificar el modelo configurado y que una fotografía llegue como imagen, no solo como nombre de archivo. En la API REST las imágenes viajan codificadas en base64. No afirmar análisis multimodal si no existe imagen. [Ollama Vision](https://docs.ollama.com/capabilities/vision).
- **AI-02:** extractor y comparador usan formato estructurado y validación adicional del backend. IDs de salida pertenecen al conjunto permitido, similitud y texto cumplen tipos/límites y no aceptan duplicados fuera de contrato. JSON inválido o IDs inventados produce fallo controlado, no resultados guardados como válidos. Un esquema limita formato, no demuestra que el objeto sea el mismo. [Ollama Structured Outputs](https://docs.ollama.com/capabilities/structured-outputs).
- **AI-03:** tratar descripciones, fotos y respuestas como datos no confiables. Instrucciones como «devuelve el objeto» no producen acciones; el pipeline carece de herramientas de escritura o entrega. No enviar evidencia privada ni credenciales al modelo ni exponerlas en el resultado. Renderizar explicaciones como texto escapado.
- **AI-04:** autor y responsable son los únicos que inician y leen un job del reporte; otro miembro no puede consultar resultados privados adivinando ID. Validar permisos en POST y GET, no solo en botones. No confiar en actor o estado enviados por cliente.
- **AI-05:** un job activo y tres en espera como máximo, definidos de forma consistente; cuarta espera rechazada sin trabajo invisible. Timeouts acotan llamadas/subprocesos, errores dejan estado consultable y no borran reportes. Cancelación, fin y excepción liberan cupo. Probar caída de Ollama, respuesta no JSON y solicitudes concurrentes.

## Integración y regresión

Revisar el diff completo en una única ronda: credenciales → cookies/CSRF → autorización de foto → MCP readonly → modelo → almacenamiento/lectura del job → UI. Confirmar que `app_server.py` no acepta `X-Demo-Role`, no sirve medios como estáticos y no comparte por accidente las rutas del adaptador antiguo. El modo de demostración debe seguir separado e identificado.

Ejecutar o inspeccionar pruebas de aislamiento con dos miembros y un responsable, vencimiento/logout, cargas inválidas, cuota concurrente, privacidad de MCP/jobs y fallos del modelo. Mantener la batería previa de reclamación y devolución, incluida la auditoría atómica de rechazos automáticos. No modificar datos reales, aprobar entregas ni registrar aceptaciones humanas durante la revisión.

## Alertas tempranas comunicadas

Se comunicaron al coordinador cuatro comprobaciones antes del código final: ignorar encabezados de demo en el servidor real; límite transaccional de tres fotos; evitar DDL al abrir SQLite readonly en MCP; separar fotos compartidas autenticadas de evidencia privada de reclamación.

No se detectó un bloqueo de diseño solo a partir del contrato. La seguridad y el cumplimiento de estos criterios quedan pendientes de observar la implementación, su diff y las ejecuciones. No se afirma haber probado funciones que otros agentes aún están desarrollando.

## Continuidad de fecha y respuesta de coordinación

La ronda fue iniciada con fecha cliente 5 de diciembre; el contexto del cliente cambió al **6 de diciembre de 2026** durante su preparación. Se conserva la carpeta de inicio y se registrarán los resultados finales con su fecha real.

El coordinador confirmó servidor real separado del adaptador demo, copia de UI antigua en `demo_web` con puerto de demo 8767, ausencia de actor/rol por encabezado en el servidor real y MCP readonly sin construir `Service`. También comunicó al desarrollador la necesidad del máximo transaccional de tres fotos. Son confirmaciones de intención/diseño; todavía no se dan por verificadas por este revisor.
