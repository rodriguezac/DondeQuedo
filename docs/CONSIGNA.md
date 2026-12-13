# Consigna del proyecto final

## Fuente original verificada

Revisión directa del PDF **DSaIA-ProyectoFinal-1GS242.pdf**, aportado por Angélica el **13 de diciembre de 2026**: una página, autor Regis Rivera, curso **Tópicos Especiales II, 1GS-242 II 2026, UTP-FISC**. Se inspeccionó la página renderizada completa y se extrajo su texto. SHA-256: `934429fe087dc3c37c5ea0d5f223e63f05a5898f70a1591e1e49f102ad1297bb`.

Este archivo resume la guía; el documento del profesor conserva la autoridad sobre los requisitos. La guía no establece una rúbrica detallada de puntos por funcionalidad: indica que los parámetros se explicarán antes de las presentaciones.

## Pregunta central

Cómo utilizar IA y multiagentes para acelerar el ciclo completo de desarrollo de software sin sacrificar calidad.

## Aspectos funcionales

- Tema libre, problema/necesidad claramente definidos y arquitectura de alto nivel, enviados previamente al profesor. La estudiante debe confirmar que realizó ese envío; la existencia de los archivos en Git no acredita el envío.
- IA generativa aplicada al tema elegido y todos o la mayoría de los conceptos del semestre, practicados en los 16 laboratorios.
- Ciclo sugerido: idea, descubrimiento, requerimientos, backlog, UX/UI, arquitectura, desarrollo, revisión de código, pruebas, despliegue, feedback y mejoras.

## Aspectos técnicos

- Multiagentes según las necesidades, con un rol definido para cada uno.
- La estudiante es la jefa/directora del proyecto; los agentes apoyan distintas fases.
- Elección libre de LLM y lenguaje, con trabajo local, nube o combinación.
- MCP para integrar tecnologías relacionadas con IA generativa o afines.
- Skills y Markdown como complemento de la elaboración del proyecto.

## Elementos que se deben entregar

1. [Repositorio Git y ramas](https://github.com/rodriguezac/DondeQuedo/branches).
2. [Issues](https://github.com/rodriguezac/DondeQuedo/issues).
3. [Commits identificables](https://github.com/rodriguezac/DondeQuedo/commits/main/) y [atribución humana/agentes](PARTICIPACION-HUMANA.md).
4. [PR o equivalente](https://github.com/rodriguezac/DondeQuedo/pull/5), humano y/o agente.
5. [Pruebas automatizadas y CI](../.github/workflows/ci.yml).
6. [Historial de cambios](CHANGELOG.md).
7. [Pruebas unitarias](../tests/).
8. [Modelo de datos](specs/data-model.md).
9. [Arquitectura final](specs/architecture-final.png) y [editable](specs/architecture-final.drawio).
10. [README](../README.md).
11. [AI Development Log](AI-DEVELOPMENT-LOG.md).
12. Specs: [outcome](specs/outcome.md), [architecture](specs/architecture.md), [business-rules](specs/business-rules.md), [API](specs/api.md), [acceptance criteria](specs/acceptance-criteria.md) y [ai-log](specs/ai-log.md), más las que se consideren necesarias.

Las referencias para encontrar estos elementos están en README y en las specs. La [participación humana](PARTICIPACION-HUMANA.md) distingue las decisiones de Angélica de la ejecución de los agentes.

## Presentación y respuestas

- **Máximo cuatro minutos y no más de cinco diapositivas**, incluida la portada.
- Arquitectura de alto nivel original y final cuando hubo cambios.
- Mostrar cuatro elementos de la sección de entrega y, además, AI Development Log.
- Demo del proyecto y respuestas breves a preguntas de compañeros/profesor.
- Presenciar todas las exposiciones, permanecer hasta la última y participar en el cierre. Se considera la asistencia.

La presentación preparada muestra repositorio/ramas, issues/PR, pruebas/CI y specs, además de AI Development Log. El [guion y recorrido de demo](presentation/README.md) reserva 3:40 y 20 segundos de margen. Un guion preparado no demuestra que la exposición ya se ensayó o realizó.

## Ponderación y fechas del PDF

- **40 %:** repositorio, issues, commits, specs, aplicación y temas aplicados.
- **60 %:** presentación y respuestas a dudas.
- Exposición: **14 de diciembre, 6:30 p. m.–8:30 p. m., salón 3-418**, con puntualidad.
- Entrega del proyecto en la asignación «Proyecto Final» de MS Teams: **16 de diciembre, 5:30 p. m.**, como máximo según el PDF. Una entrega tardía resta puntos.
- Respuestas incorrectas también pueden restar puntos. Entregar todos los elementos no garantiza por sí solo una calificación máxima.

## Diferencia con Teams y tareas humanas pendientes

La consulta histórica de Teams del 4 de diciembre mostró vencimiento el **14 de diciembre de 2026 a las 5:30 p. m.** y cierre ese día a las 8:30 p. m. Esto difiere del plazo del PDF. No se ha verificado de nuevo el estado de Teams en esta revisión ni se presupone una prórroga: confirmar con el profesor y trabajar con el plazo más temprano mientras se aclara.

Pendientes de la estudiante: confirmar el envío previo de tema/outcome/arquitectura, ensayar exposición y preguntas, confirmar fecha efectiva y realizar la entrega en Teams. Esta tarea no envía mensajes ni realiza la entrega en su nombre.
