# Análisis independiente — DóndeQuedó

**Fecha de trabajo:** 5 de diciembre de 2026 (fecha del usuario, America/Panama).  
**Agente y rol:** `/root/analisis` — análisis de requisitos y alcance.  
**Entrada:** solicitud de revisar laboratorios, ejecutar análisis/desarrollo/revisión/QA como agentes separados y registrar el proceso real.  
**Límite de esta actuación:** solo análisis e informe; no se modifica código, no se ejecutan pruebas y no se crean commits desde este rol.

## Fuentes efectivamente leídas

- `docs/CONSIGNA.md`: síntesis de la asignación y PDF consultados por el agente principal el 4 de diciembre. Este agente no abrió el PDF original ni Teams.
- `docs/specs/business-rules.md`, `api.md`, `data-model.md` y `architecture.md`.
- `docs/issues/BACKLOG.md`, `docs/agents/ROLES.md` y `docs/reviews/ITERACION-01.md`.
- `campus_recupera/service.py`, `server.py` y `tests/test_service.py`.
- Inventario local de ramas y remotos: existen `main` y `feat/core-api`; no se mostró un remoto configurado.

Los 16 laboratorios **no han sido leídos por este agente**. Su recuperación está a cargo del agente principal. No se asignan nombres, tecnologías ni contenidos supuestos a laboratorios concretos.

## Qué exige la guía y qué pertenece al producto

La guía pide resolver el tema con IA generativa y multiagentes, definir roles, conservar dirección humana y evidenciar el ciclo DevSoft. Enumera Git con ramas, issues, commits identificables, PRs o equivalente, pruebas, historial, modelo de datos, arquitectura final, README, AI Development Log y especificaciones. Pide contemplar todos o la mayoría de los conceptos del semestre y los 16 laboratorios. La síntesis observada solicita MCP para integraciones de IA y Markdown/skills como complemento. La presentación es de máximo 4 minutos y 5 diapositivas, con demo.

Las fotografías privadas, coincidencias de objetos, identidad real, avisos y cierre de reportes vinculados forman parte de la solución elegida; no son una lista literal independiente del PDF. No debe afirmarse que el PDF obliga a usar un proveedor de LLM, framework web, nube o GitHub concreto. El ciclo sugerido incluye despliegue, pero la guía permite trabajo local, nube o híbrido.

## Estado observado y brechas priorizadas

1. **Evidencia multiagente del desarrollo:** los roles y la secuencia están documentados, pero su documento de estado aún dice que las iteraciones previas fueron de agente único. Esta ejecución debe producir informes separados, una implementación concreta, revisión y comprobación posterior. Definir roles por sí solo no prueba ejecución multiagente.
2. **Revisión de laboratorios:** sigue sin evidencia en los archivos leídos. Debe existir correspondencia verificable entre instrucciones recuperadas y archivos, pruebas o acciones del proyecto. No basta una lista genérica de tecnologías.
3. **Producto con IA:** la arquitectura declara expresamente que el modelo no está conectado y MCP sigue pendiente. La imagen generada para la portada no cumple el análisis de coincidencias del producto.
4. **Auditoría de transiciones:** `return_object` rechaza automáticamente las demás reclamaciones pendientes, pero registra solo `object.returned`. Tanto el modelo de datos como la autorrevisión previa reconocen la trazabilidad individual pendiente. Es una mejora acotada y ya alineada con reglas de negocio.
5. **Evidencia de entrega final:** hay ramas y documentos locales, pero no remoto observado, tickets publicados, PR o revisión independiente terminada ni diagrama final aplicado a la implementación terminada. Publicar en una plataforma determinada no es requisito deducible del PDF.
6. **Pruebas:** existen pruebas que verifican permisos, estados y una devolución auditada, pero la comprobación actual solo cuenta el evento `object.returned`; no exige auditoría de cada rechazo automático. Los resultados actuales deben quedar a cargo de QA, no atribuirse a este análisis como ejecución propia.

## Mejora pequeña recomendada para la ronda multiagente

**Propuesta de issue local:** completar la auditoría de reclamaciones rechazadas automáticamente al registrar una devolución. El principal puede asignar el identificador definitivo.

**Necesidad:** cuando un mismo objeto tiene una reclamación aprobada y otras pendientes, el cierre cambia varias solicitudes. Debe poder saberse qué reclamaciones fueron rechazadas por esa devolución y quién ejecutó el cierre, sin incorporar la evidencia privada en el registro.

