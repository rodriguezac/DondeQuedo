# AI Development Log


## Registro 001 — 4 de diciembre de 2026

**Solicitud humana:** consultar Teams, leer «Proyecto Final - IA + multiagentes para acelerar ciclo DevSoft» y comenzar el proyecto con el tema de objetos perdidos y encontrados.

**Agente ejecutor:** Codex, agente único en este chat. No se ejecutaron subagentes independientes en esta iteración. La estudiante mantiene la dirección y validación final.

**Fuentes:** tema y outcome previamente preparados; asignación visible en Teams; lectura visual de una página del adjunto DSaIA-ProyectoFinal-1GS242.pdf. No se afirma haber leído los 16 laboratorios. No se realizaron entregas ni mensajes al profesor.

**Herramientas efectivamente usadas:** interfaz nativa de Microsoft Teams para lectura; terminal para archivos, Python, pruebas y Git. Se consultó disponibilidad del conector Teams, que no estaba instalado; la lectura se completó mediante la aplicación abierta. No se integró un servidor MCP propio ni un proveedor de LLM en el producto.

**Decisiones:** conservar tema y arquitectura original; dividir agentes de desarrollo y agentes del producto; iniciar por el dominio transaccional y API local con SQLite; elegir plazo conservador del 14 de diciembre ante discrepancia con el PDF. No inventar resultados de IA, uso de agentes múltiples ni porcentajes de aceleración.

**Cambios:** documentación de consigna, outcome, API, modelo, reglas, arquitectura, backlog y roles; implementación de reportes, reclamaciones, revisión y devolución; permisos, auditoría, pruebas y demo.

**Validación ejecutada:** `python3 -m unittest discover -s tests -v`: 16 pruebas aprobadas. `python3 -m campus_recupera.demo`: flujo ficticio completado, reporte final `returned`. Las pruebas HTTP iniciaron un servidor en loopback con puerto efímero y base temporal. No hubo pruebas de IA ni interfaz.

**Correcciones durante el trabajo:** se corrigió la ruta de escritura de un comando que no creó archivos al usar un directorio incorrecto; se cerraron las respuestas HTTP de error de las pruebas para evitar advertencias de recursos; la fecha de negocio se ajustó a America/Panama. No se omiten estas incidencias como evidencia del proceso.

**Intervención humana pendiente:** revisar alcance, aclarar fechas con el profesor cuando corresponda, relacionar contenidos de laboratorios y escoger acceso al proveedor de IA. No se registran aprobaciones que la estudiante no haya dado.

**Límites:** sin frontend, fotos, autenticación real, IA generativa en ejecución, MCP propio, correo, revisión independiente o despliegue. Git es local; issues y revisión son documentos locales, no tickets o PR publicados.

**Medición:** no se midió una línea base humana ni una comparación controlada; no se afirma un ahorro porcentual.

## Formato para próximas ejecuciones

Fecha y issue; agente real y rol; entrada y objetivo; archivos/salidas; herramientas; decisiones; validación y resultados; fallos/correcciones; intervención humana; tiempo medido si existe; límites y próximo paso. Registrar por separado autor, revisor y QA cuando sean agentes independientes.


## Registro 002 — 4 de diciembre de 2026

**Solicitud humana:** levantar la demo para verla y aclaración de que debe ser una página web.

**Ejecutor:** un agente Codex. Se aplicó el flujo Sites en modo local para preparar y comprobar la interfaz. No se desplegó ni creó un Site remoto.

**Implementación:** HTML/CSS/JavaScript sin dependencias ni recursos externos; catálogo con ilustraciones de categoría, búsqueda y filtros; formulario de reportes; reclamación con evidencia privada; panel responsable con aprobación, rechazo y confirmación de devolución. Nuevo listado de reclamaciones por actor. Adaptador demo separado de la API con tokens; tres identidades simuladas. Datos ficticios persistidos en base de demo, excluida de Git.

**Validación:** 21 pruebas automatizadas aprobadas; `node --check` correcto. Navegador: se reclamaron los audífonos con evidencia ficticia, se cambió al perfil responsable, se aprobó y registró devolución; estado final `returned`. Se publicó un reporte ficticio de paraguas y se encontró por búsqueda. Se regresó a inicio y se dejó la pestaña abierta. Sin errores o advertencias de consola observados. Captura: `../CampusRecupera_Demo.jpg` desde la raíz del repositorio.

**Incidencia de comprobación:** un selector de etiqueta exacta no encontró la categoría; se inspeccionó el DOM y se continuó con el combobox por su nombre accesible. No requirió cambios de comportamiento del producto.

**Límites actuales:** IA generativa, agentes independientes, fotografías, MCP, correo, autenticación real y despliegue siguen pendientes. Se comprobó la interfaz en el tamaño disponible del panel, no una matriz completa de dispositivos. No se inventan porcentajes de aceleración ni aprobación de terceros.


## Registro 003 — 4 de diciembre de 2026

La estudiante eligió **DóndeQuedó** como nuevo nombre y solicitó únicamente ese cambio. Se actualizaron marca visible, monograma, título de pestaña, README, nombre del proyecto en metadatos y mensajes de inicio. Se conservaron rutas internas y datos. Verificación: HTML servido por la demo con nombre nuevo. Sin cambios de reglas ni funciones.

## Registro 004 — 4 de diciembre de 2026

**Solicitud:** añadir página principal con hero e información del proyecto usando siete referencias visuales aportadas por la estudiante: minimalismo con acentos maximalistas y atractivo Gen Z.

**Trabajo:** inicio editorial en `/` y aplicación en `/app`; titular grande con serif cursiva, collage fotográfico original transparente, figuras geométricas, colores azul eléctrico/naranja/amarillo, explicación del problema, pasos, reportes recientes desde la API y preguntas frecuentes desplegables. Enlaces directos a pérdida, hallazgo y detalle; enlace de vuelta al inicio desde la aplicación.

**Herramientas:** Sites en flujo local, image_gen integrada para el collage, Python y JavaScript para implementación, navegador para verificar. Prompt, procedencia y archivo del recurso registrados en `docs/DESIGN.md`. Las imágenes de referencia se usaron como inspiración, no se publicaron como recursos de la web.

**Validación real:** 21 pruebas aprobadas, incluidas las nuevas rutas en la prueba existente de recursos. `node --check` correcto para ambos scripts. Navegador: «Perdí algo» abrió formulario con `lost`; «Encontré algo» con `found`; un reporte de la portada abrió su detalle; la pregunta de privacidad desplegó su respuesta. Se revisaron anchos de 390 y 1440 píxeles; se corrigió el desbordamiento de los elementos decorativos. Sin errores/advertencias de consola observados. Capturas `../DondeQuedo_Inicio.jpg` y `../DondeQuedo_Inicio_Movil.jpg` desde la raíz del repositorio. Se restableció el tamaño del panel y se dejó el inicio abierto.

**Límites:** la portada no completa IA generativa, MCP, autenticación real ni fotografías de reportes. La imagen generada ilustra el hero y no representa reportes reales. Sin despliegue remoto ni datos publicados. Se mantiene la demo en loopback.


## Registro 005 — 4 de diciembre de 2026

**Solicitud:** aplicar el mismo estilo de la página principal a los otros perfiles.

**Trabajo:** se reemplazó el estilo verde anterior por la identidad editorial de la portada en todas las vistas internas. Marca y navegación unificadas; títulos con serif cursiva, fondo blanco, azul/naranja/amarillo; catálogo, filtros, tarjetas, formularios, reclamaciones, información, estados y panel del responsable. Reutilización del collage original. Textos adaptados al rol y hallazgo preseleccionado al reportar desde comunidad. No se modificaron datos ni permisos del backend.

