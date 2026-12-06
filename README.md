# DóndeQuedó

Aplicación universitaria de objetos perdidos y encontrados. Proyecto final DSaIA-242: IA generativa y multiagentes para acelerar el ciclo de desarrollo de software.

## Versión 0.4 — 6 de diciembre de 2026

Incluye reglas de contraseña (12–128 caracteres, mayúscula y número), confirmación y mostrar/ocultar; verificación de correo y recuperación con tokens de un uso; avisos internos; pérdida/hallazgo vinculados con cierre transaccional e indicadores. La skill portable propia está en `.agents/skills/dondequedo-review` y su verificador fue ejecutado.

**Configuración externa pendiente:** correo en buzón local privado; SMTP, Google y Microsoft implementados pero sin credenciales configuradas. Los botones externos permanecen deshabilitados. Guía y límites en [CONFIGURACION-CORREO-SSO](docs/CONFIGURACION-CORREO-SSO.md). No se presentan los tests simulados de proveedores como login externo real.

**Validación:** 94 casos automatizados únicos, sintaxis JS y validación de skill. Se evaluó Gemma3/MCP reales con seis pares sintéticos y expectativas congeladas: 5/6 cumplen, dos positivos recuperados y un falso positivo entre tres negativos. El ajuste posterior del prompt no eliminó ese falso positivo; ambas corridas se conservan (`docs/evidence/evaluation-2026-12-06*.json`). La ambigüedad produjo sugerencia media, no certeza. No es una evaluación poblacional o de probabilidad de propiedad.

**Comprobación visual:** mayúscula/número/confirmación/mostrar, verificación local, aprobación/vinculación/entrega, un par y una entrega en indicadores, avisos del reclamante y móvil de 390px sin desbordamiento. Datos QA separados de `var/app.sqlite3`.

## Base 0.3 conservada — cambios 0.4 descritos arriba

Aplicación local con cuentas y sesiones persistentes, perfiles estudiante/comunidad y rol de responsable provisionado por CLI, reportes, fotografías de objetos accesibles a la comunidad autenticada, reclamaciones privadas y devoluciones con auditoría. Incluye portada y vistas de identidad visual compartida, SQLite, contraseñas Argon2id y validación de archivos.

Se implementaron un servidor/cliente **MCP real por stdio** y un pipeline fijo de dos roles generativos: analista de atributos y comparador con explicación. El modelo configurado es **Gemma 3 4B en Ollama local**. **El primer smoke multimodal real se completó** con fotos sintéticas: la ejecución terminó en `completed` y recuperó el candidato esperado. La evidencia está en `docs/evidence/multimodal-live.json`. Las pruebas unitarias de LLM siguen siendo simuladas y las llamadas MCP de sus pruebas son reales; la inferencia live tiene evidencia separada. Un caso técnico positivo no demuestra exactitud general, robustez a inyecciones ni probabilidades calibradas. La coordinación no es un agent loop autónomo.

También se revisaron las 16 guías del curso y se ejecutaron agentes separados de análisis, desarrollo, revisión y QA. Su evidencia se conserva en `docs/course/` y `docs/agents/runs/`; leer las guías no equivale a ejecutar todas las prácticas.

## Instalar y ejecutar la aplicación principal

Python 3.11 o posterior. Ya hay dependencias externas: MCP, Pillow, Argon2 y sus transitivas, fijadas en `requirements-lock.txt`. Desde la raíz:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m campus_recupera.app_server
```

Abrir `http://127.0.0.1:8765/`; aplicación `/app`, registro/login `/login`. Persistencia predeterminada: `var/app.sqlite3`; fotografías: `var/private-photos`, fuera del directorio web. Opciones: `--database`, `--photos`, `--port`.

El registro crea siempre una cuenta miembro, con perfil estudiante o persona que encuentra objetos. Cambiar de perfil no concede permisos de responsable. Las cuentas/contraseñas son reales para esta aplicación local, pero **no hay verificación de correo, SSO universitario ni recuperación de contraseña**. `email_verified` permanece false. La cookie de sesión es HttpOnly/SameSite y las escrituras autenticadas usan CSRF.

Para crear un responsable de prueba, usar otra terminal y el mismo entorno/base. La CLI pide y confirma la contraseña sin mostrarla ni incluirla en argumentos:

```sh
.venv/bin/python -m campus_recupera.manage create-custodian \
  --name "Responsable de prueba" --email "responsable@example.test"
```

No se incluyen contraseñas por defecto. La aplicación solo escucha en loopback; su servidor HTTP y configuración de cookie sobre HTTP local **no son un despliegue de producción**. Antes de publicar se requiere servidor apropiado, HTTPS y validación operacional.

## Fotografías y recorrido

Registra un objeto perdido o encontrado con descripción/lugar/fecha. El propietario o responsable puede añadir hasta tres fotos JPEG, PNG o WebP estáticas, de hasta 6 MiB y 16 megapíxeles cada una. Se recodifican a JPEG sin metadatos heredados. Las fotos del objeto son visibles para miembros autenticados; las pruebas de propiedad se escriben aparte en una reclamación y solo las consulta su autor o el responsable.

Para una devolución: una persona reclama, el responsable revisa, aprueba y registra la entrega. Las sugerencias de IA nunca autorizan ese proceso. Los datos de reportes y reclamaciones se conservan si la IA falla.

