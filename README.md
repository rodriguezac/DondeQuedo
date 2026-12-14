# DóndeQuedó

### Lo perdido tiene punto de encuentro.

**DóndeQuedó** es una aplicación web para gestionar objetos perdidos y encontrados en entornos universitarios. Reúne reportes, fotografías, posibles coincidencias y reclamaciones en un mismo lugar, para acompañar a la comunidad desde la búsqueda de un objeto hasta su devolución verificada.

La aplicación utiliza IA generativa multimodal para analizar descripciones e imágenes y sugerir coincidencias explicadas. La verificación de propiedad y la entrega del objeto están a cargo del personal responsable.

[![Verificación y construcción](https://github.com/rodriguezac/DondeQuedo/actions/workflows/ci.yml/badge.svg)](https://github.com/rodriguezac/DondeQuedo/actions/workflows/ci.yml)

**Demo pública:** [Abrir DóndeQuedó](https://dondequedo-production.up.railway.app/) · Railway Free + Supabase. La demo de Gemini usa solo objetos ficticios.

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

- **Cuentas de usuario:** registro, inicio y cierre de sesión, verificación de correo y recuperación de contraseña mediante enlaces de un solo uso.
- **Reportes de objetos:** registro de pérdidas y hallazgos con descripción, categoría, ubicación, fecha y hasta tres fotografías.
- **Búsqueda y filtros:** consulta en el servidor por texto, categoría, lugar y tipo; páginas de 9 reportes y 6 avisos que permiten recorrer más de 100 registros.
- **Coincidencias con IA:** comparación de descripciones y fotografías, con una explicación de similitudes y diferencias.
- **Reclamaciones:** envío de información privada que ayude a demostrar la propiedad y consulta del estado de la solicitud.
- **Gestión de devoluciones:** revisión de reclamaciones, vinculación de pérdida y hallazgo y cierre de ambos reportes al registrar la entrega.
- **Notificaciones:** avisos de coincidencias al dueño de la búsqueda y a quien reportó la pérdida; correo al email registrado de esta última persona, mediante SMTP configurado o buzón privado local. Avisos internos para cambios en las reclamaciones, papelera para eliminarlos de tu bandeja y opción Deshacer.
- **Indicadores:** consulta de recuperaciones y tiempos de devolución para el personal responsable.

## ¿Cómo funciona?

1. **Reporta:** crea una cuenta y registra el objeto que perdiste o encontraste.
2. **Busca coincidencias:** explora los reportes o solicita una comparación con IA.
3. **Reclama:** si identificas un objeto que podría ser tuyo, aporta un detalle privado para su verificación.
4. **Recupera:** el personal responsable revisa la solicitud y, cuando corresponde, registra la devolución y el cierre del caso.

## IA y arquitectura

El análisis de coincidencias utiliza dos roles en una secuencia controlada: uno extrae atributos del objeto a partir de texto e imágenes y otro compara esos atributos y explica las posibles coincidencias. Las herramientas **MCP** consultan reportes candidatos con acceso de solo lectura. El modelo se ejecuta localmente mediante **Ollama y Gemma 3**.

La IA ofrece sugerencias; no acredita la propiedad ni aprueba reclamaciones o entregas.

![Arquitectura de DóndeQuedó](docs/specs/architecture-final.png)

[Descripción de la arquitectura](docs/specs/architecture.md) · [Diagrama editable en draw.io](docs/specs/architecture-final.drawio)

## Tecnologías

- **Interfaz:** HTML, CSS y JavaScript.
- **Backend:** Python, API HTTP y servidor ASGI con Uvicorn para despliegue.
- **Persistencia:** SQLite y almacenamiento privado de fotografías.
- **IA:** Ollama, Gemma 3 con visión y SDK oficial de MCP.
- **Autenticación:** Argon2id para contraseñas, sesiones y permisos validados en el servidor; integraciones OIDC para Google y Microsoft, ocultas en la interfaz mientras estén inactivas.
- **Despliegue y calidad:** Docker, Docker Compose, Caddy, GitHub Actions, unittest, Node.js y axe-core.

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

La aplicación está publicada en [dondequedo-production.up.railway.app](https://dondequedo-production.up.railway.app/), con Railway Free, PostgreSQL y Storage privado de Supabase. Funciona sin mantener encendida la Mac. Las cuentas y datos existentes se migraron conservando el origen local como respaldo; hay que iniciar sesión de nuevo.

Gemini gratuito solo analiza los dos ejemplos ficticios autorizados. Se verificó una búsqueda real ejecutada desde Railway con MCP, dos análisis multimodales y una coincidencia guardada. Los reportes reales permanecen fuera de Gemini. Consulta la [guía de Railway](deploy/RAILWAY-SUPABASE.md) y la [evidencia pública](docs/evidence/railway-public-verification-2026-12-14.json).

El plan gratuito duerme con inactividad y se detiene si agota su crédito mensual. Brevo y Google/Microsoft OIDC aún necesitan activación externa. [Render](deploy/RENDER-SUPABASE.md) queda como alternativa preparada que no se activó porque pidió tarjeta.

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

En desarrollo, los mensajes de verificación, recuperación y coincidencias se guardan en un buzón local. El envío por SMTP y el acceso con Google o Microsoft requieren configuración externa. Consulta la [guía de correo e inicio de sesión](docs/CONFIGURACION-CORREO-SSO.md).

## Pruebas

Desde la raíz del proyecto, con las dependencias instaladas:

```sh
.venv/bin/python -m unittest discover -s tests -v
node --test tests/accessibility.test.cjs
```

Las pruebas cubren reglas de negocio, cuentas, permisos, fotografías, reclamaciones, devoluciones, API, MCP y configuración de despliegue. GitHub Actions también valida JavaScript y construye y comprueba la imagen Docker.

Las pruebas unitarias del modelo utilizan respuestas simuladas. Las ejecuciones con IA real se documentan por separado en las [evidencias](docs/evidence/evaluation-2026-12-06-v2.json). La revisión de accesibilidad y su alcance están en [ACCESSIBILITY.md](docs/ACCESSIBILITY.md).

## Estado del proyecto

Prototipo académico funcional con autenticación, reportes, fotografías, coincidencias con IA local y proceso de reclamación y devolución. Incluye despliegue local con Docker y configuración para HTTPS.

- **Integraciones externas:** Google, Microsoft y SMTP están implementados; su activación y prueba con credenciales reales están pendientes.
- **Publicación:** el proyecto se ejecuta localmente; el alojamiento público y el dominio no están configurados.
- **Evaluación de IA:** cinco de seis pares sintéticos cumplen los criterios definidos. Se conserva un falso positivo para seguimiento; este resultado no representa precisión sobre objetos reales. [Seguimiento de IA](https://github.com/rodriguezac/DondeQuedo/issues/3).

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