**Verificación:** `node --check` correcto y 21 pruebas automatizadas aprobadas. Navegador: estudiante con su catálogo; comunidad con formulario de hallazgo y su bandeja vacía; responsable con evidencia, estados y botones de revisión; página informativa y formulario comprobados en móvil. Anchos revisados de 390 y 1440 sin desbordamiento horizontal; sin errores/advertencias de consola. No se aprobaron, rechazaron ni devolvieron objetos durante esta comprobación visual. Se restableció el tamaño del panel y quedó abierto el perfil responsable.

## Registro 006 — 5 de diciembre de 2026 — laboratorios y primera ronda multiagente real

### Solicitud y decisiones humanas verificadas

La estudiante pidió completar los tres primeros pendientes: revisar los 16 laboratorios, ejecutar agentes con roles separados de análisis/desarrollo/revisión/QA y registrar aportes y decisiones. Aclaró que los laboratorios estaban abiertos en Teams. Se mantuvieron sus decisiones previas: tema de objetos perdidos/encontrados, nombre DóndeQuedó y estilo visual consistente. No se registran aprobaciones de código, comandos, commits o entrega final que ella no haya dado.

### Lectura de fuentes del curso

El coordinador recuperó las guías docentes de Teams y aprovechó copias existentes de seis laboratorios. La copia nueva del Lab16 coincidió por hash con la disponible. Se conservaron **16 PDFs, 112 páginas**, con inventario y SHA-256 en `docs/course/sources-manifest.json`. Solo las guías docentes se incorporan como fuentes: no se incluyen calificaciones o entregas personales de la estudiante. Durante la navegación se descargó incidentalmente un adjunto personal de reflexión del Lab4 al estar colapsados sus recursos; no se utilizó ni incorporó al análisis, y se corrigió la selección para tomar solo «Reference materials».

/root leyó íntegramente las guías 1 y 2. /root/analisis leyó íntegramente las otras catorce a partir del texto extraído por página; cuatro notas conservan esa lectura y sus límites. /root consolidó el [mapa de aplicación](course/LABORATORIOS.md). Revisar fuentes y elegir conceptos no equivale a ejecutar los 16 ejercicios ni a instalar todas sus herramientas.

### Agentes y aportes reales

- **/root/analisis — análisis:** inspeccionó requisitos y código, propuso auditoría por rechazo automático y definió AN-CA-01…08. También analizó las catorce guías asignadas con referencias por página. Informe de ronda `agents/runs/2026-12-05/analysis.md` y notas en `course/notes/`.
- **/root/revision — revisión:** reprodujo R-01 (fechas compactas/de semana fuera del contrato) y R-02 (enlace profundo de un objeto fuera del listado inicial de 100). Tras desarrollo revisó el diff y ejecutó 25 pruebas. Informes `review-initial.md` y `review-final.md` en la carpeta de la ronda.
- **/root/qa — QA:** ejecutó baseline independiente de 21 pruebas y validación final de 25, comprobó criterios y hashes del código y sintaxis de los dos scripts JS. Informes `qa-baseline.md` y `qa-final.md`. Su revisión documental de fuentes se registra aparte cuando termina.
- **/root/desarrollo — desarrollo:** implementó fecha ASCII estricta YYYY-MM-DD y un evento claim.rejected_on_return por cada pendiente rechazada automáticamente. Añadió cuatro pruebas de regresión y ejecutó 25. Informe `development.md`.
- **/root — coordinación e integración:** acceso de lectura a Teams, recuperación de fuentes, selección del alcance técnico, encargos por rol, contraste de informes, mapa, actualización documental y commits locales. Los agentes escribieron informes separados; solo desarrollo modificó los tres archivos de código/pruebas asignados.

### Decisiones técnicas, correcciones y alcance

Se eligió una mejora pequeña para demostrar el ciclo con resultados: resolver R-01 y completar la auditoría que análisis detectó. La fecha conserva calendario y no futuro; el evento automático conserva actor/ID/acción/fecha, excluye evidencia privada y se integra en la misma transacción. Si falla la segunda escritura de auditoría, la prueba demuestra rollback completo de reports, claims y audit. R-02 se dejó expresamente fuera de alcance y se abrió como CR-020; no se afirma corregido.

Esta elección técnica corresponde al coordinador dentro de la autorización de la estudiante. Las aprobaciones del revisor y QA son **aprobaciones técnicas de esos agentes**, no aceptación humana final.

### Resultados observados

Baseline QA: **21 pruebas OK**, 3.235 s reportados por unittest. Desarrollo: **25 OK**, 3.268 s. Segunda revisión independiente: **25 OK**, 3.264 s. QA final: **25 OK**, 3.325 s. Los informes guardan comandos y alcance; no se repiten como si fueran cuatro baterías distintas ni se suman para inflar el número de casos. Sintaxis de app.js y home.js correcta y diff sin incidencias de formato. Las pruebas usaron bases temporales, sin modificar la demo persistente.

La [trazabilidad](agents/runs/2026-12-05/TRACEABILITY.md) relaciona criterios, implementación, pruebas, traspasos y límites. No se conservó una ejecución roja previa de los nuevos tests: no se afirma TDD rojo/verde. Los tiempos son del runner; no se midió una línea base humana ni un porcentaje de aceleración del trabajo.

### Lo que esta ronda no completa

No integra IA generativa ni agentes dentro del producto, servidor MCP propio, skill propia portable, fotografías, autenticación real, correo, n8n, modelo Ollama offline, agente cloud, PR remoto, CI/artefacto o despliegue. El mapa distingue aplicado/parcial/propuesto. No se enviaron mensajes al profesor, no se hizo entrega en Teams y no se creó repositorio remoto.

### Cierre documental e integración de la ronda

QA contrastó 16 fuentes y 112 páginas reales, sus 16 hashes, texto no vacío en cada página y 44 destinos de enlaces locales sin roturas. Revisó que el mapa y los estados no declaren implementadas las integraciones pendientes y que README, roles, backlog y este registro sean coherentes. Evidencia en `agents/runs/2026-12-05/course-qa.md`.

La integración local quedó en la rama `feat/labs-multiagent-evidence`; commits de criterios/baseline, implementación y revisión/QA registrados en `agents/runs/2026-12-05/INTEGRATION.md`. El coordinador ejecutó los commits con identidad de agente. Confirmó que los hashes de código/pruebas coinciden con los validados por QA y reinició la demo propia para cargar la corrección; salud `ok`, IA de producto todavía deshabilitada. No hubo merge a main ni publicación remota.

## Registro 007 — 5–6 de diciembre de 2026 — cuentas, fotografías e IA/MCP

**Solicitud humana:** implementar inicio de sesión real y permisos, fotos privadas, modelo multimodal, herramientas MCP y coincidencias explicadas. La estudiante pidió continuar el trabajo existente; se mantuvo DóndeQuedó y su estilo en portada y perfiles.

**Coordinación real:** `/root/desarrollo` implementó cuentas/medios/CLI y posteriormente la interfaz. `/root/analisis` asumió desarrollo especializado del pipeline IA/MCP y su documentación: no se presenta como revisor independiente de ese código. `/root/revision` revisó seguridad/backend; `/root/qa` comprobó la integración por separado. `/root` implementó servidor HTTP/pruebas HTTP, integró, resolvió hallazgos y verificó navegador e inferencia real. Encargos, resultados y límites en `agents/runs/2026-12-05/auth-photos-ai/`.

**Decisiones:** conservar demo ficticia separada (8767) y aplicación real (8765); cuentas nuevas en `var/app.sqlite3`; preferencia estudiante/comunidad sin privilegios; personal solo mediante CLI sin contraseña predeterminada. Se eligió Ollama ya instalado y Gemma3:4b con visión, local, para no necesitar una clave externa ni transferir fotos a un tercero. Se instaló `.venv`, SDK MCP oficial v1, Pillow y Argon2; dependencias registradas. La descarga inicial falló por DNS y el reintento oficial terminó correctamente.

