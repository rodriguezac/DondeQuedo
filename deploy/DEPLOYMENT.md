# Despliegue comprobado y perfil HTTPS

## Local Docker — ejecutado

```sh
docker compose -f compose.local.yaml up -d --build
docker compose -f compose.local.yaml ps
```

La aplicación abre en **http://127.0.0.1:8780** y usa el volumen `local_app_data`, distinto de `var/app.sqlite3`. Imagen Python fijada, UID 10001, sistema de archivos de solo lectura y directorio de datos persistente. Se comprobó registro/login/reporte, reinicio del contenedor y conservación de esos datos. No se enviaron correos externos ni se configuró OAuth. Este perfil no incluye un modelo de IA; permite usar el flujo manual.

Para detener sin borrar datos: `docker compose -f compose.local.yaml stop`. No se requiere ningún servicio de pago. El servidor nativo de desarrollo sigue disponible en 8765 y la demo de presentación en 8769, con sus propias bases.

## Perfil HTTPS — preparado, no publicado

Requiere un servidor/dominio reales, DNS y puertos 80/443. La red de aplicación usa 172.29.247.0/28; si coincide con otra red del operador, ajustar sus IPs y la IP de proxy permitida juntas antes de iniciar.

```sh
cp deploy/runtime.env.example .env.production
chmod 600 .env.production
export DQ_DOMAIN=tu-dominio.example
export DQ_PUBLIC_ORIGIN=https://tu-dominio.example
docker compose --profile https up -d --build
```

`.env.production` contiene configuración privada y queda excluido de Git. `DQ_PUBLIC_ORIGIN` se interpola desde el entorno de Compose, no se deriva de Host ni X-Forwarded-Host. Configura los valores de ejemplo antes de ejecutar en tu servidor.

La aplicación usa ASGI/uvicorn. Caddy termina TLS y conserva Host; las escrituras comprueban Origin y CSRF. Cookies Secure, HSTS y enlaces de correo/OAuth usan el origen HTTPS fijo. Uvicorn no confía automáticamente en X-Forwarded-*.

Caddy sobrescribe `X-DQ-Client-IP`. El adaptador solo usa ese dato cuando el peer TCP es la IP exacta de Caddy permitida en `DQ_TRUSTED_PROXY_IPS`. Rechaza encabezados ausentes, duplicados o inválidos del proxy permitido; peers ajenos no eligen claves de rate-limit. Esto evita compartir un único presupuesto de intentos entre todos los usuarios tras el proxy. La aplicación mantiene únicamente un puerto ligado a loopback para diagnóstico, además de la red privada.

## Modelo del perfil HTTPS

Ollama está aislado en la red privada y almacena modelos en `ollama_data`. Descargar el modelo es una operación explícita:

```sh
docker compose exec ollama ollama pull gemma3:4b
```

La imagen de la app no lleva ni descarga el modelo durante CI. La configuración reserva memoria separada para app y Ollama; el modelo requiere varios GB y la inferencia CPU depende del hardware. El opt-in de URL solo permite el servicio fijo `ollama:11434`; el navegador no puede proporcionar una URL de modelo.

## Comprobaciones y límites

Se construyó la imagen, se ejecutó como usuario no root, se validó Caddy y se probó el despliegue local con persistencia. Las pruebas cubren origen, Host falsificado, tamaño/framing de petición, cookies, proxy permitido y separación de presupuestos. CI repite build/smoke sin modelo ni claves.

No se ha publicado un dominio HTTPS, probado certificados públicos ni activado Google/Microsoft/SMTP externos. La guía de esas integraciones está en `docs/CONFIGURACION-CORREO-SSO.md`. El despliegue local no se presenta como una instalación de producción auditada universalmente ni multiworker.
