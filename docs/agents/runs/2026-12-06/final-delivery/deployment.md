# Despliegue local y preparación de producción

Agente: `/root/analisis`. Fecha: 6 de diciembre de 2026. Alcance autorizado: backend de despliegue, configuración Docker/CI y pruebas. Sin commits, publicación de datos, provisión de hosting ni contratación de servicios.

## Resultado observado

Se construyó y desplegó una imagen real Linux ARM64 con Docker Desktop 29.3.1. La web queda operativa en **http://127.0.0.1:8780**, separada de la aplicación nativa en 8765. Es un **despliegue local**, no una publicación pública ni una comprobación de TLS en Internet.

`docker compose -f compose.local.yaml up --build --detach` levanta `campusrecupera-app-1`, imagen `dondequedo:local`, volumen nombrado `campusrecupera_local_app_data` y puerto publicado exclusivamente en loopback. El proceso usa UID/GID 10001, sistema de archivos raíz de solo lectura, `/tmp` temporal limitado, capacidades eliminadas y prohibición de privilegios nuevos. SQLite se comprobó con modo `0600` bajo `/data`; fotografías y buzón de correo residen también en ese volumen privado, fuera de los directorios web.

Prueba HTTP real del contenedor:

- `/health`: 200.
- Host ajeno, incluso con `X-Forwarded-Host` del origen permitido: 403.
- Consulta anónima de reportes: 401.
- Registro de una cuenta sintética, creación de un reporte ficticio, reinicio del contenedor y nuevo login: correctos. El mismo reporte se recuperó después del reinicio, comprobando persistencia real.
- `/api/auth/config`: correo local con `external_delivery=false`; Google y Microsoft deshabilitados.
- Healthcheck ejecutado dentro del contenedor: correcto.

Las contraseñas y cookies sintéticas no se imprimieron ni se guardaron como evidencia. El volumen local conserva una cuenta y un reporte claramente ficticios de esta prueba. No se usó la base nativa ni se modificaron modelos del host.

## Arquitectura implementada

Uvicorn, fijado en `requirements-lock.txt` y declarado como dependencia directa, sirve un adaptador ASGI que reutiliza el despacho existente sin iniciar `http.server` en producción. La entrada captura encabezados y una cantidad acotada de bytes, ejecuta el trabajo síncrono fuera del event loop y conserva las rutas y permisos del dominio.

El adaptador rechaza encabezados de seguridad duplicados, framing ambiguo, `Transfer-Encoding`, longitudes incorrectas y cuerpos mayores de 6 MiB. La recepción completa tiene un plazo de 30 segundos. Uvicorn limita concurrencia a 32, utiliza un solo proceso y deshabilita registros de acceso y confianza en encabezados proxy. Un proceso evita multiplicar las colas locales de inferencia/correo; SQLite sigue siendo almacenamiento para una instancia, no una base distribuida.

Producción exige `DQ_PUBLIC_ORIGIN=https://dominio` fijo. Host debe coincidir exactamente con ese origen; cada POST requiere Origin coincidente y se conserva el token CSRF de sesión. Las cookies de sesión y OAuth incluyen Secure bajo HTTPS, y las respuestas del handler incluyen HSTS. Los enlaces de correo y callbacks OAuth usan el origen configurado; `DQ_BASE_URL` divergente provoca fallo de arranque. `Forwarded` y `X-Forwarded-*` no eligen host, esquema, identidad ni enlaces.

El modo `DQ_DEPLOY_MODE=local` es explícito: admite HTTP únicamente para loopback (127.0.0.1, localhost o ::1). La configuración local fija `http://127.0.0.1:8780`, conserva comprobaciones de Host/Origin y CSRF y no añade Secure/HSTS a HTTP local. Un origen HTTP de otro host continúa bloqueado.

## Configuración disponible

