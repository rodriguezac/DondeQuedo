# Integración de cuentas, fotografías, MCP e IA

Inicio de ronda: 5 de diciembre de 2026; continuación: 6 de diciembre. Rama local `feat/auth-private-photos-multimodal`. La estudiante autorizó estos cinco cambios y previamente pidió roles separados. No se publicaron mensajes ni entregables en Teams.

## Encargos y límites

- `/root/desarrollo`: autenticación, medios, CLI y sus pruebas; después integración de páginas web conservando el estilo. La segunda asignación se hizo expresamente al concluir los módulos iniciales.
- `/root/analisis`: en esta ronda asumió desarrollo especializado IA/MCP, con archivos separados y pruebas propias; después documentación de los contratos. El nombre del agente no se presenta como análisis independiente de su propio código.
- `/root/revision`: criterios previos y revisión independiente de seguridad e integración. Sus hallazgos y resolución viven en su informe propio.
- `/root/qa`: se asignará la comprobación independiente al estabilizar la integración.
- `/root`: coordinación, dependencias, servidor HTTP real, pruebas HTTP, inferencia local real y comprobación visual; decisiones y consolidación final.

## Decisiones del coordinador

Se conservó la demostración ficticia en `demo_web` y puerto 8767. La aplicación de cuentas usa `web`, puerto 8765 y `var/app.sqlite3`; no se reasignaron reportes ficticios a identidades reales. La CLI de personal debe apuntar a esa misma base. El selector de intención estudiante/persona que encuentra no confiere privilegios.

Se eligió Ollama ya instalado para evitar enviar fotografías a un tercero o depender de una clave externa. Se seleccionó `gemma3:4b` por su capacidad visual; el estado comprueba su instalación y capacidad de visión. El primer intento de descarga falló por DNS; se reintentó. No se declaró inferencia completada basándose en una respuesta simulada.

Las fotos de reportes se comparten con la comunidad autenticada. Privadas significa que no hay URL pública ni directorio estático, no acceso exclusivo del propietario. La evidencia de reclamación conserva su permiso más restringido y está excluida de MCP/modelo.

La orquestación es fija: recuperación MCP, extracción por reporte y comparación final. Hay un worker y tres ejecuciones en total como máximo. No se atribuye autonomía de herramientas al modelo, ni exactitud calibrada a sus niveles de similitud. La entrega sigue siendo humana.

## Comprobación

Los resultados finales, límites y capturas se incorporarán después de la revisión independiente y del recorrido live. No se suman pruebas repetidas como casos nuevos. Los secretos de sesión y contraseñas no forman parte de las evidencias.

## Cierre observado

QA: 62 casos aprobados; tras ajuste solo del prompt, nueve pruebas del pipeline; tras una línea de corrección de carrera de carga, sintaxis y diff acotado verificados. Dos ejecuciones reales del mismo caso positivo sintético completadas: segunda iniciada en navegador con el prompt final, razón española y diferencias vacías. Evidencias en `docs/evidence/`, sin credenciales. Navegador verificó login/logout/registro, perfil comunidad, subida de imagen y resultado. Móvil390px sin overflow; viewport restaurado. La aplicación principal quedó en http://127.0.0.1:8765/login, base var/app.sqlite3 sin usuarios ficticios. CLI de personal documentada. No hay despliegue público ni envío Teams.
