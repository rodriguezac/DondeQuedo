# Segunda revisión independiente — 2026-12-05

**Agente:** `/root/revision` · revisión de código.  
**Entrada:** criterios AN-CA-01 a AN-CA-08 en `analysis.md`, R-01 del informe inicial, encargo del coordinador y entrega del agente `/root/desarrollo` en `development.md`.  
**Objeto revisado:** diff de trabajo contra HEAD de `campus_recupera/service.py`, `tests/test_service.py` y `tests/test_api.py`: 97 inserciones, sin eliminaciones, en tres archivos. No se modifica código, pruebas ni commits desde este rol.

## Resultado

**Aprobación técnica acotada:** no se encontraron defectos nuevos que impidan integrar este diff. R-01 queda corregido en el alcance revisado. La auditoría individual de rechazos automáticos cumple los criterios definidos y conserva permisos, privacidad y transacción completa. Esta conclusión es del revisor; **no equivale a aceptación humana de la estudiante ni certifica el proyecto completo**.

## Verificación de criterios

- **AN-CA-01 — evento por rechazo:** las líneas 201 a 209 del servicio seleccionan las pendientes del reporte, las rechazan y emiten `claim.rejected_on_return` con cada ID. La prueba con dos pendientes exige exactamente dos eventos y el actor responsable.
- **AN-CA-02 — alcance correcto:** la selección y actualización usan `report_id` y estado `pending`. La prueba deja fuera una reclamación previamente rechazada, otra de un reporte distinto y la aprobada que se entrega.
- **AN-CA-03 — transacción completa:** la selección, cambios de estado y escrituras de auditoría continúan dentro de `BEGIN IMMEDIATE` y el gestor de conexión revierte en cualquier excepción. Se inspeccionó la prueba con trigger: en su base limpia el primer evento se inserta y el segundo falla; se comparan `reports`, `claims` y `audit` completos antes y después, confirmando reversión total.
- **AN-CA-04 — sin duplicados:** permanece el requisito de estado `approved`; la prueba reintenta una devolución y exige que la auditoría no cambie.
- **AN-CA-05 — privacidad y permisos:** la nueva llamada a `audit` solo transmite actor, acción e ID; reutiliza fecha y columnas existentes, sin evidencia. No aparecen nuevos endpoints ni se relajan `custodian` o el bloqueo de devolución propia.
- **AN-CA-06 — validación observable:** desarrollo añadió cuatro pruebas y documentó su ejecución. Este revisor ejecutó por separado la batería completa y el control de diff. La comprobación adicional del rol QA debe quedar en su informe propio, no se atribuye aquí como ya realizada.
- **AN-CA-07 — formato contractual:** el patrón `[0-9]{4}-[0-9]{2}-[0-9]{2}` con `re.fullmatch` excluye formas compactas, semanales y dígitos no ASCII antes de interpretar el calendario. Se aplica al valor limpio de la validación existente; se conserva la normalización previa de espacios exteriores, expresamente documentada por desarrollo. Las pruebas de dominio/HTTP exigen 400 y ausencia de inserciones para formatos fuera de contrato.
- **AN-CA-08 — calendario y tiempo:** siguen activos `date.fromisoformat` y la comparación con el día en America/Panama. Se mantiene la prueba de fecha futura y se añade una fecha bisiesta canónica válida y una fecha imposible.

## Ejecuciones propias del revisor

```text
python3 -m unittest discover -s tests -v
Ran 25 tests in 3.264s
OK

git diff --check
(sin salida; correcto)
```

La batería se ejecutó una vez durante esta segunda revisión. Sus reproducciones usan bases temporales y no alteran la demo. No se midió ahorro de tiempo respecto a trabajo humano.

## Pendientes fuera de alcance

- **R-02 sigue abierto:** el detalle de un enlace profundo a un reporte fuera del primer listado de cien todavía retorna silenciosamente. No se incluyó ni se da por corregido.
- No se revisó nuevamente todo el frontend ni se probó IA, MCP, fotos, identidad de producción o despliegue; no forman parte de este diff.
- Los cambios de documentación general y trazabilidad de entrega deberán integrarse por el coordinador. Los informes de este rol conservan la distinción entre hallazgo, decisión del coordinador y aceptación humana.