**Implementación:** Argon2id y sesiones persistentes con token opaco hasheado, cookie HttpOnly/SameSite, CSRF y origen; fotos saneadas fuera del directorio web, acceso autenticado y límites transaccionales. Dos herramientas MCP stdio de solo lectura con actor/fuente fijados por servidor. Dos roles generativos con esquemas estrictos: extracción multimodal y comparación explicada; pipeline fijo, sin bucle autónomo ni facultad de aprobar/devolver. Fotografías de reportes compartidas dentro de la comunidad autenticada; evidencia de reclamación restringida y excluida de MCP/modelo.

**Correcciones basadas en evidencia:** revisión reprodujo CSRF no ASCII que daba 500 y discrepancia entre base predeterminada de CLI/app; ambos corregidos con regresiones. Se acotó contexto MCP a 30s y se probó cancelación/liberación de cola. CUA detectó una carrera al entrar a Coincidencias antes de terminar carga inicial; se recarga el estado de esa vista al recibir los reportes. Fotos verticales ajustadas para mostrarse completas. La consulta individual de detalle corrige el límite del catálogo inicial de 100 reportes.

**Validación automatizada:** QA ejecutó **62 casos aprobados**, además de sintaxis de tres scripts y diff check. Sus corridas intermedias de 60/61 no se suman como nuevas pruebas. MCP se probó mediante handshake/list_tools/call_tool reales; el modelo se simula explícitamente en unitarias. Tras ajustar únicamente el prompt, QA volvió a ejecutar los nueve casos del pipeline. Informes propios conservan comandos, tiempos y hashes.

**Inferencia real:** primera ejecución con Gemma3:4b, dos imágenes sintéticas de una botella azul con tapa negra/franja amarilla, MCP real y salida persistida: completada y candidato esperado recuperado. Evidencia `evidence/multimodal-live.json`. El resultado incluía un marcador «unknown» en diferencias y una afirmación sobre imágenes idénticas; se afinó el prompt para pedir diferencias concretas/vacías y limitar afirmaciones a atributos extraídos. La comprobación posterior en la interfaz se registra por separado. Este smoke no mide precisión, recall, inmunidad a inyecciones ni calidad en una población de objetos reales.

**Navegador:** cuenta ficticia en base QA aislada; login, logout, registro como comunidad, perfil correcto, subida de imagen y consulta con sesión comprobados. Vista de 390px sin desbordamiento horizontal; se restableció el viewport. Datos y credenciales QA no se incorporan al paquete. Las capturas usan datos sintéticos.

**Pendientes de alcance mayor:** verificación de correo/SSO, recuperación de contraseña, avisos, evaluación con casos etiquetados, métricas, despliegue/HTTPS, CI/remoto/PR, skill propia y presentación final. La aplicación actual es local. No hubo entrega ni mensajes en Teams, publicación externa ni aceptación humana atribuida a agentes.

**Cierre live posterior al ajuste:** búsqueda iniciada desde la web completada, candidato esperado, explicación en español basada en atributos y diferencias vacías. Evidencia `evidence/multimodal-ui-live.json` con digest de modelo/hashes de prompts y `evidence/matches-live.jpg`. La app principal se reinició en 8765 y se verificó la pantalla de acceso. La base QA fue independiente de la base de uso de la estudiante.

## Registro 008 — 6 de diciembre de 2026 — ciclo de cuenta, recuperación vinculada, evaluación y skill

**Solicitud humana:** evaluar IA con objetos parecidos/distintos/ambiguos, verificar correo y recuperar contraseña, notificar coincidencias/estados, vincular pérdida/hallazgo y medir recuperaciones, crear skill propia. Durante el trabajo la estudiante eligió conservar cuentas y añadir Google/Microsoft; pidió mayúscula/número, confirmación y mostrar/ocultar al crear contraseña. Se incorporaron al mismo alcance.

**Aportes reales y límites:** `/root/desarrollo` dejó extensiones de auth y mailer; `/root/analisis` dejó notificaciones, vínculos y métricas; `/root/qa` dejó el runner inicial de evaluación. Un límite temporal del entorno interrumpió sus turnos antes de sus pruebas/informes finales: **no se atribuye validación completa a esos tres turnos**. `/root` retomó e inspeccionó sus archivos, completó OAuth, HTTP, UI, política de contraseñas, corpus, ejecución de evaluación, pruebas y documentación. `/root/revision` sí completó después una revisión independiente usando la skill del proyecto y su verificador. Su informe está en `agents/runs/2026-12-06/lifecycle/review.md`.

**Decisiones y alcance externo:** correo local de desarrollo por defecto, `.eml` privado 600 fuera de web; implementación SMTP/TLS configurable. Google/Microsoft OIDC con code/PKCE/state/nonce/JWT y vinculación explícita, sin fusión por email ni promoción de rol. No había credenciales externas configuradas. No se crearon aplicaciones en consolas, se enviaron correos reales ni se afirmó SSO institucional. La guía `CONFIGURACION-CORREO-SSO.md` deja parámetros y pasos concretos para activarlos.

**Implementación:** tokens verify/reset hasheados, propósito/TTL/uso único transaccional, respuesta genérica y límites persistentes; reset revoca sesiones y tokens, sin auto-login. Password de 12–128 con mayúscula/número, confirmación HTTP+UI, mostrar/ocultar y reglas en vivo. Bandeja de avisos por destinatario con claves de evento idempotentes. Personal vincula pérdida del reclamante aprobado con hallazgo; la entrega cierra ambos, vínculo, auditoría y avisos en una transacción. Indicadores cuentan una recuperación por par, separan entregas sin pérdida vinculada y usan denominadores explícitos.

**Evaluación real:** corpus de seis pares y cinco imágenes técnicas sintéticas. Expectativas y hashes se fijaron antes de llamar al modelo. SHA256 manifiesto `1bccb87885c597ca9cd495cbc89e97c22c292eb04bbfcf7132617afd3a4a596b`. La primera corrida con Ollama/Gemma3+MCP reales completó seis casos: positivos 2/2, negativos con un falso positivo de tres y caso ambiguo con nivel medio; 5/6 cumplen niveles admitidos, cero errores de ejecución y sin mutaciones de reports/claims/audit/users observadas. No son fotografías naturales ni precisión poblacional.

Se añadió al prompt una instrucción más explícita sobre contradicciones distintivas y se repitieron los seis casos **sin cambiar expectativas**. El resultado siguió siendo 5/6; E02 continúa medium aunque etiqueta/tapa discrepan. Se conservaron ambos JSON completos `evidence/evaluation-2026-12-06.json` y `...-v2.json`; no se escondió ni reclasificó el fallo. La ambigüedad permitía none/medium de antemano; se informa que no hubo abstención, en lugar de describirla como certeza. El revisor no ejecutó esta inferencia; contrastó los archivos/hashes.

**Skill propia:** `.agents/skills/dondequedo-review/SKILL.md`, contratos en references y helper `verify_project.py --project`. Se aplicó skill-creator para escribirla, se validó su estructura y se ejecutó su script sobre el proyecto. El revisor recibió una solicitud realista de revisión de acceso/devolución y usó la skill; esto constituye uso real del artefacto propio, distinto de consultar skills de terceros. No se instaló globalmente ni modificó otros proyectos.

**Correcciones:** revisión reprodujo surrogate Unicode en email que provocaba 500 al hashear rate-limit; se corrigió codificación de digest sin cambiar hashes de texto válido. Regresiones de forgot genérico200/login401 y HTTP verificadas por root y revisor. También se corrigió el contador visual de entregas para no contar dos veces el par y se pospuso boot hasta DOMContentLoaded para cargar lifecycle.js antes de usar sus funciones.

**Validación automatizada:** 94 casos únicos aprobados; el verificador de la skill y revisor comprobaron también sintaxis JS y diff. Las dos regresiones ampliadas se reejecutaron tras corregir Unicode, sin sumarlas como casos adicionales. Un primer discovery detectó cuatro casos históricos duplicados por importar la clase TestCase en otro módulo; se corrigió el import y el conteo final excluye duplicados. Tests OAuth usan firmas RSA reales e intercambio/JWK simulado; SMTP usa transporte simulado y correo local real, no entrega externa.