- `Dockerfile`: Python 3.14 base fijada por digest, dependencias versionadas, usuario sin privilegios, healthcheck y volumen `/data`. El contexto Docker admite únicamente el código de aplicación y lock; excluye datos, `.env`, `.git`, pruebas, informes y material del usuario.
- `compose.local.yaml`: despliegue local autónomo ya ejecutado. No descarga modelos, no requiere credenciales y permite usar reportes, búsquedas y reclamaciones manuales. La IA de este contenedor no está disponible hasta configurar su servidor/modelo; la inferencia nativa del host es otro entorno.
- `compose.yaml`: configuración de app + Ollama privado sin puerto publicado y con funciones cloud deshabilitadas; perfil opcional `https` con Caddy. Python, Ollama 0.32.1 y Caddy 2.10.2 se fijan por digest de manifiesto observado en Docker Registry. No se levantó este conjunto con TLS ni se descargó otro modelo.
- `deploy/Caddyfile`: proxy TLS que conserva Host, con límite de cuerpo de 6 MB. Requiere dominio real, DNS y puertos 80/443 alcanzables; no se declara completado antes de comprobar esas condiciones.
- `deploy/runtime.env.example`: nombres de configuración sin secretos. La copia `.env.production` se ignora en Git; usar permisos `0600` y proporcionar credenciales solo en el entorno de ejecución. Correo real y OAuth continúan opcionales, inactivos por defecto.

Ejemplo de arranque para un administrador que ya dispone de servidor y dominio: establecer `DQ_PUBLIC_ORIGIN=https://su-dominio` y `DQ_DOMAIN=su-dominio`; preparar `.env.production` si necesita correo/OAuth; ejecutar `docker compose --profile https up --build --detach`; después descargar explícitamente `docker compose exec ollama ollama pull gemma3:4b`. Estos pasos están preparados, **no ejecutados** como publicación pública. No existe alta automática de custodios ni credenciales predeterminadas: se usa el comando de provisión interactiva existente dentro del contenedor.

La URL del modelo nunca proviene del navegador ni de un reporte. Se permite loopback o, exclusivamente con `DQ_OLLAMA_ALLOW_CONTAINER=1`, el hostname exacto `ollama` en puerto 11434. No se admite una lista arbitraria de destinos externos, rutas, query strings ni credenciales en esa URL. MCP continúa siendo stdio y recibe contexto del backend autenticado.

Presupuesto inicial de recursos del compose, pendiente de medir con carga: app hasta 1 GiB / 2 CPU, Ollama hasta 8 GiB / 4 CPU, una inferencia simultánea y contexto de 4096. Reservar memoria adicional para el sistema operativo y espacio para imágenes, volumen y fotografías; los pesos de Gemma 3 4B rondan 3.4 GB en el entorno nativo observado. No es una garantía de latencia o capacidad. No hay GPU ni servicios de pago configurados.

El volumen debe respaldarse con la API de backup de SQLite y copias de fotografías/buzón con permisos privados; no basta copiar en caliente solo el archivo principal. No ejecutar `docker compose down --volumes` sobre datos que se quieran conservar. Escalar múltiples réplicas requeriría almacenamiento y colas compartidos, fuera de este cambio.

## Validación y CI

La batería completa previa a la última prueba de modo local pasó **102 pruebas** en 28.549 s con el validador reproducible del skill del proyecto; también comprobó sintaxis de los seis scripts registrados y `git diff --check`. La batería de despliegue final pasó **9/9**: Host/Origin, cookies Secure, CSRF real, OAuth con doble explícito, aislamiento de archivos privados, framing/límites, desconexión y cierre de recursos, configuración que falla cerrada, modo HTTP local y allowlist concreta de Ollama. No se ejecuta inferencia real en estos unit tests. La prueba local de persistencia descrita arriba utilizó el contenedor real, no un doble.

`.github/workflows/ci.yml` prepara Python 3.14 y Node 22, instala el lock, ejecuta el validador del proyecto, valida Compose, construye la imagen y hace un smoke HTTP del contenedor sin modelo, secretos ni correo externo. Tiene permisos `contents: read`, plazo de 15 minutos y limpieza del contenedor. La ejecución real del workflow en GitHub la coordina `/root`; este informe no afirma que CI remoto ya esté verde ni que exista un despliegue público.

## Fuentes primarias consultadas

