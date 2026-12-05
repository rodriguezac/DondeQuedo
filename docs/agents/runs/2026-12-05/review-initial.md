# Revisión independiente inicial — 2026-12-05

**Agente:** `/root/revision` · rol de revisión de código.  
**Proyecto:** DóndeQuedó.  
**Alcance:** lectura de `service.py`, `server.py`, `demo_server.py`, `web/app.js`, `web/home.js` y pruebas existentes. Ejecución de reproducciones con bases temporales; sin cambios de código, pruebas, datos de demo ni commits.

Esta revisión es independiente de la implementación histórica, realizada por otro agente. No demuestra IA generativa dentro del producto ni revisión de los 16 laboratorios.

## R-01 · P2 · La API acepta fechas que incumplen su contrato

**Ubicación:** `campus_recupera/service.py:87` a `93`; contrato de entrada en `docs/specs/api.md` y mensaje de error en la línea 90.

`date.fromisoformat` acepta más formatos que `YYYY-MM-DD`, y el límite de diez caracteres no los excluye. La entrada `20260101` se admite y normaliza a `2026-01-01`. La entrada `2026-W01-1` se admite y se guarda como `2025-12-29`. El usuario o un agente que llama a la API puede introducir un formato no admitido por el contrato y terminar con una fecha de calendario diferente de la lectura aparente de su texto.

**Reproducción ejecutada:** en `TemporaryDirectory`, crear `Service`, usar un actor miembro y registrar el mismo reporte válido cambiando solo `event_date`:

```text
'20260101' accepted -> 2026-01-01
'2026-W01-1' accepted -> 2025-12-29
'2026-01-01' accepted -> 2026-01-01
```

**Cambio acotado propuesto:** exigir exactamente dígitos ASCII en `YYYY-MM-DD` antes de `date.fromisoformat`; conservar después la validación de calendario y fecha futura. Probar formatos compacto y semanal, fecha imposible y formato canónico tanto en dominio como por HTTP. No normalizar silenciosamente los formatos fuera de contrato.

**Criterio de aceptación:** las entradas compacta/semanal devuelven 400 y no insertan reportes; una fecha canónica válida sigue insertándose; no se altera la regla de America/Panama.

## R-02 · P2 · Un enlace profundo válido deja de abrirse después de cien reportes

**Ubicación:** `campus_recupera/web/app.js:87` a `94` y `154` a `157`; límite del listado en `campus_recupera/service.py:123`.

La aplicación soporta `/app?object=<id>`, pero `showDetail` solo busca en los cien reportes del listado cargado en memoria. Si el objeto está fuera de esa primera página, retorna sin abrir el detalle y sin avisar. El endpoint individual `GET /api/reports/{id}` existe y permite resolverlo sin depender del listado.

**Reproducción ejecutada:** registrar un objeto en una base temporal y luego otros cien. El listado devuelve cien y ya no incluye al primero; `get_report` sigue devolviendo ese reporte correctamente. El código de `showDetail` retorna en la línea 89 al no encontrarlo. No se usó ni modificó la base de la demo.

```text
reportes_en_listado=100
primer_reporte_en_listado=False
reporte_sigue_existiendo=Objeto inicial
```

**Cambio acotado propuesto:** cuando el reporte no esté en el listado, resolver el ID por el endpoint individual antes de abrir el modal. Dar un mensaje comprensible para ID inexistente o fallo de red. Mantener la validación de ID y la autorización del backend; no ampliar privilegios ni cargar evidencia privada.

**Criterio de aceptación:** un enlace a un reporte anterior al centésimo sigue abriendo su detalle; un ID inexistente muestra error y no falla silenciosamente. El detalle de un reporte presente sigue funcionando.

## Aspectos verificados sin hallazgo adicional

- El backend restringe evidencia a reclamante o responsable y no expone identidad del reportante en los reportes.
- Revisión y devolución exigen responsable, impiden autorrevisión y usan transacciones más índices únicos para evitar dos aprobaciones.
- `app.js` y `home.js` escapan los campos aportados por usuarios al construir HTML. Los fragmentos con `innerHTML` de encabezados por perfil son constantes del código.
- El adaptador con selector de roles está identificado como demo local y no se trata aquí como autenticación de producción defectuosa.
- Los rechazos automáticos por devolución no generan eventos individuales; ya está documentado como límite conocido. No se presenta como hallazgo nuevo de esta revisión.

## Límites y entrega

No se hizo una auditoría exhaustiva de seguridad, revisión visual del navegador ni pruebas de IA/MCP, todavía pendientes. Los hallazgos se comunicaron al coordinador para asignar una corrección al agente de desarrollo y una validación independiente a QA. El revisor queda disponible para comprobar el diff corregido.

**Decisión de coordinación recibida:** el principal seleccionó R-01 para esta iteración y añadirá la auditoría individual de rechazos automáticos propuesta por el analista. R-02 queda como hallazgo pendiente independiente. Esta selección corresponde al coordinador; no se atribuye como aprobación humana de la estudiante.
