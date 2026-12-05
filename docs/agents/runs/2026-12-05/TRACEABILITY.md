# Trazabilidad de la primera ronda multiagente

**Fecha:** 5 de diciembre de 2026. **Base:** d0539a422b2cc39e9463493c080e098d04d2ed46. **Coordinador:** /root.

## Encargo humano y dirección

La estudiante autorizó revisar los dieciséis laboratorios, ejecutar agentes separados de análisis/desarrollo/revisión/QA y registrar aportes y decisiones. Indicó que los laboratorios estaban abiertos en Teams. Esta autorización cubre la ronda. La elección técnica de fechas y auditoría fue del coordinador a partir de los informes; no es una aceptación manual de código atribuida a la estudiante.

## Traspasos reales

1. **/root/analisis:** leyó requisitos/código y propuso auditar rechazos automáticos. Definió AN-CA-01…06; incorporó AN-CA-07/08 tras recibir el hallazgo de fechas del revisor. Salida: [analysis.md](analysis.md).
2. **/root/revision, primera pasada:** reprodujo fecha compacta/semana aceptada fuera del contrato y enlace profundo fuera de la primera página de reportes. Salida: [review-initial.md](review-initial.md).
3. **/root/qa, baseline:** ejecutó independientemente 21 pruebas y comprobó sintaxis de ambos scripts. Salida: [qa-baseline.md](qa-baseline.md).
4. **/root, coordinación:** seleccionó alcance pequeño: fecha estricta y auditoría. Dejó el enlace profundo fuera del cambio para evitar expansión. Encargó archivos y criterios, sin UI, dependencias ni integración de modelos.
5. **/root/desarrollo:** implementó en service.py y añadió cuatro pruebas. Ejecutó 25 pruebas. Salida: [development.md](development.md).
6. **/root/revision, segunda pasada:** inspeccionó el diff y AN-CA-01…08, ejecutó 25 pruebas y emitió aprobación técnica acotada. Salida: [review-final.md](review-final.md).
7. **/root/qa, validación final:** inspeccionó criterios/diff y ejecutó nuevamente 25 pruebas, ambos chequeos de sintaxis y diff. Registró hashes de los tres archivos validados. Salida: [qa-final.md](qa-final.md).
8. **/root, integración:** contrastó entregables, actualizó documentación y registro y preparó commits locales identificados. Los agentes trabajaron sobre el mismo checkout con archivos de salida separados; se evitó edición concurrente de los archivos del desarrollador.

## Criterio → implementación → prueba → evidencia

- **AN-CA-01,02,05:** eventos por pendiente del reporte, actor y privacidad. Implementación `Service.return_object` y `Service.audit`. Prueba `DomainTests.test_return_audits_only_automatic_rejections_without_private_evidence`; revisión y QA finales.
- **AN-CA-03:** transacción completa. Implementación `BEGIN IMMEDIATE` y rollback del gestor de conexión. Prueba `DomainTests.test_return_rolls_back_states_and_audit_if_automatic_rejection_audit_fails`: el segundo evento falla mediante trigger y se comparan íntegramente reports, claims y audit.
- **AN-CA-04:** reintento sin duplicados. Estado previo `approved` obligatorio; comprobado en el test de auditoría anterior y pruebas de devolución existentes.
- **AN-CA-06:** implementación revisada y ejecución independiente; desarrollo, revisión final y QA final son informes de agentes distintos.
- **AN-CA-07:** contrato ASCII YYYY-MM-DD antes de parseo de calendario. Implementación `Service.create_report`; pruebas `DomainTests.test_report_date_requires_canonical_calendar_format_without_writes` y `APITests.test_report_date_contract_rejects_noncanonical_and_impossible_dates`.
- **AN-CA-08:** calendario y no futuro conservados. Fecha bisiesta aceptada, fecha imposible rechazada en los casos anteriores; fecha futura rechazada en `DomainTests.test_invalid_report_rejected`.

## Evidencia y límites de la ronda

Baseline: 21 pruebas. Desarrollo: 25; revisión independiente: 25; QA final: 25. Los tiempos reportados son del runner, no ahorros de desarrollo. No se midió línea base humana. No se reconstruye una fase roja que no se ejecutó como tal.

R-01 (fecha) se corrige. La brecha de auditoría se corrige. R-02 (enlace profundo de un objeto no incluido entre los primeros 100 reportes) sigue pendiente y se registra en el backlog.

Aprobaciones de revisión y QA son técnicas de esos agentes. No equivalen a aceptación humana de la estudiante. No hay MCP propio, PR remoto, CI cloud, merge ni despliegue demostrado por esta ronda; tampoco completa los agentes dentro del producto. El coordinador ejecuta los commits de integración con identidad de agente, sin firmar por la estudiante.