## Modelo local y búsqueda de coincidencias

Con Ollama instalado y ejecutándose como servicio local, el modelo debe descargarse una vez antes de la inferencia:

```sh
ollama pull gemma3:4b
```

El código usa `http://127.0.0.1:11434/api/chat`, imágenes base64 y esquema JSON. `GET /api/ai/status`, con sesión, informa si el modelo está instalado y tiene visión; se cachea 15 segundos y no realiza inferencia. El endpoint `/health` por sí solo no demuestra disponibilidad del modelo.

El backend recupera hasta cuatro candidatos mediante MCP de solo lectura. Un rol extrae atributos de texto/foto y otro compara y explica diferencias en español. Las salidas fuera del esquema o con IDs inventados se bloquean; niveles bajos no se muestran como coincidencias. El nivel es similitud orientativa, no probabilidad de propiedad. La coordinación es una secuencia fija, no una decisión autónoma de herramientas del modelo.

Un worker procesa hasta tres ejecuciones totales en cola/activas, con recuperación MCP acotada a 30 segundos. La reducción a 640 píxeles y los límites de contexto/salida acotan recursos, pero la latencia depende del hardware y puede abarcar varias llamadas. Si Ollama no está disponible, sigue siendo posible usar reportes y búsqueda manual. No hay fallback heurístico presentado como IA.

La comprobación multimodal live está registrada en `docs/evidence/multimodal-live.json`: modelo `gemma3:4b` disponible con visión, consultas MCP, extracción con fotografías y una sugerencia del candidato esperado. El primer resultado también mostró una diferencia poco útil (`unknown`) y una afirmación de fotos idénticas por un comparador que solo recibe atributos. Se ajustó su prompt para devolver diferencias vacías cuando no hay diferencias observadas y no afirmar inspección directa de imágenes. La segunda inferencia desde la web con el prompt corregido también completó la búsqueda del candidato esperado: razón en español basada en atributos y diferencias vacías. Evidencia en `docs/evidence/multimodal-ui-live.json` y captura `docs/evidence/matches-live.jpg`. Son dos smoke tests sobre el mismo caso sintético positivo; no una evaluación general de exactitud.

## Validar

Utilizar el intérprete del entorno para que los procesos MCP hijos dispongan del SDK:

```sh
.venv/bin/python -m unittest discover -s tests -v
node --check campus_recupera/web/app.js
node --check campus_recupera/web/home.js
```

Las pruebas usan cuentas/archivos ficticios y bases temporales; cubren dominio, autenticación, fotografías, HTTP y MCP. `test_mcp.py` inicia un proceso stdio real. `test_matching.py` usa MCP real y respuestas generativas simuladas explícitamente. Consultar los informes de revisión y QA para resultados finales, alcances y límites de la ejecución de cada rol.

## Demo visual anterior, separada

```sh
.venv/bin/python -m campus_recupera.demo_server
```

Disponible en `http://127.0.0.1:8767/`, usa `demo_web/` y `var/demo-web.sqlite3`. Conserva datos ficticios y selector de perfiles simulados; no equivale a la aplicación autenticada ni prueba inferencia real. `server.py` conserva la antigua API de tokens de desarrollo por compatibilidad; el punto de entrada actual es `app_server.py`.

## Documentación

- `docs/course/LABORATORIOS.md`: revisión completa y aplicación de conceptos de las 16 guías; no equivale a ejecutar las 16 prácticas.
- `docs/course/SOURCES.md`: catálogo de 16 fuentes y 112 páginas, con copias y hashes.
- `docs/agents/runs/2026-12-05/TRACEABILITY.md`: primera ronda multiagente real, criterios, cambios, revisión y QA.

- `docs/CONSIGNA.md`: requisitos leídos directamente en Teams y diferencia de fechas.
- `docs/specs/outcome.md`: problema, usuarios, outcome y métricas.
- `docs/specs/business-rules.md`: reglas y criterios de aceptación.
- `docs/specs/api.md`: endpoints implementados y uso de roles.
- `docs/specs/data-model.md`: entidades, restricciones y crecimiento previsto.
- `docs/specs/architecture.md`: estado actual y arquitectura objetivo.
- `docs/agents/ROLES.md`: roles, entregables y coordinación de agentes para DevSoft.
- `docs/agents/PRODUCT-AGENTS.md`: agentes propuestos dentro del producto.
- `docs/issues/BACKLOG.md`: issues locales con prioridad y estado.
- `docs/AI-DEVELOPMENT-LOG.md`: evidencia real de trabajo con IA.
- `docs/reviews/ITERACION-01.md`: autorrevisión y comprobaciones; no es una revisión independiente.
- `docs/CHANGELOG.md`: historial funcional.

## Alcance del MVP completo

Reportar objetos con fotografías, consultar y recibir coincidencias explicadas por IA, reclamar con evidencia privada y registrar la devolución mediante personal responsable. El usuario conserva la dirección del proyecto. El uso de agentes para construir software y el uso de agentes dentro del producto se documentan por separado.

## Entrega

Se prioriza el 14 de diciembre de 2026 a las 5:30 p. m., fecha mostrada en Teams. El PDF menciona el 16; confirmar la diferencia antes de asumir una extensión. Presentación el 14: máximo 4 minutos, hasta 5 diapositivas y demo. Revisar `docs/CONSIGNA.md`.
