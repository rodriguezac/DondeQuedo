# Revisión independiente del backend — 6 de diciembre de 2026

**Agente y rol:** `/root/revision`, revisión independiente.  
**Ronda iniciada:** 5 de diciembre; revisión de implementación y comprobaciones efectuadas el 6, según fecha del cliente en America/Panama.  
**Alcance:** `auth.py`, `media.py`, `manage.py`, `mcp_server.py`, `matching.py`, `app_server.py` y las pruebas correspondientes. El frontend sigue en implementación y queda fuera de esta conclusión.

Se utilizó el plan de `review-plan.md`, apoyado en documentación oficial OWASP, MCP y Ollama. Se revisaron archivos completos y se ejecutaron pruebas con bases, fotos, usuarios y servidores efímeros. No se modificaron código o pruebas de otros agentes, no se escribieron commits y no se usaron cuentas ni fotografías personales.

## Resultado acotado

**Sin bloqueantes de seguridad pendientes observados en el backend revisado**, después de dos correcciones comunicadas y comprobadas. La conclusión habilita continuar integración y QA; no equivale a aceptación humana, auditoría exhaustiva, validación del frontend o verificación de una inferencia real de Ollama.

## Hallazgos y correcciones verificadas

### SR-01 · P2 de robustez · CSRF no ASCII producía error interno — resuelto

En la versión inicial de `app_server.py`, el encabezado `X-CSRF-Token` se pasaba directamente a `hmac.compare_digest` como cadena. Una cadena Latin-1 no ASCII, por ejemplo `é`, provocaba `TypeError` y devolvía 500 en vez del rechazo 403 previsto. No permitía eludir CSRF ni ejecutar la mutación.

**Reproducción real propia:** servidor HTTP en puerto efímero, cuenta y SQLite temporales, petición POST a `/api/auth/profile`. Antes de corregir:

```text
Token ausente: 403
Token é:       500
Token válido:  200
```

Se comunicó el hallazgo al coordinador, dueño del archivo. El coordinador añadió validación ASCII y límite de 128 caracteres antes de comparar, además de regresión en `tests/test_app_server.py`. **Nueva reproducción propia:** token `é` devuelve 403 y el perfil sigue `student`, sin mutación. Cambio revisado en `app_server.py:100-102`.

### SR-02 · P2 funcional · CLI y aplicación usaban bases distintas por defecto — resuelto

`manage.py` creaba responsables en `var/campus.sqlite3`, mientras `app_server.py` iniciaba con `var/app.sqlite3`. Seguir ambos comandos sin `--database` dejaba a la cuenta administrativa fuera de la aplicación. Se comunicó la discrepancia; el agente de desarrollo alineó el default de `manage.py` a `var/app.sqlite3`. Se verificó el valor final por lectura, no se afirma haber interactuado manualmente con una contraseña de usuario.

## Controles observados y probados

**Autenticación y permisos:** Argon2id con memoria 65536 KiB, tres iteraciones y paralelismo dos; sesión aleatoria de 32 bytes de entropía antes de codificación, hash SHA-256 en SQLite, TTL de 12 horas y logout invalidante. Respuestas sin contraseña/hash/token de sesión; CSRF se entrega como token de la sesión. Registro ignora `role`, ID y verificación de correo aportados por cliente; el responsable se provisiona con CLI/getpass. `X-Demo-Role` no confiere identidad ni privilegio en el servidor real. Límites persistentes de intentos por cuenta y cliente, y errores de login genéricos. Las cuentas declaran correo no verificado; no se atribuye identidad institucional verificada.

**Frontera HTTP:** comprobación exacta de Host y Origin de escrituras, token CSRF ligado a sesión, cookies HttpOnly/SameSite=Strict, Cache-Control no-store y CSP. El servidor actual está limitado a HTTP en loopback; no tiene modo HTTPS público y no se presenta como despliegue de producción. En ese alcance la ausencia de Secure no se clasifica como bypass, pero un despliegue externo debe implementar HTTPS y cookie Secure. El principal también añadió permiso 0600 al archivo de base al iniciar el servidor; las fotos usan directorio 0700 y archivos 0600.

