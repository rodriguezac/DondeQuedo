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
