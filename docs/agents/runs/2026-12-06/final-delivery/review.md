# Revisión final de despliegue y CI

Fecha: 6 de diciembre de 2026. Rol independiente: `/root/revision`. Skill aplicada: `.agents/skills/dondequedo-review/SKILL.md`, con sus contratos. Alcance: adaptador ASGI, origen público/cookies/CSRF, Docker/Compose, CI y habilitación explícita del modelo en contenedor. No es aceptación humana ni certificación de producción o de accesibilidad universal.

## Resultado final

No quedan hallazgos bloqueantes identificados dentro del alcance revisado. R-FD01 se corrigió y se comprobó con pruebas de regresión. La conclusión es una revisión técnica acotada del estado observado, con las limitaciones indicadas al final.

## Hallazgo reproducible y corrección

### R-FD01 · P1 · El proxy comparte el presupuesto de acceso de todos los usuarios

Estado final: **corregido y comprobado**. La versión inicial revisada presentaba este defecto: en `campus_recupera/deployment.py:50`, el adaptador copia `scope.client` directamente como `client_address`; en `deployment.py:164`, Uvicorn deshabilita los encabezados de proxy. El perfil HTTPS de `compose.yaml`/`deploy/Caddyfile` introduce Caddy delante de la aplicación. Por tanto la IP de cliente que observa el backend es la del proxy para todos los navegadores. `app_server.py:165` pasa esa IP a `AuthStore.login`; `auth.py:143–163` impone un presupuesto de 30 intentos en 15 minutos por esa clave, incluso cuando los accesos son correctos. Verificación/restablecimiento también comparten un presupuesto de 10 solicitudes por cliente.

Consecuencia: 30 accesos o intentos de cuentas distintas detrás de Caddy bloquean con HTTP 429 el acceso por contraseña de la siguiente persona durante la ventana; agotar 10 solicitudes también impide emitir los siguientes mensajes de cuenta (la respuesta genérica se conserva). Es una regresión del despliegue con proxy, no una filtración de identidad.

Comprobación ejecutada con SQLite temporal y `AuthStore` real: se consumieron 30 presupuestos con correos distintos y la misma IP representativa `172.20.0.4`; el correo 31 recibió `DomainError.status == 429`, mientras la misma nueva cuenta con otra clave de cliente pudo consumir presupuesto. La observación de que Caddy es el par inmediato se deriva de la topología y del transporte; esta revisión no abrió un puerto público ni generó tráfico contra usuarios reales.

Corrección revisada: `deployment.py:33–73` acepta exclusivamente IPs literales exactas en `DQ_TRUSTED_PROXY_IPS` (vacío por defecto). Solo un socket peer autorizado puede delegar una única IP válida mediante `X-DQ-Client-IP`; no se aceptan comodines, redes CIDR, nombres, listas de clientes o IP con zona. Los peers ajenos conservan su IP real y no pueden elegir la clave del limitador. Las cabeceras duplicadas se rechazan antes del despacho. Caddy sobrescribe el encabezado con `{remote_host}`; Compose asigna a Caddy `172.29.247.2` en una red propia y solo esa IP es confiable. Host, origen público, cookies y callbacks siguen fijos; `proxy_headers=False` permanece activo.

Regresiones observadas dentro de la suite final: cliente A alcanza el intento 30 (401), el 31 recibe 429 y un cliente B delegado por el mismo proxy conserva presupuesto (401). Los presupuestos reales de restablecimiento permanecen separados en SQLite. Un peer no autorizado no puede evadir el límite cambiando `X-DQ-Client-IP` o `X-Forwarded-For`. Header ausente, malformado o duplicado desde el proxy confiable produce 400. No se ejecutó un HTTPS público con Caddy real; la comprobación de la separación es ASGI + cuentas/SQLite reales con datos temporales.

## Controles observados

- Origen público HTTPS fijo en producción; modo HTTP local explícito y limitado a loopback. Host se compara con el origen configurado; `Forwarded`/`X-Forwarded-Host` no construyen URLs ni cookies.
- Sesiones y cookies de callback incluyen Secure en HTTPS; HttpOnly/SameSite se conservan. HSTS se emite en respuestas/redirects HTTPS; la prueba OIDC usa un doble explícito, no un proveedor real.
- POST exige Origin fijo y, para acciones autenticadas, CSRF ligado a sesión. La identidad/rol se obtiene del almacén de cuentas.
- El adaptador rechaza cabeceras de seguridad duplicadas, encuadre ambiguo, tamaños negativos/no canónicos, Transfer-Encoding y cuerpos mayores de 6 MiB; verifica tamaño real, desconexión y cierre de recursos.
- Estáticos se resuelven mediante lista explícita. Base, fotos y buzón permanecen fuera de web. Imagen Docker copia código y lockfile; `.dockerignore` excluye runtime y secretos. El ejemplo contiene variables vacías, sin credenciales reales.
- Contenedor no root, estado persistente en volumen privado, raíz de solo lectura y capacidades eliminadas. Ollama de contenedor requiere opt-in y host/puerto exactos; loopback sigue siendo el valor predeterminado.
- CI instala lockfile, ejecuta verificación y sintaxis JS, valida Compose, construye imagen y comprueba salud/Host. Esta revisión leyó el workflow; no equivale a una corrida remota de GitHub Actions.

## Comprobaciones ejecutadas

1. Verificador final de la skill, después de corregir el proxy: **110 pruebas únicas aprobadas**, 26.605 s, seguido de sus comprobaciones JS y `git diff --check`, salida 0. Incluye **12/12 pruebas de despliegue**.
2. Comprobación inicial previa a corregir el proxy: 106 pruebas aprobadas y una ejecución dirigida de despliegue 9/9. Son corridas históricas de la misma suite, no se suman al total final de 110.
3. `node --check` recursivo: **9 archivos JS** de `campus_recupera/web`, incluido el archivo de proveedor axe, salida 0.
4. Integridad de laboratorios: **16/16 archivos PDF** coinciden exactamente con los SHA256 de `docs/course/sources-manifest.json`.
5. `docker compose config --quiet` con origen HTTPS de ejemplo y metadatos YAML de la skill: salida 0.
6. Corpus de evaluación: **5/5 imágenes** coinciden con manifiesto, **6 casos**; SHA256 del manifiesto `1bccb87885c597ca9cd495cbc89e97c22c292eb04bbfcf7132617afd3a4a596b`, coincidente con ambos JSON de evidencia existentes.

## Límites

No se ejecutó inferencia nueva, envío real de correo, OAuth externo, despliegue público ni auditoría automática de accesibilidad en esta revisión. La evidencia histórica v2 conserva 5/6 casos aprobados, un falso positivo y cero errores de ejecución; no demuestra precisión poblacional. El manifiesto y `evaluation.py` siguen coincidiendo con esa corrida; `matching.py` cambió por la validación/opt-in de URL de despliegue (hash actual `36b42edc519e864429855fa5243a398135befcff8e4d76a39b8b8b666e495e0e`, hash de corrida `b70ed5143acc502fff881fb95b32933962b9d4b35159d78a10c3477b1407ac4e`). Los JSON no se alteraron ni se presenta la inferencia histórica como una nueva corrida del archivo actual.

La construcción, ejecución de Docker local y persistencia fueron trabajadas por otro rol; aquí no se repitió ni se atribuye como prueba propia. No se modificaron código, configuración, runtime o tests; solo este informe.