**Alcance mínimo:** modificar únicamente la transacción de devolución y sus pruebas/documentación. Reutilizar la tabla `audit`; no requiere una nueva API, interfaz, proveedor de IA ni migración de esquema.

### Criterios de aceptación propuestos

- **AN-CA-01 — evento por rechazo:** dada una reclamación aprobada y dos pendientes sobre el mismo reporte, al registrar la devolución se crea un evento de auditoría por cada pendiente rechazada, con su `entity_id` y el actor responsable. Una acción específica, por ejemplo `claim.rejected_on_return`, distingue el cierre automático de una decisión manual.
- **AN-CA-02 — alcance correcto:** la reclamación aprobada pasa a `returned`; solo las pendientes del mismo reporte pasan a `rejected`. Una reclamación ya rechazada o perteneciente a otro reporte no recibe un nuevo evento de rechazo automático.
- **AN-CA-03 — transacción completa:** si falla la persistencia de un evento de auditoría, se revierten tanto la devolución como los rechazos y los eventos nuevos. Ningún cambio de estado queda confirmado sin su trazabilidad.
- **AN-CA-04 — sin duplicados:** intentar devolver nuevamente la misma reclamación mantiene el conflicto actual y no agrega eventos ni modifica el resultado existente.
- **AN-CA-05 — privacidad y permisos:** el evento conserva solo actor, acción, identificador y fecha; no copia evidencia privada, datos de contacto ni amplía quién puede devolver objetos.
- **AN-CA-06 — validación observable:** desarrollo aporta pruebas del comportamiento nuevo; revisión inspecciona el diff y QA ejecuta la batería y reporta los comandos/resultados realmente observados. No dar la mejora por terminada antes de esa devolución de QA.

## Recomendación para mapear los 16 laboratorios

Para cada laboratorio recuperado, conservar título exacto, fuente/adjunto, objetivo leído, conceptos explícitos y el grado de lectura (instrucciones, adjunto o ambos). Mapear después a una evidencia concreta de DóndeQuedó: archivo, prueba, commit o ejecución de agente, indicando `aplicado`, `parcial`, `propuesto` o `no aplica con justificación`.

Separar siempre tres afirmaciones distintas: «el laboratorio enseña X», «el proyecto propone X» y «se ejecutó X». Solo la primera exige haber leído esa fuente y solo la tercera admite estado completado con evidencia. Si un adjunto no se consigue abrir, conservar ese límite en lugar de completar su contenido de memoria.

Las etiquetas temáticas genéricas que podrían resultar útiles —sin atribuirlas aún a ningún laboratorio— son requisitos, prompts/instrucciones, roles, arquitectura, Git, pruebas, revisión, MCP, integración de modelos, documentación y evaluación. La lista definitiva debe surgir del contenido real.

## Comunicación y decisiones

Se comunicó al agente principal la propuesta de auditoría como mejora acotada. La selección e integración final corresponden al coordinador y a la dirección humana. No se atribuye a la estudiante ninguna aprobación adicional ni se declara un porcentaje de aceleración.

## Ajuste de alcance acordado con el coordinador

El agente principal aceptó técnicamente completar la auditoría de rechazos automáticos y comunicó un hallazgo del rol revisor: la conversión con `date.fromisoformat` también admite representaciones compactas o de semana ISO que no corresponden al contrato publicado `YYYY-MM-DD`. Esta decisión es del coordinador dentro de la autorización de trabajo, **no una aprobación humana adicional**.

Se agrega la validación estricta del formato de fecha al mismo cambio pequeño, sin ampliar el alcance a nuevas funciones de producto.

- **AN-CA-07 — formato contractual:** solo se aceptan fechas de calendario escritas con año de cuatro dígitos, mes de dos y día de dos separados por guiones (`YYYY-MM-DD`). Un valor válido como `2026-01-01` sigue aceptado. Representaciones como `20260101` y `2026-W01-4` se rechazan con error de validación 400 y no crean reportes ni eventos.
- **AN-CA-08 — validez temporal conservada:** exigir el formato no sustituye validar el calendario ni la regla de no futuro en America/Panama. Valores imposibles como `2026-02-30` y fechas futuras siguen rechazados; fechas canónicas válidas no futuras conservan su comportamiento.

El hallazgo de fechas se atribuye al revisor que lo comunicó al coordinador; este agente lo incorpora como requisito y criterio verificable, sin adjudicarse el descubrimiento o su ejecución de pruebas.
