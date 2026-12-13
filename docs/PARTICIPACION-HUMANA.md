# Participación humana y trabajo de los agentes

**Estudiante y directora del proyecto:** Angélica Rodríguez.
**Proyecto:** DóndeQuedó · DSaIA-242.
**Registro de atribución:** 13 de diciembre de 2026.

## Qué aportó Angélica

Angélica definió el tema, solicitó las funcionalidades, eligió el nombre y la dirección visual, organizó prioridades, encargó el trabajo a los agentes y dio feedback sobre las versiones de la aplicación. Estas intervenciones son aportes humanos de dirección de producto y del proceso de desarrollo.

La evidencia de origen son sus solicitudes en el chat de desarrollo. Este documento relaciona esas decisiones con los cambios guardados en Git y complementa el [AI Development Log](AI-DEVELOPMENT-LOG.md). Es una atribución retrospectiva: no cambia la fecha ni el contenido de los commits anteriores.

## Decisiones humanas y cambios relacionados

### Tema y puesta en marcha

- **Dirección humana:** seleccionar una aplicación universitaria de objetos perdidos y encontrados con fotografías, IA, reclamación y devolución; pedir revisar la consigna de Teams y comenzar el proyecto.
- **Ejecución de agentes:** documentación inicial, modelo de dominio, API, pruebas y demo.
- **Commits:** [b848a5e](https://github.com/rodriguezac/DondeQuedo/commit/b848a5e), [a80198b](https://github.com/rodriguezac/DondeQuedo/commit/a80198b) y [798b3a7](https://github.com/rodriguezac/DondeQuedo/commit/798b3a7).

### Nombre e identidad visual

- **Dirección humana:** escoger «DóndeQuedó» entre las propuestas; solicitar una portada con hero e información; aportar referencias de diseño y pedir que todos los perfiles compartieran ese estilo.
- **Ejecución de agentes:** cambio de marca, composición de portada y adaptación de las pantallas.
- **Commits:** [a5a4d0c](https://github.com/rodriguezac/DondeQuedo/commit/a5a4d0c), [47279fa](https://github.com/rodriguezac/DondeQuedo/commit/47279fa) y [d0539a4](https://github.com/rodriguezac/DondeQuedo/commit/d0539a4).

### Planificación y roles de agentes

- **Dirección humana:** pedir revisar los 16 laboratorios, ejecutar roles separados de análisis, desarrollo, revisión y QA y registrar aportes, correcciones y decisiones.
- **Ejecución de agentes:** lectura de guías, análisis, implementación, revisión, pruebas y trazabilidad por rol.
- **Commits:** [b740b44](https://github.com/rodriguezac/DondeQuedo/commit/b740b44), [3850d92](https://github.com/rodriguezac/DondeQuedo/commit/3850d92), [307edc2](https://github.com/rodriguezac/DondeQuedo/commit/307edc2) y [aa20c6e](https://github.com/rodriguezac/DondeQuedo/commit/aa20c6e).
- **Evidencia complementaria:** [roles](agents/ROLES.md) y [trazabilidad de la primera ronda](agents/runs/2026-12-05/TRACEABILITY.md).

### Acceso, fotografías e IA

- **Dirección humana:** solicitar autenticación real y permisos, fotografías privadas, IA multimodal, herramientas MCP y coincidencias con explicaciones.
- **Ejecución de agentes:** módulos de cuentas y medios, pipeline de dos roles, consultas MCP y su integración en la interfaz.
- **Commits:** [9510a64](https://github.com/rodriguezac/DondeQuedo/commit/9510a64), [b3e5fd9](https://github.com/rodriguezac/DondeQuedo/commit/b3e5fd9) y [2986320](https://github.com/rodriguezac/DondeQuedo/commit/2986320).

### Cuentas, notificaciones y recuperación de objetos

- **Dirección humana:** solicitar evaluación de IA, verificación y recuperación de contraseña, avisos, cierre de pérdida/hallazgo y una skill propia. Elegir correo y contraseña más Google y Microsoft; pedir mayúsculas, números, confirmación y botón para ver la contraseña.
- **Ejecución de agentes:** implementación de los flujos, evaluación, validaciones y documentación.
- **Commits:** [b8e30ad](https://github.com/rodriguezac/DondeQuedo/commit/b8e30ad), [3f45d18](https://github.com/rodriguezac/DondeQuedo/commit/3f45d18) y [00e8d64](https://github.com/rodriguezac/DondeQuedo/commit/00e8d64).
- **Estado pendiente:** la elección de Google/Microsoft consta como decisión de alcance; su activación con credenciales externas aún está pendiente. Solicitar una función no se registra como prueba de que ya funciona.

### Repositorio y materiales de entrega

- **Dirección humana:** pedir accesibilidad, repositorio remoto, PR, CI, despliegue, arquitectura final y presentación de hasta cinco diapositivas y cuatro minutos; solicitar terminar el repositorio abierto en Chrome y subirlo con README.
- **Ejecución de agentes:** configuración de GitHub, revisión técnica, Docker/CI y elaboración de documentación, diagrama y presentación.
- **Commits:** [404d5cc](https://github.com/rodriguezac/DondeQuedo/commit/404d5cc), [13b9c25](https://github.com/rodriguezac/DondeQuedo/commit/13b9c25), [ca3640a](https://github.com/rodriguezac/DondeQuedo/commit/ca3640a) y [c028ac7](https://github.com/rodriguezac/DondeQuedo/commit/c028ac7).
- **Integración:** [PR #5](https://github.com/rodriguezac/DondeQuedo/pull/5), ejecutado por el agente por solicitud de la estudiante. No se atribuye a ella una revisión manual de código o ejecución de pruebas que no esté registrada.

### Feedback e iteración de la interfaz

- **Dirección humana:** pedir que el README informe sobre el proyecto; solicitar «Volver arriba», precisar que fuera flotante y visible al hacer scroll y solicitar que el encabezado reaparezca al detener el desplazamiento.
- **Ejecución de agentes:** modificaciones en documentación, HTML, CSS y JavaScript y comprobaciones de la interfaz.
- **Commits:** [77a4561](https://github.com/rodriguezac/DondeQuedo/commit/77a4561), [ca73a46](https://github.com/rodriguezac/DondeQuedo/commit/ca73a46), [51d6602](https://github.com/rodriguezac/DondeQuedo/commit/51d6602) y [8cd37b3](https://github.com/rodriguezac/DondeQuedo/commit/8cd37b3).

## Cómo interpretar los commits

Los prefijos históricos `[agent:coordinador]`, `[agent]` y `[agents:...]` identificaban a los agentes ejecutores. No resumían toda la participación en el cambio y omitían en el título la dirección humana que lo originó. La atribución anterior completa esa información sin modificar los identificadores históricos.

En los nuevos commits dirigidos por la estudiante se utilizará:

```text
[humano+agente] tipo: descripción del cambio

Dirección humana: Angélica Rodríguez — solicitud, requisitos o feedback concreto.
Ejecución agente: Codex — implementación, documentación o comprobaciones realizadas.
```

La etiqueta describe la participación de ambas partes, no que ambas hayan escrito manualmente el código o ejecutado el comando Git. El nombre de autor configurado en Git, los roles de participación y la aprobación técnica son datos distintos.

Las decisiones internas que tome un agente se identificarán como tales. Un cambio exclusivamente manual de la estudiante podrá etiquetarse `[humano]` cuando exista esa intervención. La exposición, la aceptación final y la entrega al profesor no se dan por realizadas por esta atribución.
