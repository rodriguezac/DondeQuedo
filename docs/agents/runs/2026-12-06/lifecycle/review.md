# Revisión independiente de acceso y devolución — 2026-12-06

**Agente y rol:** `/root/revision`, revisor independiente.  
**Solicitud aplicada:** «Revisa los cambios actuales de acceso y devolución; identifica hallazgos reproducibles».  
**Skill utilizada:** `.agents/skills/dondequedo-review/SKILL.md`, incluidos `references/contracts.md` y su verificador.

## Resultado acotado

No se observaron bloqueantes de autorización, vinculación o atomicidad en el cambio revisado. Se identificó y corrigió un caso menor de validación Unicode en recuperación de contraseña (R-LC-01), descrito abajo. No quedan bloqueantes nuevos de acceso/devolución observados en este alcance. La inferencia persistida conserva un falso positivo en el caso E02 (R-LC-02); por ello no se declara calidad de coincidencias completa ni exactitud general a partir de seis pares sintéticos.

Esta conclusión corresponde a código y pruebas observados. No es aceptación humana ni certificación de despliegue público. El revisor no usó `var/app.sqlite3`, no abrió cuentas personales, no envió correos reales, no inició login externo ni ejecutó una inferencia nueva.

## R-LC-01 · P3 · Correo con surrogate aislado causa error interno — corregido

**Disparador:** una cadena JSON con un surrogate aislado, por ejemplo `\ud800@example.test`, enviada como email de recuperación. `AuthStore.request_password_reset` calcula la clave del límite de intentos antes de validar `_email`. `digest` intenta codificar UTF-8 estricto y lanza `UnicodeEncodeError`. El manejador HTTP genérico convierte ese error en 500, en vez de la respuesta genérica prevista para entradas de recuperación inválidas. No permite resetear otra cuenta ni eludir un token.

**Ubicación observada:** `campus_recupera/auth.py`, funciones `digest`, `request_password_reset` y `_consume_account_request`. El mismo orden de operaciones existe en login y merece conservarse en la regresión de cualquier corrección.

**Reproducción propia:** `Service` y `AuthStore` con una base en `TemporaryDirectory`; mailer doble que falla si se intenta enviar. Resultados antes de corrección:

```text
not-an-email -> respuesta genérica {'ok': True, ...}
\ud800@example.test -> UnicodeEncodeError
```

Se comunicó al coordinador, quien corrigió `digest` usando UTF-8 con `errors='surrogatepass'`. Esto permite derivar una clave de rate-limit para la entrada inválida sin que el hash lance una excepción; `_email` sigue rechazando esa entrada como identidad. Los bytes y hashes de tokens ASCII y de Unicode válido no cambian. Este rol no modificó código.

**Verificación posterior propia:** en una base temporal, la solicitud con surrogate devolvió la misma respuesta genérica que un correo desconocido; login devolvió 401 y no se creó ningún usuario. También se ejecutaron los dos casos de regresión ampliados, de dominio y HTTP. La corrección queda observada, no solo declarada por el autor.

## R-LC-02 · Calidad observada · E02 continúa como falso positivo

Se leyó el manifiesto de `fixtures/evaluation/manifest.json` y `docs/evidence/evaluation-2026-12-06-v2.json`. La evidencia declara seis pares sintéticos, transporte MCP stdio real y modelo local `gemma3:4b`; el revisor **no ejecutó esa inferencia**. Se calcularon hashes y coinciden manifiesto, runner, pipeline y ambos prompts con la copia revisada.

La segunda corrida persistida muestra:

- Cinco de seis casos aprobados, sin errores de ejecución ni violaciones de invariantes registradas.
- Ambos positivos recuperados.
- E02, negativo por diferencias distintivas, produjo sugerencia `medium`: un falso positivo de tres negativos.
- E04 ambiguo produjo `medium`, permitido por su expectativa congelada; es sugerencia de similitud, no prueba de propiedad.

Las pruebas del evaluador conservan el fallo y su denominador. No se modificaron expectativas, manifiesto, prompts o resultados durante esta revisión. El caso E02 queda como límite real de calidad; no es una entrega automática ni una omisión de permisos, porque el personal sigue decidiendo reclamación/propiedad.

## Acceso y cuentas: controles observados

