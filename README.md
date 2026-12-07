# DóndeQuedó

**Lo perdido tiene punto de encuentro.** Aplicación universitaria para registrar objetos perdidos y encontrados, comparar fotografías y descripciones con IA y verificar su devolución.

Proyecto final **DSaIA-242 · Universidad Tecnológica de Panamá**.

[![CI](https://github.com/rodriguezac/DondeQuedo/actions/workflows/ci.yml/badge.svg)](https://github.com/rodriguezac/DondeQuedo/actions/workflows/ci.yml)

## Qué incluye

- Portada y perfiles con identidad visual compartida.
- Cuentas y sesiones reales, permisos por perfil, confirmación/visibilidad de contraseña y recuperación/verificación por enlaces de un uso.
- Reportes con fotografías privadas para la comunidad autenticada; evidencia de reclamación restringida a su autor y al personal responsable.
- **MCP stdio real**, consultas de solo lectura y dos roles generativos: extracción multimodal y comparación explicada.
- Reclamaciones, avisos internos y devolución vinculada de pérdida/hallazgo en una transacción, con auditoría e indicadores.
- Skill propia, pruebas, revisión independiente, flujo de GitHub y despliegue Docker reproducible.

La IA orienta; **no demuestra propiedad ni autoriza entregas**.

## Ejecutar en desarrollo

Python 3.14 reproduce el entorno fijado y probado en CI. Desde la raíz:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m campus_recupera.app_server
```

Abre **http://127.0.0.1:8765/**. Registro y acceso: `/login`; aplicación: `/app`. La base `var/app.sqlite3`, fotos y buzones privados quedan fuera de Git.

El registro crea miembros. Estudiante/persona que encuentra son preferencias, no privilegios. Para provisionar personal, la CLI pide la contraseña sin mostrarla:

```sh
.venv/bin/python -m campus_recupera.manage create-custodian \
  --name "Responsable de prueba" --email "responsable@example.test"
```

### Modelo multimodal

Con Ollama ejecutándose localmente:

```sh
ollama pull gemma3:4b
```

La aplicación utiliza `127.0.0.1:11434`, hasta cuatro candidatos y una foto por reporte. `GET /api/ai/status` con sesión comprueba instalación/visión; `/health` solo comprueba la aplicación. Si no hay modelo, los reportes y la búsqueda manual siguen funcionando.

## Despliegue Docker local

```sh
docker compose -f compose.local.yaml up -d --build
```

Abre **http://127.0.0.1:8780/**. Se usa un servidor ASGI, contenedor sin root y volumen persistente separado. Se comprobó que una cuenta y un reporte sobreviven a un reinicio. Este perfil **no descarga ni incluye el modelo**; no equivale a una publicación en internet.

El perfil `compose.yaml` prepara aplicación, Ollama y Caddy para HTTPS. Requiere dominio/configuración. Conserva Host/Origin/CSRF, cookies Secure y HSTS; solo acepta IP delegada del proxy explícitamente confiable. Instrucciones en [despliegue](deploy/DEPLOYMENT.md).

## Demo para la presentación

Prepara datos ficticios en destinos nuevos, sin sobrescribir información:

```sh
.venv/bin/python -m campus_recupera.presentation_demo --prepare-ai
.venv/bin/python -m campus_recupera.app_server \
  --database var/presentation.sqlite3 --photos var/presentation-photos --port 8769
```

Abre **http://127.0.0.1:8769/app**. El preparador guarda contraseñas aleatorias en `var/presentation-access.txt` con permisos privados. Son cuentas reales de prueba y una búsqueda real opcional; no se fabrican coincidencias. Si los destinos ya existen, usa la demo preparada o elige rutas nuevas. [Guion y preparación](docs/presentation/README.md).

La demo visual antigua en puerto 8767 conserva identidades simuladas y está separada de esta demo autenticada.

## Validación y accesibilidad

```sh
.venv/bin/python .agents/skills/dondequedo-review/scripts/verify_project.py --project .
node --test tests/accessibility.test.cjs
```

La batería cubre dominio, autenticación, medios, HTTP, MCP, entrega vinculada, permisos y despliegue. Las pruebas de MCP ejecutan procesos stdio reales. Las unitarias del modelo usan respuestas simuladas explícitas; las de OAuth usan RSA real e intercambio/JWK simulado. CI también valida JavaScript, Compose y build/smoke de la imagen sin descargar modelos.

La revisión de accesibilidad incluye axe local, teclado, foco, etiquetas, contraste y movimiento reducido. [Alcance y evidencias](docs/ACCESSIBILITY.md). No se presenta como certificación universal WCAG.

## Evaluación real de IA

Se conservaron dos corridas sobre **seis pares sintéticos con expectativas congeladas**: 5/6 cumplen; se recuperan los dos positivos, pero E02 sigue como falso positivo medium entre tres negativos. El ambiguo produce sugerencia media. Son dibujos técnicos, no una muestra representativa ni probabilidades calibradas. [Evidencia](docs/evidence/evaluation-2026-12-06-v2.json) · [Issue E02](https://github.com/rodriguezac/DondeQuedo/issues/3).

## Configuración externa pendiente

Google, Microsoft y SMTP están implementados, pero necesitan credenciales y pruebas externas. Sus botones permanecen deshabilitados sin configuración. El correo predeterminado se guarda en buzón local y no demuestra recepción externa ni SSO institucional. [Guía de activación](docs/CONFIGURACION-CORREO-SSO.md) · [Issue](https://github.com/rodriguezac/DondeQuedo/issues/4).

## Entregables y trazabilidad

- [Consigna registrada desde Teams](docs/CONSIGNA.md): repositorio Git con ramas, issues, commits humano/agente y PRs o equivalente; no prescribe GitHub exclusivamente.
- [Arquitectura final PNG](docs/specs/architecture-final.png) · [SVG](docs/specs/architecture-final.svg) · [draw.io editable](docs/specs/architecture-final.drawio) · [original](docs/specs/architecture-original.png).
- [Presentación de cinco láminas y guion de 3:40](docs/presentation/README.md).
- [Outcome](docs/specs/outcome.md), [reglas](docs/specs/business-rules.md), [API](docs/specs/api.md), [modelo de datos](docs/specs/data-model.md) y [arquitectura](docs/specs/architecture.md).
- [AI Development Log](docs/AI-DEVELOPMENT-LOG.md), [historial](docs/CHANGELOG.md), [revisión de 16 laboratorios](docs/course/LABORATORIOS.md) y [skill propia](.agents/skills/dondequedo-review/SKILL.md).
- [Issues](https://github.com/rodriguezac/DondeQuedo/issues), [PRs](https://github.com/rodriguezac/DondeQuedo/pulls) y [CI](https://github.com/rodriguezac/DondeQuedo/actions).

Las decisiones de la estudiante, contribuciones de agentes, errores y comprobaciones se distinguen en el log. No se inventa un porcentaje de aceleración ni aceptación humana. Leer las 16 guías no equivale a ejecutar todas sus prácticas. No se ha entregado el proyecto ni enviado mensajes al profesor desde esta tarea.
