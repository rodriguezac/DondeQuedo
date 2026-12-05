# Desarrollo independiente — 2026-12-05

**Agente y rol:** `/root/desarrollo` — implementación.  
**Proyecto:** DóndeQuedó.  
**Entrada:** encargo acotado del coordinador dentro de la solicitud humana de ejecutar agentes separados. Se leyeron los informes `analysis.md` de `/root/analisis` y `review-initial.md` de `/root/revision`, además del servicio y pruebas existentes.  
**Fecha:** 5 de diciembre de 2026, fecha del cliente en America/Panama. No se atribuye una aprobación humana adicional.

## Cambios implementados

1. **Formato contractual de fecha (R-01, AN-CA-07/08).** Antes de `date.fromisoformat`, `create_report` exige el patrón ASCII `[0-9]{4}-[0-9]{2}-[0-9]{2}` sobre el valor limpio devuelto por la validación de texto existente. Se rechazan las representaciones compacta, de semana ISO, componentes incompletos y dígitos no ASCII. Se conservan la validación real del calendario y la prohibición de fechas futuras según America/Panama. No se cambió el tratamiento general previo de espacios exteriores de campos de texto.
2. **Auditoría de rechazos automáticos (AN-CA-01 a 06).** En la transacción existente de `return_object`, se identifican las reclamaciones pendientes del mismo reporte. Se conservan los cambios de estado actuales y se registra una acción `claim.rejected_on_return` por cada reclamación afectada, con `entity_id` de la reclamación y el actor responsable. Se conserva `object.returned` para la entrega principal. Los eventos solo usan las columnas de auditoría existentes: actor, acción, ID y fecha; no reciben la evidencia privada.

La consulta y las actualizaciones permanecen dentro de `BEGIN IMMEDIATE`; el gestor de conexión revierte todos los estados y eventos si falla una escritura. No se agregó esquema, dependencia, endpoint, permiso ni cambio visual.

## Archivos modificados por este agente

- `campus_recupera/service.py` — validación y auditoría.
- `tests/test_service.py` — tres casos nuevos de dominio.
- `tests/test_api.py` — un caso nuevo de contrato HTTP.
- Este informe.

El diff de código y pruebas contiene 97 inserciones en tres archivos. No se crearon commits desde este rol ni se modificaron datos de la demo.

## Pruebas añadidas y comportamiento observado

- Rechazo de fechas compactas, de semana ISO, incompletas, con dígitos no ASCII y fechas imposibles; error 400 y ausencia de escrituras. Una fecha canónica de día bisiesto válido conserva su valor.
- Rechazo por HTTP de fechas no canónicas/imposibles sin crear reportes; una fecha canónica sigue respondiendo 201.
- Dos reclamaciones pendientes del reporte reciben exactamente un evento automático cada una, atribuible al responsable. Una reclamación previamente rechazada y una pendiente de otro reporte quedan fuera del alcance. No se copia evidencia privada. Reintentar la devolución no agrega auditoría.
- Un trigger SQLite de prueba provoca un fallo al insertar el segundo evento automático, después de que el primero fue escrito dentro de la transacción. La prueba compara estados y auditoría completos antes/después y comprueba que la operación se revierte entera.

## Comandos y resultados reales

```text
python3 -m unittest discover -s tests -v
Ran 25 tests in 3.268s
OK

git diff --check
(sin salida; correcto)
```

Se ejecutó la batería completa una vez después de implementar los cambios. El total pasó del baseline comunicado de 21 a 25 pruebas. El tiempo anterior es el que imprimió unittest; no se usa para afirmar aceleración respecto a desarrollo humano.

## Entrega a otros roles y límites

Se comunicaron los archivos y resultados al coordinador para una segunda revisión de `/root/revision` y ejecución independiente de `/root/qa`. Este informe no sustituye ni anticipa sus conclusiones. El caso R-02 de enlaces profundos después de cien reportes quedó expresamente fuera del encargo. Tampoco se implementaron IA generativa de producto, MCP, fotografías, identidad real, notificaciones o despliegue. Este agente no revisó los laboratorios de Teams.
