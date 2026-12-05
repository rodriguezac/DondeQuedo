# QA independiente — validación final del cambio acotado

- **Fecha del cliente:** 5 de diciembre de 2026, America/Panama.
- **Agente y rol:** `/root/qa`, QA independiente del agente desarrollador.
- **Entrada:** encargo del coordinador para contrastar `analysis.md` y `development.md` con el diff de `service.py`, `test_service.py` y `test_api.py` y ejecutar la validación posterior.
- **Base Git observada:** `d0539a422b2cc39e9463493c080e098d04d2ed46` más el cambio de trabajo del desarrollador todavía no confirmado por commit.
- **Alcance del diff observado:** 8 inserciones en `campus_recupera/service.py`, 75 en `tests/test_service.py` y 14 en `tests/test_api.py`; total 97 inserciones, sin eliminaciones en esos tres archivos.

## Material revisado por este rol

Se leyeron `analysis.md` —incluidos AN-CA-01 a AN-CA-08—, `development.md`, el diff de los tres archivos, la implementación actual del servicio y los casos de prueba afectados. Este rol no implementó las correcciones ni escribió los tests de desarrollo. El informe del desarrollador se utilizó como contexto; sus resultados no sustituyen las ejecuciones independientes siguientes.

## Comandos y resultados ejecutados

Desde la raíz del repositorio:

```sh
python3 -m unittest discover -s tests -v
```

Código de salida **0**. Resumen literal:

```text
Ran 25 tests in 3.325s

OK
```

Todos los casos listados por el runner finalizaron en `ok`; no se observaron errores ni advertencias. Son **14 pruebas de dominio**, **6 de API** y **5 del adaptador demo**. Frente al baseline independiente de 21 pruebas, se ejecutaron cuatro casos nuevos. El tiempo es el reportado por `unittest`, no una medida de aceleración del desarrollo ni una comparación con trabajo humano.

```sh
node --check campus_recupera/web/app.js
node --check campus_recupera/web/home.js
```

Cada comando terminó con código **0**, sin diagnóstico.

```sh
git diff --check
```

No imprimió incidencias de espacios o conflictos en el diff observado.

## Criterios contrastados y evidencia

### AN-CA-07 y AN-CA-08 — fechas contractuales y válidas

**Resultado: aprobado técnicamente para los casos ejecutados.**

- La implementación comprueba `[0-9]{4}-[0-9]{2}-[0-9]{2}` antes de llamar a `date.fromisoformat`, sobre el texto limpiado por la validación existente.
- `test_report_date_requires_canonical_calendar_format_without_writes` rechazó fechas compactas (`20260101`), de semana ISO (`2026-W01-1`), de componentes incompletos (`2026-1-01`), con dígitos no ASCII (`２０２６-01-01`) e imposibles (`2026-02-30`). Comprobó error 400 y ausencia de nuevos reportes o eventos de auditoría; aceptó el día bisiesto canónico `2024-02-29`.
- `test_report_date_contract_rejects_noncanonical_and_impossible_dates` ejecutó las peticiones HTTP y comprobó 400 y el mensaje contractual para fecha compacta, de semana, no ASCII e imposible. La lista de reportes se mantuvo sin cambios y el formato canónico `2026-01-01` respondió 201.
- La prueba existente `test_invalid_report_rejected` continuó rechazando la fecha futura `2099-01-01`. La inspección confirma que se conserva la comparación de calendario con America/Panama.
- No se cambió el tratamiento previo de espacios exteriores: el servicio limpia texto antes de validar. No se declaró como nuevo requisito rechazar esos espacios.

### AN-CA-01 y AN-CA-02 — auditoría individual y alcance correcto

**Resultado: aprobado técnicamente.**

`test_return_audits_only_automatic_rejections_without_private_evidence` creó una reclamación elegida, dos pendientes sobre el mismo reporte, una ya rechazada y otra pendiente de un reporte diferente. Tras devolver:

