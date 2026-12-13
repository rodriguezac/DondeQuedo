# Agentes para acelerar el ciclo DevSoft

## Estado de ejecución

Hasta el 4 de diciembre las iteraciones fueron elaboradas por un único agente Codex con supervisión del usuario. El 5 de diciembre se ejecutó la primera ronda real con cuatro agentes independientes: `/root/analisis`, `/root/desarrollo`, `/root/revision` y `/root/qa`, coordinados por `/root`. Los informes y traspasos están en [TRACEABILITY.md](runs/2026-12-05/TRACEABILITY.md).

La ronda completó validación estricta de fecha y auditoría individual de rechazos automáticos. Baseline de 21 pruebas; resultado final de 25 aprobado por revisión y QA separados. No se presenta este trabajo local como agente cloud ni como agentes generativos ya integrados al producto. Cambiar de instrucciones dentro de un mismo chat no se contabiliza como agente independiente.

## Dirección y coordinación

La estudiante dirige el proyecto: define alcance, valida entregables y conserva las decisiones. El coordinador asigna una tarea acotada por issue, comunica dependencias, integra cambios y registra resultados. Los agentes no envían mensajes al profesor ni entregan el trabajo por iniciativa propia.

## Roles y contratos de trabajo

- **Analista de producto:** recibe tema, outcome y consigna. Produce historias con criterios de aceptación, prioridades y preguntas abiertas. No decide detalles no confirmados de los laboratorios. Entrega a arquitectura y QA.
- **Arquitecto:** recibe historias y restricciones. Produce decisiones de arquitectura, modelo de datos, contrato API y diseño de MCP. Distingue estado actual y objetivo. Entrega a desarrollo y revisión.
- **Diseñador UX/UI:** recibe usuarios, flujos y permisos. Produce pantallas de reporte, coincidencia, reclamación y revisión, con estados de carga, error y vacío. No expone datos de contacto o pruebas de propiedad en vistas públicas.
- **Desarrollador:** recibe un issue y criterios. Implementa código en rama de funcionalidad, aporta pruebas y un resumen del cambio. No marca como implementada una llamada a IA simulada.
- **Revisor de código:** recibe diff y criterios. Revisa permisos, privacidad, fallos de estado, concurrencia y errores. Reporta hallazgos accionables con ubicación y gravedad. Idealmente agente independiente del autor.
- **QA:** recibe historias y aplicación. Ejecuta pruebas unitarias, integración y flujos negativos; registra comando, resultado y limitaciones. Puede devolver el trabajo a desarrollo.
- **Documentación y demo:** recibe cambios y evidencia verificada. Actualiza README, changelog y AI Development Log; prepara guion de 4 minutos y hasta 5 diapositivas. No inventa métricas de velocidad ni pruebas ejecutadas.

## Secuencia de colaboración prevista

Dirección → análisis → arquitectura y UX → desarrollo → revisión → QA → documentación → validación de la estudiante. Las devoluciones de revisión y QA abren correcciones y nuevas comprobaciones. Solo tareas independientes podrán ejecutarse en paralelo.

Cada ejecución deberá registrar: issue, rol, agente/sesión real, entrada, salida o archivos, herramientas usadas, decisiones, duración medida si existe, intervención humana y validación. El autor de commits identifica al agente; la estudiante solo firma sus propios cambios.

## Cómo evaluar aceleración sin sacrificar calidad

Registrar tiempos realmente observados por tarea, trabajo rehecho, defectos detectados, fallos escapados y criterios aprobados. Comparar solo tareas comparables; si no existe línea base humana, declarar que no puede cuantificarse un porcentaje de mejora. Se puede demostrar apoyo de IA con trazabilidad sin inventar ahorros.

## Identificación de los siguientes commits

Por indicación de Angélica, los cambios que ella dirige se identificarán con `[humano]`. El título describe su decisión o requisito y el cuerpo registra el apoyo del agente en edición, implementación o ejecución de Git cuando corresponda. La etiqueta reconoce la dirección humana sin atribuirle una ejecución manual que no se haya realizado.

Los cambios que un agente origine de manera independiente conservarán su identificación como agente. Los registros de pruebas y revisión indican quién los ejecutó.