**Fotos:** lectura solo tras autenticación; compartidas entre miembros, no anónimas ni exclusivas del dueño. Subida solo del reportante o responsable y únicamente mientras el reporte está abierto. Tipos reales JPEG/PNG/WebP, límites de 6 MiB y 16 MP, rechazo de animación, recodificación JPEG de píxeles sin metadatos y orientación aplicada. Tres fotos como máximo con conteo e inserción dentro de BEGIN IMMEDIATE; prueba concurrente confirma una sola cuarta inserción intentada recibe conflicto. Fallo de SQLite limpia el archivo. Rutas opacas, bloqueo de symlink/traversal, archivos fuera de web y respuestas sin storage_name o paths.

**MCP:** inicialización, listado y llamadas por stdio ejecutados realmente en pruebas. Herramientas concretas `search_candidate_reports` y `get_report_for_matching`, dos operaciones de consulta; no operaciones de aprobación/devolución. Conexión URI mode=ro y query_only, sin construir Service. Contexto de actor/fuente fijado al lanzar subprocess, autoridad consultada en SQLite y no sustituible por argumentos de herramientas. `get_report_for_matching` limita a fuente o candidatos previamente recuperados y vuelve a comprobar disponibilidad. Campos en allowlist y correos accidentales omitidos; pruebas con datos señuelo no encontraron hashes, correos de cuenta, evidencia, storage_name o paths en la salida.

**Coincidencias:** autoridad del autor o responsable obtenida de usuarios reales, no del rol enviado por el cliente. Solo el dueño y responsable consultan trabajos. Schema Pydantic estricto, rechazo de campos extra, JSON inválido, IDs inventados/duplicados, y descarte de nivel bajo; explicaciones orientativas sin decisión de propiedad. Se conserva la separación: el modelo no tiene herramientas de escritura o entrega. Fotografías se limitan a una por reporte y se reducen a máximo 640×640 para la inferencia. Las pruebas de estas llamadas utilizan respuestas de modelo **simuladas**, con MCP real; no prueban disponibilidad ni calidad de `gemma3:4b` instalado.

## Decisión de cola documentada por el coordinador

El plan original decía un trabajo activo y tres en cola. La implementación limita **tres trabajos totales: uno activo y hasta dos esperando**. Se comunicó la diferencia y el coordinador aceptó el límite más restrictivo. La prueba refleja este contrato final; no se clasifica como fallo de seguridad ni se afirma que existen tres pendientes.

## Ejecuciones propias y resultados

```text
.venv/bin/python -m unittest discover -s tests -p 'test_auth.py' -v
Ran 10 tests in 3.132s — OK

.venv/bin/python -m unittest discover -s tests -p 'test_media.py' -v
Ran 10 tests in 0.340s — OK

.venv/bin/python -m unittest discover -s tests -p 'test_mcp.py' -v
Ran 3 tests in 1.760s — OK

.venv/bin/python -m unittest discover -s tests -p 'test_matching.py' -v
Ran 8 tests in 5.258s — OK

.venv/bin/python -m unittest discover -s tests -p 'test_app_server.py' -v
Ran 4 tests in 1.776s — OK

git diff --check
Sin salida — correcto
```

Total ejecutado por este revisor en esta ronda: **35 pruebas seleccionadas**, más el harness propio de CSRF antes/después. No se presenta como una corrida de toda la batería histórica. El Python global no tenía argon2; se usó la `.venv` del proyecto. No se imprimieron contraseñas ni tokens de sesión en los resultados.

## Límites y seguimiento

- QA debe ejecutar la batería integrada final y el principal verificar navegador/flujo real de modelo. La UI seguía en edición al cerrar este informe; no se aprueba su tratamiento de fotos, sesiones, CSRF o explicación de coincidencias.
- El timeout HTTP de Ollama está acotado a 120 segundos por llamada y sus respuestas a un MiB. No hay un deadline global explícito para toda la operación MCP/modelo. No se reprodujo un cuelgue de MCP en esta revisión; registrar este punto como mejora operativa ante subprocess que no responde, sin inventar una explotación observada.
- El servicio de coincidencias asume un solo proceso dueño de su executor/base; no se certifica una instalación multiworker ni despliegue público.
- R-02 de la ronda anterior, sobre enlaces antiguos fuera de cien reportes, no se da por corregido por este informe.
- Esta revisión no completa recuperación de contraseña, verificación de correo, protección multitenant o evaluación de calidad de similitud. Esas capacidades no se atribuyen a la implementación actual.