- Se obtuvieron exactamente dos eventos `claim.rejected_on_return`, cuyos `entity_id` corresponden a las dos pendientes afectadas.
- La elegida quedó `returned`; las pendientes del reporte quedaron `rejected` y `reviewed_by` se atribuyó al responsable.
- La reclamación de otro reporte permaneció `pending`; la ya rechazada permaneció `rejected`. Ninguna recibió un nuevo evento de rechazo automático.
- La prueba existente de devolución continuó confirmando un evento `object.returned` y el cierre del reporte como `returned`.

### AN-CA-03 — rollback completo ante fallo de auditoría

**Resultado: aprobado técnicamente.**

`test_return_rolls_back_states_and_audit_if_automatic_rejection_audit_fails` instaló un trigger SQLite temporal que aborta la inserción del segundo evento `claim.rejected_on_return`, cuando el primero ya existe dentro de la misma transacción. Se observó la excepción esperada y la igualdad íntegra antes/después de las tablas `reports`, `claims` y `audit`.

Esto comprueba que no quedan confirmados ni la devolución ni los rechazos ni el primer evento nuevo cuando falla la auditoría. La lectura del código confirma que selección, actualizaciones y eventos permanecen dentro de `BEGIN IMMEDIATE` y del gestor de conexión con rollback.

### AN-CA-04 — reintento sin duplicados

**Resultado: aprobado técnicamente.**

La prueba nueva intentó volver a devolver la reclamación finalizada, obtuvo `DomainError` y comparó la auditoría completa para confirmar que no se añadieron eventos. Las comprobaciones previas del servicio siguen bloqueando una devolución cuyo estado no sea `approved`.

### AN-CA-05 — actor, privacidad y permisos

**Resultado: aprobado técnicamente para el alcance del cambio.**

- Los eventos automáticos se atribuyeron a `STAFF['id']` y tuvieron fecha de creación.
- Las cadenas de evidencia de las reclamaciones no aparecieron en los eventos serializados. El esquema y la función `audit` conservan únicamente ID del evento, actor, acción, ID de entidad y fecha; no se añadió un campo ni parámetro de evidencia.
- Las pruebas existentes de permisos, visibilidad privada, devolución solo por responsable y bloqueo de auto-revisión siguieron pasando. La corrección no introduce endpoints ni amplía los permisos de devolución.

### AN-CA-06 — validación posterior independiente

**Resultado: cumplido en esta ejecución.** El desarrollador entregó su cambio e informe; este rol separado inspeccionó el diff y ejecutó de forma independiente la suite y los dos chequeos de sintaxis. La conclusión siguiente corresponde a QA y no se atribuye al desarrollador ni a la estudiante.

## Identificación exacta del contenido validado

SHA-256 observado al ejecutar QA, antes de crear este informe:

```text
campus_recupera/service.py 815e87aa52a57fbf8cfb73174905a6292111342fd36b3e48bc6183ce29c013d1
tests/test_service.py     6abd1b310e5d8c00751402b01cb810b356b82301493877077a24107b5750b970
tests/test_api.py         9008f7b54a128feace3e290be015164c54d1b620f6463771c74b357bf62c54a1
```

## Dictamen y límites

**Aprobación técnica de QA para integrar el cambio acotado de fechas y auditoría**, con los criterios anteriores satisfechos por lectura y ejecuciones observadas. No se detectaron fallos en esta validación que requieran devolver el trabajo al desarrollador.

Esta aprobación **no es una aprobación humana**, no reemplaza la revisión del rol revisor y no declara completo el proyecto final. No se ejecutaron navegador, pruebas visuales, IA, MCP, fotografías, correo, autenticación de producción, despliegue, carga ni auditoría de seguridad exhaustiva. El problema de enlaces profundos después de cien reportes (R-02) queda fuera de esta corrección; el resultado no lo da por resuelto. La suite utiliza bases temporales y servidores de loopback con puertos efímeros, sin modificar la base persistente de la demo.

Este rol solo creó `qa-final.md` en esta actuación: no modificó código o tests, no creó commits y no inició subagentes.
