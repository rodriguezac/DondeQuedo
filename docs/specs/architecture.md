# Arquitectura — local y publicación en nube

## Adaptación de nube — 14 de diciembre de 2026

Publicada y verificada en [Railway Free](https://dondequedo-production.up.railway.app/), con PostgreSQL/Storage privados de Supabase y búsqueda multimodal Gemini solo sobre ejemplos ficticios. La búsqueda completa se ejecutó desde el servidor público; Brevo HTTPS está activo y verificado; Google/Microsoft OIDC permanecen ocultos e inactivos.

```mermaid
flowchart LR
  U[Comunidad y personal] -->|HTTPS| R[Railway Free: interfaz y API Python ASGI]
  R --> D[(Supabase: PostgreSQL privado)]
  R --> S[Supabase Storage: fotos privadas]
  R --> A[Pipeline: analista y comparador]
  A --> M[MCP stdio: dos herramientas de lectura]
  M -->|Transacción READ ONLY| D
  A -->|Texto y fotos autorizadas| G[Gemini: solo ejemplos ficticios]
  R --> N[Cola de correo PostgreSQL]
  N -->|HTTPS; transporte activo| B[Brevo]
  R -.->|Credenciales pendientes| O[Google y Microsoft OIDC]
```

`database.py` mantiene SQLite para local y PostgreSQL para nube, con esquema sin acceso PUBLIC y transacciones de dominio. `cloud_storage.py` exige bucket privado; `cloud_ai.py` fija los endpoints de Gemini/Groq y valida JSON; Gemini demo permite solo el catálogo sintético exacto; `cloud_migrate.py` importa una instantánea sin sobrescribir un destino poblado. Railway ejecuta una única instancia Free. El arranque comprueba dependencias de nube y rechaza SQLite efímero. `render.yaml` conserva una alternativa no activada porque pidió tarjeta. Brevo HTTPS está activo con cola duradera mail_outbox; la evidencia de aceptación, reintento y recepción está en ../evidence/brevo-live-verification-2026-12-14.json. Detalles de secretos, recuperación y pruebas en `../../deploy/RAILWAY-SUPABASE.md`.

La fotografía requiere autorización explícita del usuario que la subió para adjuntarla a una petición externa. Las fotos anteriores conservan ai_consent=0. Cada búsqueda externa exige además confirmación; sin autorización fotográfica puede usar solo texto. Las pruebas privadas de reclamación nunca forman parte de MCP/modelo. La IA propone; el responsable verifica y entrega.

## Antecedente local verificado


## Extensión 0.4 implementada

Se añaden `mailer.py` (buzón privado local o SMTP/TLS con cola acotada), `oauth.py` (OIDC Google/Microsoft), `notifications.py` (avisos internos) y el vínculo transaccional de pérdidas/hallazgos en `service.py`. La interfaz conserva su estilo e incorpora confirmación/visibilidad de contraseña, verificación/recuperación, bandeja de avisos y métricas del responsable.

Google/Microsoft y SMTP están preparados pero **sin credenciales activas**; la prueba de correo es local, la de OAuth valida criptografía con intercambio/JWK simulado. No se afirma SSO institucional ni recepción de correos externos. Las URL de retorno y origen fijo se describen en CONFIGURACION-CORREO-SSO.md.

La evaluación reproducible de seis casos usa Ollama y MCP reales con imágenes sintéticas, corpus congelado y archivos de resultados nuevos por corrida. Resultado observado: 5/6; persiste un falso positivo. La skill propia `.agents/skills/dondequedo-review` incluye verificador probado; es un procedimiento del agente de desarrollo, no un tercer agente autónomo del producto.


Antecedente documentado al **6 de diciembre de 2026**. Se conserva `architecture-original.png` y `.drawio` como propuesta original; el diagrama final está disponible en `architecture-final.png`, `.svg` y `.drawio`.

## Aplicación principal integrada

Navegador → HTML/CSS/JavaScript → `app_server.py` en loopback → módulos de dominio, cuentas, fotografías y coincidencias → SQLite y archivos privados.

- **Interfaz:** portada `/`, aplicación `/app` y acceso `/login`, con identidad visual compartida. Los perfiles estudiante/comunidad son preferencias de experiencia; el rol de responsable proviene de la cuenta del servidor.
- **Dominio (`service.py`):** reportes, reglas de reclamación, devolución, permisos y auditoría transaccional.
- **Cuentas (`auth.py`):** usuarios persistentes, contraseñas Argon2id, sesiones con token hasheado, expiración, CSRF y límites de intentos. Verificación y recuperación de contraseña implementadas; OIDC Google/Microsoft preparado, sin credenciales externas activas. Personal responsable mediante CLI local `manage.py`.
- **Fotografías (`media.py`):** validación de contenido/tamaño/dimensiones, hasta cinco fotos estáticas por reporte, recodificación sin metadatos heredados, permisos de subida y lectura autenticada. Archivos fuera del directorio estático.
- **Datos:** base predeterminada `var/app.sqlite3`, fotografías `var/private-photos`. La aplicación de desarrollo escucha en `127.0.0.1:8765`. El despliegue Docker local usa `127.0.0.1:8780`; producción incorpora ASGI/Uvicorn y Caddy con HTTPS, pendiente de dominio público.

El HTTP exige Host permitido, Origin de POST y CSRF en escrituras autenticadas. Producción fija el origen HTTPS y cookies Secure; solo confía en la IP de cliente sobrescrita por el proxy explícitamente autorizado. Los reportes son visibles para miembros autenticados. La evidencia de reclamación solo la consulta su autor o el responsable y no se entrega al análisis de coincidencias.

## MCP real para contexto autorizado

`MatchingService` inicia un proceso stdio con el SDK oficial MCP v1. El proceso recibe actor y fuente fijados por el backend y abre SQLite con `mode=ro`/`query_only`. Inicializa cliente, descubre las herramientas y ejecuta consultas reales:

- `search_candidate_reports(limit)`: fuente y candidatos abiertos de tipo opuesto, priorizando categoría y fechas.
- `get_report_for_matching(report_id)`: exclusivamente fuente o IDs ya recuperados por la sesión.

Cada llamada comprueba al actor en `users` y propiedad/rol real. Retorna solo campos públicos, con correos accidentales omitidos del texto y metadatos de fotografías; no entrega identidad de cuentas, evidencia, nombres de archivos o rutas físicas. No existen herramientas de aprobación/devolución.

La integración es un servidor y cliente MCP reales, no un cambio de nombre de las rutas HTTP ni un plugin externo del entorno de desarrollo.

## Dos roles generativos en pipeline fijo

El coordinador de `matching.py` fija orden, límites y efectos. **No se presenta como agent loop autónomo decidido por el LLM.**

1. MCP obtiene fuente y hasta cuatro candidatos.
2. **Analista de atributos** usa `/api/chat` de Ollama con texto y hasta una foto por reporte, reducida a 640 píxeles. Extrae atributos observables e incógnitas con esquema JSON estricto.
3. **Comparador** recibe esos atributos con un prompt distinto y produce similitud `low/medium/high`, explicación en español y diferencias. No existe un tercer redactor: la explicación la redacta este rol.
4. Código determinista valida esquema, IDs recuperados y duplicados; descarta nivel bajo. Guarda sugerencias y trazas en `match_runs`/`matches` sin cambiar reportes o reclamaciones.

Modelo configurado: `gemma3:4b` en Ollama local `127.0.0.1:11434`. Un worker, tres ejecuciones totales, máximo cuatro candidatos, consulta MCP limitada a 30 segundos, timeout de 120 segundos por llamada al modelo, contexto 4096 y salida máxima 600 tokens por llamada. `status()` consulta solo metadatos y cachea 15 segundos; no hace inferencia.

Descripciones e imágenes son datos no confiables. Las instrucciones del modelo no pueden elevar permisos o ejecutar acciones porque no tiene esas herramientas; la salida se valida fuera de él. Esto no garantiza cero alucinaciones o inmunidad a Prompt Injection. La similitud tampoco es probabilidad calibrada de propiedad. El responsable verifica antes de entregar.

## Evidencia y estado de validación

Las pruebas del servidor MCP ejecutan handshake, descubrimiento y llamadas stdio reales. Las pruebas unitarias del pipeline simulan explícitamente las respuestas del modelo. La integración HTTP se valida por separado con actores/sesiones y recursos temporales.

La descarga se completó y el coordinador ejecutó un primer smoke multimodal **real** con fotografías sintéticas de una botella azul con franja amarilla. `docs/evidence/multimodal-live.json` registra modelo disponible con visión, traza MCP, extracción desde texto/foto y ejecución `completed` con el candidato esperado. Esto verifica una ruta técnica de extremo a extremo, no exactitud general, calibración ni resistencia a todos los ataques.

La primera explicación incluyó `unknown` como diferencia y afirmó que las fotos eran idénticas, aunque el comparador recibe solo atributos extraídos. A partir de ese resultado se corrigió el prompt del comparador: diferencias vacías si no son observables y prohibición de afirmar comparación directa de fotos. La segunda inferencia posterior al ajuste se inició desde la web y terminó con el candidato esperado, explicación basada en atributos y diferencias vacías. Evidencia `../evidence/multimodal-ui-live.json` y captura `../evidence/matches-live.jpg`. Son dos ejecuciones del mismo caso positivo sintético; no una evaluación general de exactitud.

El resto de la aplicación sigue funcionando sin depender del modelo: guarda el reporte y mantiene la búsqueda manual disponible. Los tests simulados no se reinterpretan como inferencia live.

## Demo anterior y compatibilidad

`demo_server.py` usa frontend `demo_web/`, base `var/demo-web.sqlite3` y **puerto 8767**, con identidades simuladas. Es una demo visual separada, no autenticación real ni evidencia de inferencia. `server.py` conserva una API antigua por tokens de desarrollo para pruebas anteriores. La entrada principal actual es `app_server.py`.

## Objetivo pendiente

Ampliar la evaluación más allá de seis pares sintéticos con fotografías naturales y dominio propio autenticado (DKIM/DMARC). Brevo HTTPS ya está activo y verificado en Railway (`external_delivery: true`), y la evaluación congelada de seis pares sintéticos alcanza `6/6` tanto en Ollama (`gemma3:4b`) como en Gemini (`gemini-3.5-flash-lite`) tras añadir restricción `enum` de IDs y comprobación determinista de conflictos (`match_consistency.py`). Google/Microsoft permanecen ocultos fuera del alcance actual por decisión de Angélica. Los avisos, recuperación de cuenta, vínculos, paginación en servidor y métricas ya están implementados. Docker local fue ejecutado; el despliegue público actual de Railway se comprobó de forma separada. La guía permite local/nube/híbrido; no se presupone una plataforma obligatoria.
