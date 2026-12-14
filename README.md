# DóndeQuedó

### Lo perdido tiene punto de encuentro.

**DóndeQuedó** es una aplicación web para gestionar objetos perdidos y encontrados en entornos universitarios. Reúne reportes, fotografías, posibles coincidencias y reclamaciones en un mismo lugar, para acompañar a la comunidad desde la búsqueda de un objeto hasta su devolución verificada.

La aplicación utiliza IA generativa multimodal para analizar descripciones e imágenes y sugerir coincidencias explicadas. La verificación de propiedad y la entrega del objeto están a cargo del personal responsable.

[![Verificación y construcción](https://github.com/rodriguezac/DondeQuedo/actions/workflows/ci.yml/badge.svg)](https://github.com/rodriguezac/DondeQuedo/actions/workflows/ci.yml)

**Demo pública:** [Abrir DóndeQuedó](https://dondequedo-production.up.railway.app/) · Railway Free + Supabase + Brevo HTTPS. La demo de Gemini usa solo objetos ficticios.

## El problema

En la universidad, la información sobre objetos perdidos suele quedar dispersa entre grupos de mensajería, publicaciones y consultas presenciales. Esto dificulta encontrar reportes relacionados y conocer qué ocurrió con una reclamación.

DóndeQuedó propone un punto de encuentro para organizar esa información, conectar a quien pierde un objeto con quien lo encuentra y dar seguimiento al proceso de recuperación.

## Objetivo

Facilitar la recuperación de objetos dentro del campus, reduciendo el esfuerzo de búsqueda y ofreciendo un proceso de reclamación y devolución con seguimiento. El impacto en tiempos y recuperaciones deberá medirse durante un piloto con usuarios reales.

## ¿A quién está dirigida?

- **Comunidad universitaria:** estudiantes, docentes y colaboradores que necesitan buscar un objeto perdido o reportar uno encontrado.
- **Personal responsable:** personas autorizadas para revisar reclamaciones, verificar la propiedad y registrar las devoluciones.

Una misma cuenta de la comunidad puede reportar pérdidas y hallazgos. El perfil de navegación no otorga permisos de personal responsable.

## Funcionalidades

- **Cuentas de usuario:** registro, inicio y cierre de sesión, verificación de correo y recuperación de contraseña mediante enlaces de un solo uso. La portada muestra «Volver a mi cuenta» cuando ya existe sesión activa.
- **Reportes de objetos:** registro de pérdidas y hallazgos con descripción, categoría, ubicación (con autocompletado en vivo de ubicaciones del Campus Central UTP, incluidos Parque Pitágoras, Parque Ecológico “El Aljibe” y Puentes), fecha y hasta cinco fotografías privadas.
- **Búsqueda, filtros y Reencuentros:** consulta en el servidor por texto, categoría, edificio del campus y tipo; pestaña dedicada **Reencuentros** para los objetos ya devueltos (sin duplicar pérdida y hallazgo) y paginación real de 9 reportes y 6 avisos por página más allá de 100 registros.
- **Coincidencias con IA:** comparación multimodal de descripciones y fotografías autorizadas, explicación de similitudes y diferencias, y comprobación determinista de conflictos explícitos (`match_consistency.py`).
- **Reclamaciones:** envío de evidencia privada que ayude a demostrar la propiedad, seguimiento por etapas con código de caso (`#XXXXXXXX`), consulta de instrucciones de retiro y celebración con confetti al completar el reencuentro.
- **Panel del responsable:** aterrizaje directo para custodia con resumen operativo, pestañas por etapa (*Por revisar*, *Listas para entrega*, *Historial*), expediente comparativo con fotos y datos del solicitante (solo personal), aprobación guiada con instrucciones de retiro y precarga de pérdida vinculable, y confirmación física atómica con auditoría y confetti.
- **Notificaciones y correo transaccional:** bandeja interna con papelera reversible (*Deshacer*) y correos reales vía **Brevo API HTTPS** (o SMTP/buzón local en desarrollo) para verificación, recuperación, coincidencias encontradas, aprobación con instrucciones de retiro y agradecimiento al cerrar el reencuentro, respaldados por cola duradera `mail_outbox`.
- **Indicadores:** consulta de recuperaciones emparejadas, entregas sin pérdida vinculada, tasa y tiempo mediano de devolución para el personal responsable.

## ¿Cómo funciona?

1. **Reporta:** crea una cuenta y registra el objeto que perdiste o encontraste indicando edificio, detalles visibles y fotografías opcionales.
2. **Busca coincidencias:** explora los reportes activos del campus o solicita una comparación con IA.
3. **Reclama:** si identificas un objeto que podría ser tuyo, aporta un detalle privado para su verificación.
4. **Coordina y recupera:** el personal responsable compara la evidencia privada, aprueba con instrucciones de retiro, vincula la pérdida si existe y confirma la entrega física cerrando ambos reportes con auditoría, aviso y correo de reencuentro.

## IA y arquitectura

El análisis de coincidencias utiliza dos roles en una secuencia controlada por el backend: el **Analista de atributos** extrae características observables de texto e imágenes autorizadas y el **Comparador** contrasta candidatos y explica similitudes y diferencias. Las herramientas **MCP** (stdio real) consultan candidatos con acceso estrictamente de solo lectura y sin evidencia privada. El modelo se ejecuta localmente mediante **Ollama (`gemma3:4b`)** o en la nube con **Gemini (`gemini-3.5-flash-lite`)** limitado al catálogo sintético verificado.

Además, el coordinador restringe los IDs por esquema y aplica `match_consistency.py` para descartar sugerencias con categorías específicas o códigos explícitos de etiqueta incompatibles. La IA ofrece sugerencias orientativas; nunca acredita propiedad ni aprueba reclamaciones o entregas.

![Arquitectura de DóndeQuedó](docs/specs/architecture-final.png)

[Descripción de la arquitectura](docs/specs/architecture.md) · [Diagrama editable en draw.io](docs/specs/architecture-final.drawio)

## Tecnologías

- **Interfaz:** HTML, CSS y JavaScript accesibles sin dependencias externas (respetando CSP estricta y `prefers-reduced-motion`).
- **Backend:** Python 3.14, API HTTP y servidor ASGI con Uvicorn para despliegue.
- **Persistencia:** SQLite + almacenamiento local privado en desarrollo; PostgreSQL privado y Supabase Storage privado en la nube.
- **IA:** Ollama (`gemma3:4b` con visión en local), Gemini (`gemini-3.5-flash-lite` para demo sintética en nube) y SDK oficial de MCP.
- **Correo transaccional:** Brevo API HTTPS activo en producción con cola duradera `mail_outbox` (más soporte SMTP/TLS y buzón `.eml` privado en local).
- **Autenticación:** Argon2id para contraseñas, sesiones con hash y CSRF; integraciones OIDC para Google y Microsoft implementadas y ocultas en la interfaz mientras estén inactivas.
- **Despliegue y calidad:** Railway Free, Docker, Docker Compose, Caddy, GitHub Actions, `unittest`, Node.js y `axe-core`.

## Instalación y ejecución

### Requisitos

- Python **3.14**, versión utilizada para las dependencias fijadas y CI.
- Git para clonar el repositorio.
- Ollama y el modelo `gemma3:4b` para utilizar las coincidencias con IA.
- Node.js **22** para ejecutar las pruebas de JavaScript.

La gestión de reportes y la búsqueda manual funcionan sin el modelo de IA.

### Iniciar la aplicación

```sh
git clone https://github.com/rodriguezac/DondeQuedo.git
cd DondeQuedo
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m campus_recupera.app_server
```

Abre [http://127.0.0.1:8765](http://127.0.0.1:8765). Puedes crear tu cuenta desde la pantalla de acceso.

Estos comandos utilizan la estructura del entorno virtual en macOS/Linux. En Windows, utiliza `py -3.14` y sustituye `.venv/bin/python` por `.venv\Scripts\python.exe`.

### Habilitar la IA local

Con Ollama instalado y en ejecución:

```sh
ollama pull gemma3:4b
```

La aplicación se conecta a Ollama en `http://127.0.0.1:11434`. La inferencia requiere memoria disponible y su duración depende del equipo.

### Crear una cuenta de personal responsable

El registro web crea cuentas de la comunidad. Para crear personal autorizado, ejecuta desde la raíz del proyecto:

```sh
.venv/bin/python -m campus_recupera.manage create-custodian \
  --name "Responsable" --email "responsable@example.test"
```

La herramienta solicita y confirma la contraseña de forma interactiva. Después, inicia sesión en `/login` con esa cuenta: aparecerá «Panel del responsable» e «Indicadores». El registro público nunca concede este rol.

### Publicación en internet

La aplicación está publicada en [dondequedo-production.up.railway.app](https://dondequedo-production.up.railway.app/), con Railway Free, PostgreSQL y Storage privado de Supabase, y correo transaccional real mediante **Brevo API HTTPS** (`external_delivery: true`). Funciona sin mantener encendida la Mac.

Gemini gratuito solo analiza los ejemplos ficticios verificados por hash; los reportes reales permanecen fuera de Gemini. Consulta la [guía de Railway](deploy/RAILWAY-SUPABASE.md), la [evidencia pública](docs/evidence/railway-public-verification-2026-12-14.json) y la [evidencia de Brevo](docs/evidence/brevo-live-verification-2026-12-14.json).

El plan gratuito duerme con inactividad y se detiene si agota su crédito mensual; al actualizar `main`, aplica el cambio desde Railway (*Settings → Source → Check for updates → Update → Deploy*). Google/Microsoft OIDC permanecen ocultos fuera del alcance actual. [Render](deploy/RENDER-SUPABASE.md) queda como alternativa preparada que no se activó porque pidió tarjeta.

### Ejecutar con Docker

Como alternativa, con Docker y Docker Compose disponibles:

```sh
docker compose -f compose.local.yaml up -d --build
```

Abre [http://127.0.0.1:8780](http://127.0.0.1:8780). Este perfil usa un volumen persistente separado y permite utilizar el flujo manual; no incluye el modelo de IA.

Para configurar aplicación, Ollama y HTTPS con Caddy, consulta la [guía de despliegue](deploy/DEPLOYMENT.md).

## Configuración y privacidad

La aplicación guarda su base de datos, fotografías y buzones de desarrollo dentro de `var/`, excluido del repositorio. Las fotografías de los reportes requieren una sesión de la comunidad; la evidencia de una reclamación solo es accesible para su autor y el personal responsable.

La plantilla [`.env.example`](.env.example) documenta las variables de correo y proveedores de identidad. La aplicación lee variables de entorno y **no carga automáticamente archivos `.env`**. Las credenciales deben permanecer fuera de Git.

En desarrollo, los correos se guardan en el buzón privado local (`var/private-mailbox`). En Railway está activo **Brevo API HTTPS** (`DQ_MAIL_TRANSPORT=brevo`, `DQ_BREVO_API_KEY`, `DQ_SMTP_FROM`) con cola duradera `mail_outbox` en PostgreSQL y verificación real de entrega y reintento. Consulta la [guía de correo e inicio de sesión](docs/CONFIGURACION-CORREO-SSO.md).

## Pruebas

Desde la raíz del proyecto, con las dependencias instaladas:

```sh
.venv/bin/python -m unittest discover -s tests -v
node --test tests/*.test.cjs
```

La suite actual comprende **154 pruebas Python** y **35 pruebas Node.js** que cubren reglas de negocio, cuentas, permisos, fotografías privadas, reclamaciones, coordinación de retiro, devoluciones atómicas, paginación en servidor, API, MCP, consistencia de coincidencias, evaluador en nube, accesibilidad y despliegue. GitHub Actions ejecuta las pruebas y construye y comprueba la imagen Docker.

Las pruebas unitarias del modelo utilizan respuestas simuladas. Las ejecuciones reales con IA y correo externo se documentan por separado:
- **Ollama (`gemma3:4b`):** [baseline `4/6`](docs/evidence/evaluation-2026-12-14-ollama-baseline.json) → [reevaluación `6/6` con `match_consistency.py`](docs/evidence/evaluation-2026-12-14-ollama-consistency.json).
- **Gemini (`gemini-3.5-flash-lite`):** [corrida 1 (`6/6`)](docs/evidence/evaluation-2026-12-14-gemini.json) y [corrida 2 (`6/6`)](docs/evidence/evaluation-2026-12-14-gemini-consistency.json).
- **Correo externo Brevo HTTPS y despliegue:** [verificación Brevo](docs/evidence/brevo-live-verification-2026-12-14.json) y [verificación Railway](docs/evidence/railway-public-verification-2026-12-14.json).
- **Accesibilidad:** [ACCESSIBILITY.md](docs/ACCESSIBILITY.md).

## Estado del proyecto

Prototipo académico completo y publicado con autenticación, reportes, fotografías privadas, coincidencias con IA multimodal (local y nube sintética), panel del responsable con coordinación de retiro, correo transaccional real, paginación en servidor, despliegue en Railway/Supabase y Docker/Caddy.

- **Publicación y persistencia:** activo en [dondequedo-production.up.railway.app](https://dondequedo-production.up.railway.app/) (Railway Free + Supabase privado), con persistencia comprobada tras reinicio ([#1](https://github.com/rodriguezac/DondeQuedo/issues/1)).
- **Correo externo (Brevo HTTPS):** activo y verificado en producción (`external_delivery: true`, [#4](https://github.com/rodriguezac/DondeQuedo/issues/4)); al usar remitente `@gmail.com` sin dominio propio autenticado (DKIM/DMARC), algunos buzones pueden clasificar los envíos en spam. En producción universitaria se recomienda dominio institucional.
- **Evaluación de IA (`6/6` sintético):** tanto Ollama local (`gemma3:4b`, [#3](https://github.com/rodriguezac/DondeQuedo/issues/3)) como Gemini (`gemini-3.5-flash-lite`, [#12](https://github.com/rodriguezac/DondeQuedo/issues/12)) cumplen `6/6` en el corpus congelado de seis pares sintéticos (`0` falsos positivos, `0` errores, `0` violaciones de seguridad). Este resultado técnico no representa precisión poblacional ni desempeño con fotografías naturales.
- **Google/Microsoft OIDC:** implementados en servidor y ocultos en la interfaz por decisión de la autora mientras no existan credenciales institucionales activas ([#11](https://github.com/rodriguezac/DondeQuedo/issues/11)).
- **Pendiente humano de cierre:** ensayo de la presentación final ([#2](https://github.com/rodriguezac/DondeQuedo/issues/2)) y entrega en MS Teams.

## Documentación

- [Problema y resultado esperado](docs/specs/outcome.md).
- [Reglas de negocio](docs/specs/business-rules.md), [API](docs/specs/api.md) y [modelo de datos](docs/specs/data-model.md).
- [Criterios de aceptación](docs/specs/acceptance-criteria.md) y [spec de uso de IA](docs/specs/ai-log.md).
- [Presentación y preparación de la demo](docs/presentation/README.md), [preguntas y ensayo](docs/presentation/PREGUNTAS-Y-ENSAYO.md).
- [AI Development Log](docs/AI-DEVELOPMENT-LOG.md): aportes de los agentes, decisiones y correcciones durante el desarrollo.
- [Historial de cambios](docs/CHANGELOG.md), [backlog](docs/issues/BACKLOG.md) y [conceptos de los 16 laboratorios](docs/course/LABORATORIOS.md).
- [Issues del repositorio](https://github.com/rodriguezac/DondeQuedo/issues).

## Contexto académico

Proyecto final de **DSaIA-242**, **Tópicos Especiales II**, en la **Universidad Tecnológica de Panamá**, enfocado en aplicar IA generativa y agentes al ciclo de desarrollo de software.

**Autora:** Angélica Rodríguez.

**Facilitador:** Regis Rivera.
