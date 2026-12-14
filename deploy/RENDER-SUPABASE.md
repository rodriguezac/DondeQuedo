# Publicación gratuita: Render + Supabase + Groq

Estado del 14 de diciembre de 2026: implementación preparada y probada localmente con PostgreSQL real y APIs externas simuladas. **Todavía no existe un despliegue público ni se ha ejecutado inferencia real en Groq.** Crear/conectar las cuentas y configurar secretos es el paso externo pendiente. La aplicación no depende de la Mac una vez publicados servidor, persistencia y modelo.

## Recursos y límites

- Render: un Web Service Docker, plan **Free**, una instancia y un proceso Python. `render.yaml` no crea recursos de pago ni bases Render. Render se duerme tras 15 minutos sin tráfico y el primer acceso puede tardar aproximadamente un minuto. El disco es efímero: nunca se guardan allí los datos oficiales. Una búsqueda en curso puede requerir reintento si el proceso se reinicia. [Límites oficiales](https://render.com/docs/free).
- Supabase: proyecto **Free**, PostgreSQL y bucket **privado** `dondequedo-photos`. La capa de cuentas propia conserva Argon2id/sesiones; no se migra a Supabase Auth. El esquema `dondequedo` no se expone al frontend ni recibe permisos PUBLIC. La API del navegador sigue siendo la de Render. [Planes y pausa por inactividad](https://supabase.com/pricing).
- Groq: API con visión `qwen/qwen3.8-27b`; el modelo es configurable y su disponibilidad/cuota se debe confirmar en la cuenta. La documentación consultada muestra límites gratuitos de 30 peticiones/minuto y 1000/día, sujetos también a tokens. Cada búsqueda usa varias peticiones, no una. No activar planes pagados ni cobro automático. [Visión](https://console.groq.com/docs/vision), [límites](https://console.groq.com/docs/rate-limits).
- Correo: Render gratuito bloquea SMTP en 25/465/587. Se prepara transporte **Brevo HTTPS**, usando una **clave API**, diferente de la clave SMTP usada en local. Requiere cuenta/remitente autorizado; el blueprint conserva correo local hasta configurarlo. [Render](https://render.com/articles/can-i-send-email-over-smtp-from-render), [Brevo](https://developers.brevo.com/reference/send-transac-email).

Los subdominios de Render y Supabase evitan comprar dominio para publicar la aplicación. El remitente de correo es una configuración independiente. No se garantiza disponibilidad permanente con planes gratuitos.

## Crear y conectar las cuentas

1. Crear cuentas en Render, Supabase y Groq. Si aparece aceptación de términos, CAPTCHA o verificación, la propietaria completa ese paso.
2. Conectar Render al repositorio `rodriguezac/DondeQuedo`; usar `main` cuando el PR de nube esté integrado. Conceder acceso solo al repositorio necesario.
3. En Supabase crear un proyecto Free en una región estadounidense cercana a Render (Virginia si está disponible) y guardar su contraseña en un gestor privado. La conexión de base y la clave de Storage son secretos distintos.
4. Copiar desde **Connect → Session pooler** el URI PostgreSQL compatible con IPv4. Incluir TLS; se recomienda `sslmode=verify-full` con el certificado raíz de Supabase/sistema configurado. `sslmode=require` proporciona cifrado pero no verificación completa del nombre. No publicar la cadena, contiene contraseña. La aplicación limita conexiones/transacciones, desactiva prepared statements y exige TLS para destinos remotos.
5. Obtener la URL `https://<proyecto>.supabase.co` y clave backend `service_role` o secret key, nunca una clave de frontend. El adaptador crea/verifica el bucket privado y rechaza uno público. No incluir `dondequedo` entre los esquemas expuestos por la Data API. No se necesitan políticas públicas de Storage ni acceso anónimo.
6. Crear clave API en Groq y conservar plan gratuito. Comprobar que el modelo configurado figura disponible; preferir activar Zero Data Retention. Groq documenta retención limitada por fiabilidad/abuso si no se activa esa opción. [Política de datos](https://console.groq.com/docs/your-data).

Las integraciones de Render/Supabase permiten continuar desde el asistente cuando estén instaladas y conectadas. Alternativamente usar sus paneles. Nunca pegar contraseñas o claves en el chat, README, commits, capturas o issues.

## Secretos de Render

Crear el Blueprint desde `render.yaml`, con instancia Free. Completar como secretos:

| Variable | Contenido |
|---|---|
| `DQ_DATABASE_URL` | URI Session pooler de Supabase con TLS |
| `DQ_SUPABASE_URL` | URL HTTPS del proyecto |
| `DQ_SUPABASE_SERVICE_ROLE_KEY` | Clave backend privada para Storage |
| `DQ_GROQ_API_KEY` | Clave de Groq |

`DQ_PUBLIC_ORIGIN` y `DQ_BASE_URL` pueden omitirse: se usa `RENDER_EXTERNAL_URL`, fija para ese servicio. Si se usa un dominio propio, ambas deben coincidir con su origen HTTPS. No cambiar callbacks OAuth sin actualizar sus proveedores.

Los valores restantes del blueprint seleccionan PostgreSQL, bucket privado, proveedor Groq y directorio temporal de trabajo `/tmp/dondequedo`. El arranque en Render falla si falta PostgreSQL, Storage privado o proveedor de IA en la nube; no utiliza silenciosamente SQLite/fotos locales efímeros. La imagen corre como usuario sin privilegios.

## Migrar los datos locales (opcional, una sola vez)

La herramienta no modifica la base original; usa un snapshot SQLite consistente. No copia sesiones, tokens, desafíos OAuth, límites de acceso ni correos pendientes. Preserva hashes de contraseña, roles, reportes, reclamaciones, auditoría, vínculos, fotos y resultados. Los usuarios deben iniciar sesión de nuevo. Las fotos históricas no reciben consentimiento externo automáticamente.

Primero revisar cantidades sin tocar Supabase:

```sh
.venv/bin/python -m campus_recupera.cloud_migrate
```

Guardar credenciales en `var/cloud.env` (plantilla privada creada con permisos 0600, excluida de Git) y aplicarlas a un **destino vacío**, antes de permitir registros públicos:

```sh
.venv/bin/python -m dotenv -f var/cloud.env run -- \
  .venv/bin/python -m campus_recupera.cloud_migrate --apply
```

La migración rechaza destinos con datos, no mezcla ni sobrescribe, verifica cantidades dentro de la transacción PostgreSQL y borra los objetos que acabara de subir si falla la importación. Un cierre abrupto puede dejar objetos privados huérfanos que necesitan limpieza manual; no se promete una transacción distribuida entre SQL y Storage. No ejecutar sobre una base ya en uso.

Si se conserva la cuenta responsable local durante la migración, entra con sus credenciales existentes. Si se elige empezar vacío, crear una cuenta responsable desde la herramienta local con la misma configuración privada de nube:

```sh
.venv/bin/python -m dotenv -f var/cloud.env run -- \
  .venv/bin/python -m campus_recupera.manage create-custodian \
  --name "Responsable del campus" --email "CORREO_AUTORIZADO"
```

La contraseña se introduce de forma interactiva; no se publica en el comando ni se crea una cuenta predeterminada durante el arranque. No combinar bootstrap de usuario con importación sobre destino vacío.

## IA y privacidad en la interfaz

Las búsquedas en Groq requieren confirmación explícita. Las fotografías nuevas tienen autorización opcional al subirlas; solo se adjuntan al modelo las fotos marcadas. Sin autorización fotográfica, la comparación usa texto. No se envían emails de cuenta, contraseñas, pruebas privadas de reclamación ni metadatos EXIF. Se envía como máximo una foto reducida por reporte. MCP sigue siendo un servidor stdio real con dos herramientas, autorización por actor/fuente y transacción PostgreSQL de solo lectura. La cadena de conexión viaja al subproceso por una variable privada, nunca por argumentos o salida del modelo.

La IA mantiene dos roles fijos y salida JSON validada; candidatos inventados, duplicados y niveles bajos no se guardan. Una similitud no decide propiedad. Confirmar política de datos/cuota de la cuenta antes de usar fotografías reales.

## Correo por Brevo HTTPS

Añadir en Render `DQ_MAIL_TRANSPORT=brevo`, `DQ_BREVO_API_KEY` secreta y `DQ_SMTP_FROM` con remitente autorizado. El nombre de esta última variable se conserva por compatibilidad; el transporte no usa SMTP.

Los mensajes aceptados para preparación se guardan en una cola privada PostgreSQL; se intenta entregar por HTTPS. Los pendientes recientes se recuperan al iniciar el servidor, hasta tres intentos y diez mensajes por inicio. Los registros del proveedor confirman aceptación/entrega: un 201 de API no equivale a recepción en bandeja de entrada. Los mensajes viejos se purgan para no reenviar enlaces vencidos. No se promete entrega exactamente una vez ni reintento continuo. El modo local de nube conserva la cola en PostgreSQL; los `.eml` temporales no son el almacenamiento duradero.

## Verificación pública pendiente

- Abrir HTTPS y `/health` desde un dispositivo externo; comprobar cookies Secure, Host/Origin/CSRF y ausencia de secretos en HTML/JS.
- Registro/login y acceso responsable; miembro sin permiso para aprobar/devolver ni consultar pruebas de otro usuario.
- Subir foto, consultar autenticado y rechazar acceso anónimo; reiniciar/republicar Render y verificar datos/foto intactos en Supabase.
- Ejecutar una búsqueda real de Groq con objetos ficticios y autorización, guardar evidencia con proveedor/modelo y sin claves. El resultado local de Ollama (5/6 sintéticos) no se atribuye a Groq.
- Confirmar que la pérdida recibe aviso y que su enlace abre el hallazgo; probar recepción de correo si Brevo está activado.
- Actualizar README/AI log y estado del diagrama solo después de observar URL pública, persistencia e inferencia real.