**Navegador observado:** registro rechaza contraseña sin mayúscula; mostrar cambia tipo a text y ocultar vuelve a password; confirmación desigual queda inválida. Correo de prueba consumido con botón y email verificado. Cuenta responsable aprobó/vinculó/registró una entrega; ambas fichas cerradas y una sola recuperación en indicadores. Cuenta reclamante recibió avisos aprobado/devuelto, leyó uno y disminuyó contador. Datos ficticios en base QA aislada. Móvil390px sin overflow y viewport restaurado. Capturas en `evidence/`, sin contraseñas o enlaces secretos.

**Pendiente explícito:** activación y pruebas reales SMTP/Google/Microsoft, mejora del falso positivo E02 y evaluación representativa, recepción/reintentos de notificaciones externas, accesibilidad completa, despliegue/CI/remoto y presentación. No hubo mensaje o entrega en Teams ni aceptación humana atribuida a agentes.

## Registro 009 — 6 de diciembre de 2026 — entrega final

**Autorización humana:** completar accesibilidad, remoto/PR/CI/despliegue, arquitectura final y presentación de máximo cinco diapositivas y cuatro minutos. La estudiante pidió terminar el formulario abierto en Chrome y subir el proyecto con README. Se conservó la visibilidad pública que había seleccionado.

**Aportes:** desarrollo implementó utilidades de accesibilidad y preparador de demo aislada; análisis implementó ASGI/Docker/CI; revisión realizó revisión independiente, diagrama final y verificador. El coordinador integró, probó la web con CUA, corrigió fallos de nombres/regiones/encabezados/foco, produjo las cinco diapositivas y guion y creó el remoto y cuatro issues. Informes en `agents/runs/2026-12-06/final-delivery/`. Un límite de uso interrumpió la última vuelta del agente de desarrollo; sus pruebas originales se distinguen de la continuación del coordinador.

**Correcciones:** revisión detectó que el proxy compartía presupuesto de rate limit; se permite IP de cliente solo desde el proxy explícitamente confiable, que sobrescribe el encabezado. CUA detectó salida de foco modal y fallos axe: se corrigieron y se añadieron regresiones. Se conservan las incidencias históricas y resultados incompletos para revisión manual.

**Validación local:** verificador completo 112 pruebas Python; seis pruebas Node de foco/errores; sintaxis JS, manifiestos, skill, Compose y diff correctos. Imagen real construida y contenedor no root ejecutado en 8780; registro/login/reporte persistieron después de reinicio. Configuración Caddy validada. La demo separada en 8769 ejecutó IA real y persistió una sugerencia sobre objetos sintéticos. La presentación tiene cinco diapositivas, notas y guion de 3:40; sus cinco renders fueron inspeccionados.

**Publicación y límites:** remoto `https://github.com/rodriguezac/DondeQuedo`; código anterior y README ya subidos a main, mejora final preparada en `feat/final-delivery`. Los resultados del PR y CI remoto se registran después de su ejecución, sin atribuir aprobación humana a agentes. Google/Microsoft/SMTP siguen sin activar; no hay hosting HTTPS público ni entrega por Teams. Falso positivo E02 sigue abierto.

**CI remoto observado:** PR #5 publicado; ejecución 47723266061 completada en success: 112 pruebas Python (28.767s), seis Node y build/smoke de imagen aprobados. Se documenta por separado de las corridas locales. Evidencia en `agents/runs/2026-12-06/final-delivery/INTEGRATION.md`.

**Última corrección de reflujo:** CUA a 320 px detectó recorte del hero por tamaño mínimo de fuente/cuadrícula. Se ajustaron ambos y la etiqueta del collage; comprobación visual posterior sin recorte del contenido principal y axe sin infracciones. Las seis pruebas Node vuelven a pasar.

## Registro 011 — 13 de diciembre de 2026 — alineación con la guía original

**Dirección humana:** Angélica aportó el PDF original y pidió que el proyecto cumpla los criterios para aspirar a la nota máxima. El documento se leyó visualmente completo y se extrajo su texto; SHA-256 registrado en CONSIGNA.md.

**Hallazgos:** el PDF asigna 40 % al proyecto/evidencias y 60 % a presentación/respuestas, exige hasta cinco láminas y cuatro minutos, arquitectura original/final, cuatro entregables y AI Development Log. Define a la estudiante como directora. La fecha del PDF sigue discrepando con la consulta histórica de Teams; no se ha afirmado una extensión ni una entrega.

**Ejecución del agente:** actualizar consigna desde la fuente original; corregir nombre del curso a Tópicos Especiales II; consolidar criterios de aceptación y spec ai-log; retirar estados obsoletos de reglas/API/mapa de laboratorios; justificar tecnologías no utilizadas; preparar preguntas y ensayo. Se actualizó la presentación de cinco láminas conservando su diseño, haciendo explícita la dirección de Angélica y mostrando pruebas/CI entre cuatro entregables, además del AI Development Log.

**Límites:** no se modifica la evidencia de IA para mejorar artificialmente el resultado; E02 sigue abierto. La guía no detalla todos los parámetros de puntuación, que serán explicados antes de exponer. Ensayo, defensa, asistencia, confirmación de fechas y entrega en Teams requieren intervención de la estudiante; no se registran como realizados ni se garantiza una nota.

**Comprobación del cierre documental:** 112 pruebas Python aprobadas (26.864s), seis pruebas Node aprobadas, JavaScript y diff correctos. La presentación guardada conserva cinco láminas; se renderizaron e inspeccionaron completas y se sincronizaron los PNG del repositorio. Ollama respondió con Gemma3:4b instalado y capacidad de visión; esta consulta de metadatos no es una nueva inferencia.

## Registro 012 — 13 de diciembre de 2026 — navegación en todas las pantallas

**Dirección humana:** Angélica pidió aplicar el encabezado dinámico y el botón flotante de volver arriba en todas las pantallas.

**Apoyo del agente:** extraer el comportamiento compartido de app.js/styles.css a navigation.js/navigation.css, enlazar las cuatro plantillas y registrar los dos recursos públicos en el servidor. Se mantienen el estilo, la pausa de 400ms, el umbral de 80px y el soporte de teclado/movimiento reducido.

**Entorno:** el servidor anterior trabajaba desde una carpeta en Papelera. Se creó un entorno virtual en la carpeta actual, se detuvieron los dos procesos propios, se conservaron los datos privados mediante copia y quick_check de ambas bases y se reiniciaron app y demo desde el proyecto vigente. No se sobrescribió un directorio de datos local existente ni se incluyó var/ en Git.

**Validación:** cuatro pruebas estructurales, cuatro pruebas HTTP de aplicación y seis pruebas Node aprobadas; sintaxis de scripts y diff verificados. CUA recorrió portada, login/registro, recuperación/reset/verificación, perfiles y vistas internas con datos ficticios. Portada y registro comprobados también a 390px; encabezado restaurado en top=0 al pausar y botón fijo visible tras bajar, con vuelta estabilizada a scrollY=0 en móvil. Evidencia en navigation-shared.json.

## Registro 013 — 13 de diciembre de 2026 — foco, espera y pasos tras una coincidencia

**Dirección humana:** Angélica detectó que el foco azul no cubría el botón de mostrar contraseña, pidió un indicador de espera y consultó el aviso de IA, la reclamación, el contacto y los roles.

**Apoyo del agente:** aplicar el foco al contenedor completo de contraseña, conservando foco propio del botón para teclado; añadir indicador giratorio y texto desde el envío de la solicitud y durante los estados reales queued/running, aria-busy y alternativa sin animación con movimiento reducido; aclarar el siguiente paso según pérdida/hallazgo. Retirar el texto fijo de indisponibilidad del detalle de pérdidas; conservar el aviso condicionado al estado del servicio en coincidencias.

