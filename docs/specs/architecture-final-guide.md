# Arquitectura final de DóndeQuedó

Versión representada: **0.4.0**, revisada el **6 de diciembre de 2026**. Es una vista de alto nivel de la aplicación local implementada; no acredita un despliegue público.

## Archivos

- `architecture-final.drawio`: fuente editable; abrir en diagrams.net mediante Archivo → Abrir desde → Dispositivo. Los componentes, textos y conectores son objetos editables.
- `architecture-final.svg`: vector para incorporar en documentos y presentación; lienzo 2400 × 1500.
- `architecture-final.png`: imagen de 3600 × 2250, relación 8:5, para enviar o insertar directamente.

## Lectura y límites

La línea continua representa componentes y comunicaciones locales implementados. La línea discontinua representa integraciones externas preparadas: Google/Microsoft OIDC y entrega SMTP/TLS. No se configuraron credenciales externas ni se verificó un inicio de sesión o una entrega real con esos proveedores. El buzón local `.eml` sí forma parte de la aplicación.

El recuadro agrupa componentes lógicos del sistema Python; no dibuja contenedores, servidores independientes ni una topología de despliegue. Ollama aparece fuera de ese recuadro porque es otro proceso local, no un servicio de nube. Las flechas dobles representan solicitud y respuesta; no conceden autorización para escribir.

«SQLite + archivos» resume persistencia sin convertirla en un único almacén físico: la base contiene registros y los archivos privados se guardan fuera del directorio web. Las fotos de reportes requieren autenticación para leerlas, y solo el propietario o personal autorizado puede subirlas. La evidencia privada de reclamaciones no forma parte del contexto del modelo. El servidor MCP consulta SQLite en modo de solo lectura y expone únicamente reportes autorizados y saneados; no accede al buzón, cuentas o evidencia privada ni proporciona herramientas para efectuar devoluciones.

Los dos roles del pipeline se ejecutan en orden fijo: analista de atributos y comparador con explicación. No representan un equipo autónomo que decide la propiedad. La IA propone posibles coincidencias; una persona responsable verifica la reclamación y autoriza la devolución. Los cuatro agentes DevSoft de la franja inferior colaboran en la construcción y validación del software y están fuera de la aplicación en ejecución.

## Fuentes de la vista

La fuente principal fue el código actual, no una inferencia a partir del nombre de las funciones pendientes:

- `pyproject.toml`: versión 0.4.0.
- `campus_recupera/web/` y `campus_recupera/app_server.py`: navegador, API, autorización y rutas.
- `campus_recupera/auth.py`, `oauth.py` y `mailer.py`: sesiones, contraseña, tokens de cuenta, OIDC y correo.
- `campus_recupera/service.py`: reportes, reclamaciones, vínculos pérdida/hallazgo, devolución, auditoría, avisos y métricas.
- `campus_recupera/media.py`: almacenamiento privado y normalización de fotografías.
- `campus_recupera/matching.py` y `mcp_server.py`: pipeline, modelo local, validación y contexto de solo lectura.
- `docs/specs/architecture.md` y diagrama original: antecedentes; ante diferencias históricas, prevalece el código de la versión indicada.

La agrupación busca legibilidad: no enumera cada tabla, endpoint, validación o límite operativo. El diagrama original se conserva separado como antecedente.