- Contraseña nueva validada en backend: 12–128 caracteres, mayúscula y dígito ASCII; registro/reset HTTP exigen confirmación coincidente. La UI incorpora confirmación y mostrar/ocultar con estado accesible; este revisor inspeccionó el código y sintaxis, no realizó la interacción CUA que el coordinador reportó por separado.
- Tokens de verificación y reset aleatorios, guardados como hash, propósito y vencimiento. GET de la página no los consume; POST valida propósito/TTL y usa transacción para impedir reutilización concurrente. Reset cambia hash y revoca sesiones y tokens existentes dentro de la transacción. Se conservan mensajes públicos genéricos, límites de solicitudes y datos secretos fuera de respuestas y evidencias. Los enlaces usan fragmento y el cliente lo elimina del historial visible antes de procesar. Esto es consistente con la separación entre solicitud y consumo descrita por [OWASP Forgot Password](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html).
- El transporte local escribe `.eml` privados fuera de carpetas web; SMTP usa TLS y envío en segundo plano con límite de cola. En pruebas SMTP está simulado. No se afirma entrega externa real ni verificación institucional.

## Google/Microsoft: controles observados

- Flujo de código con PKCE S256, state de un solo uso ligado a cookie de navegador, nonce y expiración. Endpoints fijados por proveedor, no por URL enviada por el cliente. Credenciales no se añaden a la URL de autorización.
- `oauth.py` valida firma RS256 mediante clave JWK, issuer, audience, expiración, `iat`, nonce y subject. Google requiere email verificado al crear una cuenta nueva; Microsoft valida tenant/issuer y no marca automáticamente email como verificado. La identidad se persiste por proveedor+issuer+subject; el correo coincidente no fusiona una cuenta local.
- La vinculación explícita se ancla a la sesión original guardada como hash y exige que siga vigente al volver del proveedor. Esta comprobación permite mantener cookie principal Strict incluso si no llega al callback; no se reemplaza por confianza en un ID de usuario del navegador. Una identidad ya vinculada a otro usuario se rechaza.
- Las pruebas generan una clave RSA y firmas reales y ejecutan verificación criptográfica. El intercambio de código y la obtención de JWK se simulan; no equivale a un inicio de sesión real con Google o Microsoft. Las comprobaciones de claims se contrastaron con [Google OpenID Connect](https://developers.google.com/identity/openid-connect/openid-connect) y [Microsoft ID Token Claims](https://learn.microsoft.com/en-us/entra/identity-platform/id-token-claims-reference).

## Devolución vinculada, avisos y métricas

Se recorrieron endpoints de `app_server.py` y reglas de `service.py`/`notifications.py`:

- Vinculación exige responsable real en SQLite, pérdida y hallazgo abiertos, reclamación aprobada del hallazgo y coincidencia entre reclamante y autor de la pérdida. Índices únicos y BEGIN IMMEDIATE impiden consumir el mismo reporte dos veces.
- Devolución vinculada revalida link/reclamación/estados; cierra ambos reportes, cambia vínculo y reclamaciones, audita y avisa dentro de la misma transacción. La prueba de fallo de auditoría confirma reversión de estados y avisos; no se entrega propiedad por decisión de IA.
- Avisos se dirigen a usuarios obtenidos en servidor, con clave idempotente, mensajes genéricos y destino restringido a `/app`. Listado y marcado se limitan al destinatario; un tercero no puede marcar otro aviso ni recibir evidencia privada.
- Métricas exigen rol persistido de responsable y separan pares recuperados de entregas sin vínculo. La tasa usa pérdidas registradas como denominador y devuelve ausencia de datos cuando no hay denominador; no se atribuyen resultados de piloto con datos reales.

## Verificación propia ejecutada

```text
.venv/bin/python .agents/skills/dondequedo-review/scripts/verify_project.py \
  --project /Users/angie/Documents/Codex/2026-12-03/ha/outputs/CampusRecupera

Ran 94 tests in 24.064s
OK
Exit code: 0
```

El verificador ejecutó la batería integrada, `node --check` de los scripts web correspondientes y `git diff --check`. Se ejecutó una vez; las pruebas usan datos/servidores temporales y dobles explícitos para SMTP y OAuth. La reproducción Unicode fue adicional porque la inspección justificaba ese caso no cubierto. Después de la corrección se repitieron únicamente estos dos casos de la misma batería, sin contarlos como casos únicos adicionales:

```text
.venv/bin/python -m unittest \
  tests.test_lifecycle.AccountLifecycleTests.test_unknown_and_limited_reset_requests_have_same_response \
  tests.test_http_lifecycle.HTTPLifecycleTests.test_recovery_post_rejects_mismatch_and_revokes_session -v

2 casos reejecutados — OK
```

El total único de la batería continúa siendo 94. Se comprobó también la correspondencia de hashes de la evaluación guardada, sin volver a llamar a Ollama.

## Límites y entrega

No se revisó una configuración externa real de Google/Microsoft o SMTP: están pendientes de credenciales y prueba real. Tampoco se certifican HTTPS público, recuperación operativa ante fallos prolongados, calidad estadística general del modelo o aceptación de la estudiante. No se cambió código, datos, evidencia de evaluación ni commits desde este rol. El principal integra las decisiones y aportes en el AI Development Log y conserva la dirección humana.