**Flujo comprobado en código:** match.completed avisa internamente al dueño de la búsqueda; no avisa automáticamente al dueño del candidato. Una reclamación avisa al personal responsable; su revisión y devolución avisan al reclamante. No existe chat ni envío de coincidencias por correo. member y custodian son los dos roles de autorización; student/finder son preferencias dentro de member. Estas limitaciones se mantienen explícitas en la interfaz.

**Validación:** cuatro pruebas Python estructurales y seis pruebas Node aprobadas; sintaxis de app.js y git diff --check correctos. CUA verificó el foco completo incluido Mostrar, dos indicadores con animation-name match-spin y aria-busy=true durante una búsqueda real en la demo de datos ficticios; el proceso persistió al salir y volver a la vista. El detalle perdido muestra la instrucción nueva. Estas comprobaciones de interfaz no constituyen una nueva evaluación de precisión de IA.

**Estado completado observado:** una búsqueda previa completada de la demo mostró la guía de próximos pasos, aria-busy=false, cero indicadores y el botón disponible nuevamente. La guía distingue también el panel del personal responsable.

## Registro 014 — 13 de diciembre de 2026 — avisar a quien perdió el objeto

**Dirección humana:** Angélica pidió aviso y correo al email registrado de quien reportó la pérdida cuando exista una coincidencia, y preguntó cómo acceder al personal responsable. Consultó qué servicio de correo elegir; se recomendó Brevo con referencia a su documentación actual, sin crear cuenta ni activar credenciales.

**Apoyo del agente:** integrar Mailer con MatchingService en servidor local y despliegue; generar match.found y cola privada por pareja de reportes abiertos, independientemente del sentido de búsqueda. El destinatario se resuelve desde reports/users, no desde salida del modelo o datos del navegador. Evitar duplicados en búsquedas repetidas e inversas. Correo con enlace autenticado al hallazgo, sin dirección de otra persona ni evidencia privada. Fallo al preparar correo conserva resultados/aviso y deja trabajo pendiente. Actualizar README, reglas, modelo de datos, API y guía de correo.

**Validación:** 117 pruebas Python aprobadas (incluidas cinco nuevas sobre destinatario/privacidad, sentido inverso/deduplicación/reinicio, fallo de correo/reintento, parejas inválidas/cerradas y ausencia de coincidencia); seis Node aprobadas; sintaxis JS y diff correctos. SMTP se mantiene simulado en pruebas; los nuevos correos se inspeccionan en buzones temporales. Servidores locales reiniciados sin búsquedas en curso, ambos /health=200.

**Estado real y límites:** transporte local activo, external_delivery=false; no se envió ningún correo externo ni se afirmó recepción real. Activar y probar remitente SMTP sigue pendiente. Los correos históricos no se reenvían retroactivamente. mail_queued es aceptación por transporte; un fallo SMTP conserva .eml privado sin reintento automático de red. Existe ventana de duplicación en un cierre abrupto entre preparación y marcado, documentada. La base principal aún no tiene cuentas custodian: se explicó la creación local con contraseña interactiva y posterior acceso desde /login, sin promover miembros ni inventar credenciales.

## Registro 015 — 13 de diciembre de 2026 — acceso del responsable y preparación de Brevo

**Dirección humana:** Angélica pidió crear el perfil responsable y recomendación de correo; indicó que aún no dispone de cuenta Brevo ni dominio y pidió continuar.

**Apoyo del agente:** crear una cuenta custodian local de prueba mediante AuthStore, sin promover ninguna cuenta existente, con dirección reservada .test y contraseña aleatoria. Acceso guardado en var/responsable-access.txt con modo 0600, excluido de Git; no se imprime la contraseña ni se usa como credencial predeterminada del producto. Crear var/brevo.env privado en transporte local con host/puerto/TLS preparados y claves vacías. Documentar creación/autenticación de remitente y carga explícita del archivo mediante dotenv. No se crearon cuentas externas ni se compró dominio ni se activó SMTP.

**Corrección relacionada:** el botón de aviso solo distinguía búsqueda/reclamación; ahora un destino object abre la vista de reportes y el detalle del hallazgo. Se conservan los destinos anteriores y la validación de origen/ruta. Actualizar la explicación del buzón local para incluir correos de coincidencia.