- Uvicorn, [despliegue](https://uvicorn.dev/deployment/) y [configuración](https://uvicorn.dev/settings/): proceso, proxy y límites del servidor.
- Ollama, [Docker](https://docs.ollama.com/docker) y [FAQ](https://docs.ollama.com/faq): ejecución y almacenamiento del servicio de modelos. Los recursos de compose son una decisión técnica del proyecto, no un benchmark del proveedor.
- Registro Docker: manifiestos de `python:3.14-slim`, `ollama/ollama:0.32.1` y `caddy:2.10.2` consultados con herramientas Docker; los digest concretos se conservan en las configuraciones.

## Límites y pendientes concretos

La web Docker local está desplegada y comprobada. Falta comprobar CI remoto tras publicar el cambio; faltan dominio/hosting, HTTPS real, credenciales y pruebas externas de SMTP/OAuth si se solicita publicar en Internet. El contenedor local está operativo sin IA; para inferencia en el conjunto Docker debe iniciarse Ollama y proporcionar el modelo explícitamente. No se transfirieron fotografías de la comunidad a servicios externos. El servidor nativo 8765 permaneció disponible; el smoke ASGI temporal 8766 se detuvo y el contenedor de prueba temporal 18766 se eliminó. La instancia local definitiva 8780 queda encendida.


## Corrección de revisión R-FD01: presupuestos detrás de Caddy

La revisión independiente detectó que, al ignorar todos los encabezados proxy, el limitador persistente identificaba a todos los visitantes HTTPS por la IP compartida de Caddy. Se corrigió sin habilitar confianza general en `X-Forwarded-For` ni en el navegador: Caddy **sobrescribe** `X-DQ-Client-IP` con su `{remote_host}` de socket; ASGI solo lo acepta si el peer TCP inmediato está en `DQ_TRUSTED_PROXY_IPS`. La opción está vacía por defecto y admite únicamente IP literales exactas, sin nombres, rangos ni comodines.

El compose de producción asigna una red propia `172.29.247.0/28`: Caddy `.2`, app `.3`, Ollama `.4`. La app confía exclusivamente en `.2`. Si un administrador necesita cambiar esa subred por un conflicto de red, debe actualizar coordinadamente IP fija de Caddy y allowlist; nunca ampliar la confianza a toda la subred. Si coloca otro proxy delante de Caddy, ese escenario requiere su propio diseño de confianza; no se interpreta automáticamente `X-Forwarded-For` del cliente.

Una conexión de peer ajeno ignora el header delegado y mantiene como clave el peer real. Un peer confiable con IP delegada ausente o malformada recibe 400; duplicados también se rechazan. La IP delegada únicamente selecciona el presupuesto por cliente de autenticación/cuenta: no modifica usuario, rol, Host, Origin, esquema, cookies ni callbacks. `uvicorn.proxy_headers=False` se conserva. La configuración local 8780 no declara proxies confiables y conserva su comportamiento anterior.

Las pruebas finales de despliegue pasan **12/12**. Con el limitador SQLite real se precargan 29 intentos de A, se verifica que su intento 30 devuelve 401 y el 31 devuelve 429, mientras un cliente B delegado por el mismo proxy aún obtiene 401. El límite de solicitudes de recuperación también conserva presupuestos distintos para A y B. Otro caso cambia headers de IP desde un peer no autorizado y comprueba que no evita el 429. Los casos de allowlist vacía, CIDR/comodines/hostname inválidos y header delegado duplicado/ausente/malformado quedan cubiertos. Estas pruebas no requieren SMTP, modelos ni TLS externo.


La configuración Caddy corregida también se validó ejecutando la imagen oficial fijada (`caddy validate --adapter caddyfile`): resultado `Valid configuration`. Esto comprueba sintaxis/adaptación de la configuración; no equivale a emitir un certificado ni publicar HTTPS. Después de la corrección se reconstruyó/recreó la instancia Docker local y se comprobó `/health` 200 y estado `healthy` en 8780 con el volumen conservado. Fuente del encabezado: [Caddy reverse_proxy/header_up](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy) y [placeholders de Caddyfile](https://caddyserver.com/docs/caddyfile/concepts).