**Validación:** login HTTP real con la nueva cuenta confirmó role=custodian; /api/claims y /api/metrics respondieron 200; sesión de comprobación HTTP cerrada. CUA inició sesión y mostró Panel del responsable con controles de revisión, sin aprobar ni devolver objetos. Diez pruebas Node aprobadas (cuatro nuevas de navegación de avisos, incluidas rutas prohibidas); sintaxis JS y diff correctos. CI se amplió a tests/*.test.cjs. Claves y base local no se incluyen en el commit.

**Límites:** cuenta .test solo para demostración local, no recibe email externo. El panel requiere las credenciales locales guardadas. La configuración privada continúa en modo local; recepción real y enlaces desde otro dispositivo requieren remitente autorizado y origen HTTPS publicado respectivamente. La documentación de Brevo recomienda autenticar dominio propio; verificar un remitente con código no equivale a autenticar un dominio gratuito.

## Registro 016 — 14 de diciembre de 2026 — Render, Supabase e IA en nube

**Dirección humana:** Angélica eligió Render y Supabase y pidió que la aplicación funcione con su Mac apagada, haciendo los cambios necesarios y llevando la IA a nube. Confirmó que aún no tiene cuentas de Render, Supabase ni Groq. Se facilitaron los enlaces de alta y se propusieron las integraciones disponibles, sin afirmar que estén conectadas.

**Decisión de arquitectura:** conservar el frontend/dominio/cuentas y SQLite/Ollama local; añadir PostgreSQL privado + Storage privado Supabase, Render Docker/ASGI y Groq multimodal mediante API fija. Se verificó documentación actual: modelo Qwen 3.8 27B y límites gratuitos, retención/ZDR, conexión Session pooler Supabase, Render Free/disco efímero y bloqueo SMTP. Por este último se añadió Brevo HTTPS, conservando SMTP para local. No se activó plan pagado, facturación, dominio ni cuentas externas.

**Apoyo del agente:** implementar database.py y adaptaciones SQL/identidad/tiempos, contexto MCP con transacción READ ONLY y secreto en entorno del subproceso; cloud_storage.py con bucket privado y sin enlaces públicos; cloud_ai.py con visión/JSON estricto y errores genéricos; autorización de fotos y confirmación en búsquedas externas. Las fotografías históricas conservan autorización externa falsa. Añadir cola mail_outbox privada PostgreSQL para preparación/recuperación limitada de correo, con borrado de contenido tras aceptación del proveedor. Producir render.yaml Free, guía operativa, migración por snapshot/destino vacío y actualización editable/vector/PNG del diagrama con estado pendiente claramente visible.

**Correcciones durante las pruebas:** PostgreSQL detectó ambigüedad de attempts en UPSERT; se cualificó la columna y se comprobaron ambas variantes. El primer fixture de devolución utilizó un nombre de método incorrecto; se corrigió a return_object, sin modificar dominio. La migración ahora comprueba destino poblado antes de inicializar servicios que podrían recuperar ejecuciones. Se mantuvo el flujo MCP real, sin sustituirlo por respuestas inventadas. El límite de fotografía también se comprueba después de recodificar JPEG.

**Validación observada:** 126 pruebas Python aprobadas (20.737s) con PostgreSQL local dedicado y APIs externas explícitamente simuladas; diez Node aprobadas; JS/compilación/diff correctos. Nueve pruebas nuevas verifican Storage privado, salida/cuota de Groq, consentimiento de foto, Brevo HTTPS y recuperación, dominio completo en PostgreSQL, MCP stdio real/solo lectura, persistencia de fotos tras recrear servidor, migración con hash de origen intacto y entrada ASGI de Render con cookies Secure, foto autenticada, rechazo anónimo y consentimiento exigido. Imagen Docker real construida, usuario 10001:10001, health/config=200 y Host ajeno=403 con límite de 512 MiB. El modelo no se ejecuta dentro de ese contenedor.

**Interfaz y diagrama:** CUA con datos ficticios/proveedor simulado comprobó que la búsqueda se habilita tras confirmar y que el permiso de foto es opcional y desmarcado. A 390px no hubo desbordamiento; el control midió 20px. Se refinó la dirección horizontal del contenedor de consentimiento. El diagrama 2400×1500 se renderizó e inspeccionó; mantiene el diseño y distingue preparación de activación externa.

**Límites pendientes:** no se ha creado URL pública ni recursos reales; Groq, Storage/Brevo reales y persistencia después de redeploy requieren cuentas/secretos de la propietaria. Render Free se duerme y puede interrumpir búsquedas al reiniciar; los planes gratuitos tienen cuotas. Los resultados históricos de Ollama no son evidencia de calidad de Groq. La importación no se aplicó a los datos reales, solo se inspeccionaron cantidades; las pruebas usan bases aisladas. La clave privada de la plantilla var/cloud.env y fixtures/credenciales de prueba quedan fuera de Git.

**Revisión final de límites de nube:** se comprobó la especificación oficial de render.yaml y se validó el archivo. Groq respeta un Retry-After de hasta 60 segundos con un único reintento en el trabajador, manteniendo el indicador de espera. Los límites READ ONLY/search_path/statement_timeout se aplican mediante SQL dentro de cada transacción, sin depender de opciones de arranque que un pooler pudiera omitir. La prueba PostgreSQL consulta SHOW para verificar los valores efectivos.


## Registro 017 — 14 de diciembre de 2026 — Persistencia real y demo Gemini

**Dirección humana:** Angélica creó las cuentas de nube, proporcionó la contraseña de base para guardarla privadamente y eligió usar Gemini gratuito exclusivamente con objetos ficticios al no poder iniciar sesión en Groq. Brevo quedó en plan gratuito.

**Apoyo del agente:** verificar conexión PostgreSQL con TLS y nombre de servidor (verify-full); incluir certificado CA público de Supabase, sin publicar credenciales. Corregir la respuesta Storage HTTP 400/statusCode 404 para crear únicamente el bucket privado ausente, sin confundirlo con un rechazo de permisos. Aplicar la migración real por snapshot y comprobar cantidades: tres usuarios, dos reportes, una reclamación, tres fotos, cuatro auditorías, tres ejecuciones, dos sugerencias, cinco avisos y una alerta; fuente SQLite conservada. Añadir dos miembros ficticios sin privilegios y dos ejemplos con imágenes técnicas derivadas del corpus congelado. El corpus y sus expectativas no cambiaron.

**Privacidad y decisión:** preparar GeminiDemoModel con endpoint HTTPS fijo, clave solo en cabecera del servidor, JSON estricto y errores sin claves. El servidor permite solo los ID y campos exactos del catálogo ficticio; los candidatos reales se filtran antes de inferencia y cada foto debe coincidir con el hash de la imagen técnica autorizada. La interfaz informa que Google puede utilizar el contenido gratuito para mejorar sus modelos; los reportes reales quedan fuera. Ni el modelo ni la demo deciden propiedad o devoluciones.

**Comprobaciones iniciales:** migración Supabase real y dos ejemplos sembrados, cinco pruebas nuevas de límites aprobadas con HTTP explícitamente simulado. Verificación general: 131 pruebas Python aprobadas con PostgreSQL local aislado (22.095s), diez pruebas Node aprobadas y comprobaciones JS/diff correctas. Se verificó una extracción multimodal real con Gemini 3.5 Flash-Lite e imagen sintética; evidencia en `docs/evidence/gemini-demo-extraction-2026-12-14.json`. Esto verifica integración, no calidad global. **Render todavía no tiene URL pública.** Angélica confirmó cumplir las condiciones y autorizó expresamente aceptar las de Gemini API, Starter Tier y privacidad, sin promociones. AI Studio creó la clave gratuita, guardada únicamente en configuración privada. No se envió correo externo ni se activó facturación.


**Verificación externa adicional:** Gemini completó la búsqueda real de la pareja ficticia: MCP stdio recuperó un candidato, ambos objetos se analizaron con imagen/texto, el comparador produjo una sugerencia y se guardó en PostgreSQL. Evidencia resumida sin cuentas/secretos en `docs/evidence/gemini-demo-pipeline-2026-12-14.json`. El intento anterior falló en el segundo análisis y permanece como fallo en el historial; no se reescribió como éxito. Se añadió y probó un único reintento para HTTP 502/503/504. Seis pruebas nuevas de límites aprobadas. El contenedor de 512 MiB con servicios reales arrancó saludable; `/health`=200 y acceso anónimo a reportes/configuración=401. Supabase tiene cinco usuarios/cuatro reportes/cinco fotos tras añadir la demo; permiso USAGE del esquema para anon=false y bucket public=false. Angélica autorizó transferir los secretos exclusivamente a su servicio de Render y desplegar en Free; fueron cargados en el formulario sin publicarlos. URL Render todavía pendiente.


## Registro 018 — 14 de diciembre de 2026 — Alternativa sin tarjeta

**Dirección humana:** Angélica prefirió una alternativa sin tarjeta cuando Render pidió una verificación con autorización temporal de US$1 aun con Free seleccionado. No se introdujo tarjeta, no se aceptó transacción y no se creó servicio Render.

**Decisión y apoyo del agente:** contrastar documentación vigente y elegir Railway Free, que documenta $5 mensuales sin tarjeta. La cuenta existente tenía prueba vencida y cero proyectos: se cambió a Free sin suscripción de pago. Crear servicio DondeQuedo desde el repositorio público, sin ampliar acceso GitHub. El primer build falló por una declaración VOLUME no admitida por Railway; se retira y se mantienen los volúmenes locales explícitos de Compose. Añadir detección de Railway para exigir PostgreSQL/Storage/IA de nube, validar su origen HTTPS y permitir el host de healthcheck solo en GET /health. Las otras rutas conservan su protección por Host/origen/sesión. Angélica autorizó expresamente guardar los secretos en Railway y publicar gratis. Se cargaron como variables privadas y se generó dominio, sin confirmar disponibilidad pública aún. Sin URL pública verificada todavía.

**Validación de la adaptación:** 134 pruebas Python aprobadas con PostgreSQL aislado (32.256s), diez Node, sintaxis/diff y build Docker. El chequeo de Railway se limita a GET /health; nuevas pruebas bloquean con ese Host las rutas privadas, POST y la página, y comprueban que Railway sin PostgreSQL falla antes de inicializar la aplicación.


**Publicación externa observada:** Railway Free quedó Online y ACTIVE con el commit 3539aeb, despliegue afe944bf-aa3a-4971-936a-8dcae1b6ada2. URL HTTPS pública: https://dondequedo-production.up.railway.app/. Se verificó portada 200; reportes anónimos 401; inicio de sesión de miembro y responsable 200; cookie Secure/HttpOnly/SameSite=Strict; fotografía autenticada 200 y anónima 401; reclamaciones e indicadores del responsable 200. El servidor de Railway ejecutó una búsqueda completa MCP + Gemini sobre la pareja ficticia y guardó una sugerencia. /api/ai/status confirmó provider=gemini, available=true, demo_only=true. Un sondeo inicial utilizó /api/config, que no es una ruta existente; se corrigió la verificación al endpoint real sin cambiar código de producto ni contar el 404 como éxito.

**Persistencia:** se guardaron privadamente los IDs de reportes y el hash de una foto autenticada antes de reiniciar el contenedor mediante Restart. La comparación posterior resultó idéntica; inicio de sesión y /health=200 siguieron disponibles. No se apagó la Mac del usuario. El servidor y la IA de la prueba pública se ejecutaron en Railway/Gemini, con datos en Supabase, sin depender de localhost/Ollama. Evidencia pública resumida sin cuentas, cookies ni secretos en docs/evidence/railway-public-verification-2026-12-14.json.

**Repositorios y límites:** PR #8 y #9 integrados tras CI aprobada; el segundo ejecutó 134 pruebas Python y diez Node. Se actualizaron README, guía de Railway, diagrama editable/SVG/PNG y arquitectura. El servicio se añadió por URL pública; la interfaz indica Auto deploy unavailable: los siguientes cambios se aplican mediante Check for updates → Update y Deploy. El plan Free duerme y se detiene al agotar crédito; no se introdujeron tarjetas ni se activó plan pagado. Brevo aún exige verificar teléfono y configurar API/remitente; correo externo y Google/Microsoft OIDC no se presentan como activos. La demo se dejó abierta en Chrome.


## Registro 019 — 14 de diciembre de 2026 — Formulario de acceso bloqueado

**Dirección humana:** Angélica informó que pulsar Entrar a mi cuenta no producía una respuesta visible después de intentar registrarse con una cuenta existente.

**Diagnóstico y apoyo del agente:** reproducir dos casos con el JavaScript real en un arnés DOM: cambiar registro→login con confirmación distinta, y un valor de confirmación autorrellenado inicialmente. Ambos fallaron antes de la corrección: el campo oculto retenía customValidity y la validación nativa impedía emitir submit. Deshabilitar controles exclusivos del registro en login, inicializar siempre el modo y limitar la comprobación de confirmación al registro. Mantener el bloqueo de confirmaciones distintas al crear cuenta. Añadir Entrando…/Creando cuenta… y aria-busy durante la petición; restaurar el control y mostrar el error del servidor cuando falla. No se cambian cuentas ni contraseñas ni políticas del servidor.

**Verificación inicial:** los dos escenarios que fallaban ahora permiten enviar login; el registro inválido permanece bloqueado y una petición pendiente/error conserva feedback. Las cuatro regresiones usan DOM/HTTP simulados explícitos; no equivalen por sí solas a prueba de navegador o publicación. Publicación del arreglo todavía pendiente.

**Corrección del arnés:** la prueba adicional de espera/error utilizó inicialmente el mismo nombre para opciones del fixture y opciones de fetch, por lo que no activaba la respuesta simulada de rechazo. Se corrigió ese sombreado, sin cambiar el comportamiento del producto. Las catorce pruebas Node (cuatro nuevas) y sintaxis/diff quedaron aprobadas antes de integrar o desplegar.

**Publicación y navegador real:** PR #10 integrado tras CI aprobada (134 pruebas Python y catorce Node). Railway recibió el commit 538b030; el SHA-256 del auth.js servido públicamente coincidió con el archivo corregido. En una pestaña IAB aislada se cambió registro→login, se comprobó confirmation.disabled=true y willValidate=false, y se inició sesión con una cuenta ficticia existente: el botón mostró Entrando… y navegó a /app. Se cerró la sesión de prueba y su pestaña. No se cambió la contraseña ni se envió el formulario de la usuaria.


## Registro 020 — 14 de diciembre de 2026 — Papelera de avisos y opciones de acceso reales

**Dirección humana:** Angélica solicitó un icono para borrar avisos, quitar Google/Microsoft si todavía no permiten entrar y actualizar los issues. Se comprobó /api/auth/config público: ambos proveedores=false. Su activación deja de ser una tarea exigida por la usuaria en esta etapa; no se elimina el código OIDC ni se presenta como SSO activo.

**Apoyo del agente:** añadir dismissed_at mediante migración aditiva compatible con SQLite y PostgreSQL; endpoints POST dismiss/restore con sesión, CSRF y destinatario. La eliminación reversible conserva event_key/read_at y evita resurrección por eventos repetidos; el listado y contador excluyen avisos eliminados. Añadir papelera SVG de 44px con nombre accesible, Deshacer, foco y anuncio de resultado. Un contador de versión evita que una consulta antigua del sondeo vuelva a mostrar un aviso borrado. Ocultar por defecto los controles sociales y mostrar solo proveedores cuyo estado sea true, tanto en login como en vinculación.

**Issues y documentos:** actualizar #1 infraestructura completada, reabrir #2 para adaptar presentación a la nube/ensayo, precisar que #3 es E02 histórico de Ollama, enfocar #4 en Brevo. Crear #11 para estos cambios y #12 para ampliar evaluación Gemini con objetos ficticios. Sincronizar backlog, API y criterios con publicación pública y nuevo alcance de proveedores. No se declara exposición, entrega o recepción de correo realizada.

**Validación inicial:** 141 pruebas Python aprobadas con PostgreSQL local aislado (34.963s), diecinueve Node y sintaxis/diff. Pruebas nuevas: migración de esquema anterior, aislamiento incluso frente al personal, CSRF/HTTP, idempotencia, conservación de lectura y contador, restauración, consulta antigua concurrente y visibilidad condicional de proveedores. La publicación y comprobación en web quedan pendientes en este punto.

## Registro 021 — 14 de diciembre de 2026 — Revisión de commits de Angélica y actualización pública

**Dirección humana:** Angélica informó que había realizado y subido cambios, pidió verificarlos, vincularlos a issues y actualizar Railway. Los commits c16090a, 37dbca9 y c6134be se conservaron con su autoría y mensajes; no se atribuyen al agente como implementación propia ni se reescribe el historial.

**Apoyo del agente:** revisión focalizada del panel responsable, permisos y migración pickup_instructions; preconsulta de candidatos pendiente sin quitar aprobación obligatoria para vincular/entregar; escape de campos; foco preventScroll; preparación de correos; Reencuentros, confeti, autocompletado y paginación visual. Crear #14–16 con enlaces a los commits y vincular también 37dbca9 a #4. Registrar #17 por el límite de cien filas del servidor y #18 por JSON válido no-array en localStorage. Para #18 se reprodujo TypeError con {} y null en un arnés Node sobre la función real; no se alteró el almacenamiento del navegador de la usuaria. No equivale a auditoría completa ni revisión independiente por otros agentes.

**Validación:** CI verde para los tres commits; la de c6134be (run 49338869791) aprobó 144 pruebas Python. Ejecución local de 31 pruebas JavaScript aprobada. El alcance incluye paginación y celebración en pruebas automatizadas; no demuestra una devolución física real.

**Publicación observada:** Railway Source → Check for updates → Update → Yes publicó c6134be con estado ACTIVE y Deployment successful. SHA-256 de auth.js, lifecycle.js y app.js públicos coincide con el repositorio. En una pestaña aislada y con cuenta ficticia se comprobó login, proveedores inactivos ocultos, papelera, contador de tres a dos y Deshacer a tres con el mismo aviso restaurado; vinculación social oculta; Reencuentros vacío y selección por teclado de Edificio No. 1. El diálogo de reporte se canceló sin enviar y devolvió foco al botón de registro. El panel del responsable y sus filtros se comprobaron en lectura con personal autorizado, sin aprobar reclamaciones ni entregar objetos. Ambas sesiones de prueba se cerraron y la pestaña temporal también. Evidencia sin cuentas, contraseñas, cookies ni evidencia de propiedad: docs/evidence/railway-ui-verification-2026-12-14.json.

**Estado:** #11 y #14–16 completan implementación y comprobación pública con los límites descritos. #4 sigue abierto: correos preparados en transporte local, sin envío externo Brevo. También continúan #2, #3, #12, #17 y #18. El mapa de commits e issues queda en docs/issues/COMMIT-ISSUE-MAP.md.

## Registro 022 — 14 de diciembre de 2026 — Correcciones de issues #17 y #18

**Dirección humana:** Angélica pidió corregir ambos hallazgos y actualizar Railway. El agente implementó las correcciones bajo esa dirección; no se atribuye escritura manual de código a la estudiante ni se simula revisión por otros agentes. Se aplicó la skill propia dondequedo-review, leyendo sus contratos y ejecutando su verificador sobre bases temporales y PostgreSQL local aislado.

**Implementación #17:** API de reportes, Mis reportes y avisos con page/page_size/total/total_pages/snapshot, límites validados y orden created_at/id descendente. Búsqueda y filtros del catálogo en servidor con normalización de tildes/lugares y comodines tratados como texto. Dueño de Mis reportes fijado desde sesión; avisos siempre por destinatario. Índices aditivos de orden/propiedad. El corte de altas evita desplazamientos por inserciones posteriores; no congela ediciones o eliminaciones entre solicitudes. Catálogo de nueve resultados y avisos de seis consumen páginas reales, conservan totales globales y descartan respuestas antiguas. El selector de fuentes de coincidencias consulta páginas aparte al abrirse, para no limitarse a la página visible del catálogo. No cambió permisos ni ejecutó IA para probar la paginación.

**Implementación #18:** aceptar del almacenamiento local solo arrays de IDs de texto; tolerar objeto, null, JSON malformado y elementos no-string. Guardar la lista normalizada al celebrar; conservar la protección contra repeticiones y la preferencia de movimiento reducido.

**Validación y correcciones del proceso:** pruebas con 207 reportes/207 avisos verifican más de cien, empate de fechas, búsqueda literal con tildes/%/_, dueño/destinatario, límites, última página, restauración y alta posterior al snapshot tanto en SQLite como en PostgreSQL. El primer intento de PostgreSQL usó un puerto sin servidor; se corrigió el arranque de la base aislada a 55439 y se repitió, sin usar Supabase como fixture. Dos aserciones históricas comparaban toda la respuesta sin metadatos o con snapshots nuevos; se ajustaron para comprobar el contrato ampliado y el mismo snapshot, conservando rollback/privacidad. Los tests de navegador simulado se adaptaron a respuestas paginadas, sin mantener una ruta de paginación en memoria en el producto.

**Navegador real local:** base ficticia separada en puerto 18769, sin inferencia ni correo externo. Abrir página 23 de 201 reportes abiertos, encontrar «CÁMARA 100%_!» mediante búsqueda global y abrir página 35 de 207 avisos. Eliminar/restaurar Aviso 0 cambió total 207→206→207 y recuperó el mismo aviso en la última página. Sesión de prueba cerrada. No se añadieron registros para esta prueba en producción. La robustez de localStorage se comprobó en el arnés JavaScript; no se alteró almacenamiento de la usuaria ni se fabricó una entrega real.

**Publicación:** rama fix/issues-17-18-pagination-celebration y PR con referencias a ambos issues. El resultado final de CI y la comprobación del despliegue se registran en el cierre de #17/#18. Brevo continúa pendiente en #4; no se presenta como envío externo operativo.

**Resultado local:** 149 pruebas Python aprobadas con PostgreSQL aislado (41.247s), 35 JavaScript aprobadas, sintaxis y diff sin errores. La inferencia de IA y el correo externo no forman parte de estas pruebas de paginación/celebración.

## Registro 023 — 14 de diciembre de 2026 — Ubicaciones y cinco fotografías

**Dirección humana:** Angélica pidió añadir Parque Pitágoras, Parque Ecológico “El Aljibe” y Puentes, aumentar a cinco las fotos adjuntas y publicar en Railway antes de continuar la presentación.

**Implementación del agente:** incorporar las tres ubicaciones al catálogo compartido por sugerencias y filtro, conservando búsquedas sin tildes y escape de comillas. Cambiar el máximo por reporte a cinco en servidor y formulario; el detalle permite agregar cuarta/quinta foto y oculta el control al alcanzar cinco. Conservar subida individual desde detalle, límite de 6 MiB/16 MP por imagen, formatos, limpieza de metadatos y permisos. El control de cantidad sigue dentro de la transacción.

**Verificación:** 156 pruebas Python aprobadas con PostgreSQL local aislado (52.464s) y 37 JavaScript. Regresiones verifican cinco aceptadas/sexta rechazada por HTTP y PostgreSQL, dos subidas concurrentes compitiendo por el quinto espacio en SQLite, disponibilidad del control del detalle con 3/4/5 fotos y nuevas sugerencias con comillas/tildes. No se crean fotos ni reportes reales para estas comprobaciones. README, API, arquitectura, backlog y CA-07 actualizados. Seguimiento y publicación: issue #20.

## Registro 024 — 14 de diciembre de 2026 — Presentación en nube y fotografías de contexto

**Dirección humana:** continuar el último issue #2 después de publicar ubicaciones y cinco fotos. La estudiante aportó tres fotografías del campus para mostrar la situación actual y pidió expresar la presentación en primera persona. Se conservaron cinco láminas y guion de 3:40 más margen.

**Ejecución del agente:** editar la presentación personal existente en ChatGPT Slides (Page page_0fc9db90cc888191a610fcab6382823f), sin crear otro deck. Incorporar dos encuadres distintos (prenda del estante y botellas), omitiendo documentos con nombres/calificaciones de la parte visible; no incorporar originales en Git ni enviarlos a Gemini. Actualizar diagrama resumido Railway/Supabase/MCP/Gemini, correo Brevo, métricas de 156 pruebas Python + 37 JavaScript y evaluación real 6/6 por proveedor sobre seis pares ficticios. No presentar esas fotos como evaluación de IA ni evidencia de recuperación en piloto. Notas nativas con fuentes y guion en primera persona; retirar referencias obsoletas a atribución eliminada, ejecución exclusivamente local y correo pendiente. Sin revisión independiente nueva por subagentes.

**Evidencia y límites:** renders de las cinco láminas inspeccionados completos y guardados en docs/presentation/slides; el deck mantiene cinco slides y notas por slide. Guion, preguntas, arquitectura final editable/SVG/PNG y backlog sincronizados con evidencia existente de Brevo y evaluaciones. Comprobación pública de #20: integración 0005776, Railway ACTIVE, health 200, HTML/JS coincidentes por SHA-256 y formulario público con tres ubicaciones/Hasta 5; CI de integración 49411159521 aprobada. La actualización documental no ejecuta otra inferencia ni envía correos. Ensayo cronometrado de la estudiante, confirmación del plazo y entrega en Teams siguen pendientes. Después, la estudiante pidió eliminar #2; se eliminó por su solicitud, sin presentar esas tareas como realizadas.

## Registro 025 — 14 de diciembre de 2026 — Fotos JPEG HDR de teléfono

**Dirección humana:** corregir el reporte de una botella creado sin sus cuatro fotografías. Se conserva el reporte existente.

**Diagnóstico:** las cuatro imágenes elegidas son JPEG de teléfono que Pillow identifica como MPO/HDR, de 5712×4284 píxeles (24,47 MP), bajo 6 MiB. La validación actual rechaza la discrepancia de formato y supera el máximo de 16 MP. No es pérdida del objeto ni falta de permisos de lectura.

**Implementación:** preparar JPEG en el navegador con orientación y recodificación JPEG, lado mayor máximo 2560 px, calidad 0,88 y procesamiento secuencial con liberación del bitmap. Preparar antes de crear el reporte y también al añadir fotos desde detalle. Conservar validación de servidor, formatos originales PNG/WebP, 6 MiB y cinco fotos por reporte; no alterar los archivos originales ni enviar fotos a Gemini. Mantener visible en el detalle el error de una carga fallida, además del aviso temporal.

**Verificación:** 40 pruebas JavaScript aprobadas, incluidas orientación/dimensiones de cuatro fotos, orden secuencial, liberación ante errores, fallo de decodificación y rechazo de seis antes de procesar. Verificación Python/CI y carga real al reporte se documentan en el PR y cierre del issue. Sin publicar fotos originales ni credenciales en Git.
