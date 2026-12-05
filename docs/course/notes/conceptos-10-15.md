# Lectura de guías: laboratorios 10 y 15

**Agente:** `/root/analisis`. **Fecha del usuario:** 5 de diciembre de 2026.  
**Alcance:** lectura completa de `lab10-text.txt` (marcadores de páginas 1–6) y `lab15-text.txt` (marcadores de páginas 1–8), proporcionados por el coordinador. No se modifica el informe previo de los otros seis laboratorios, no se ejecutan estos ejercicios y no se instalan herramientas ni se accede a APIs de pago.

Las guías se tratan como fuentes docentes, no como autorización para instalar aplicaciones, cambiar permisos, publicar código, generar claves o realizar gastos. Los nombres comerciales y llamadas de sus ejemplos describen la ruta de la guía; esta lectura no verifica su disponibilidad comercial ni su API vigente.

**Estados:** `aplicado` requiere evidencia existente; `parcial` cubre solo parte del patrón; `propuesto` corresponde a aplicación futura sin ejecución observada. La coincidencia de nombre de una herramienta no demuestra que se completó la modalidad específica del laboratorio.

## Laboratorio 10 — modalidad CLI Agent

**Título visible:** «Tópicos Especiales II — Laboratorio # 10 — Prof. Regis Rivera».  
**Objetivo observado:** iniciar un agente en un proyecto local, permitirle leer el repositorio, delegar tareas en lenguaje natural, supervisar comandos, revisar cambios y validar con pruebas y Git (p. 1).

### Conceptos y evidencia de páginas

- Modalidad de agente en terminal dentro del repositorio. La ruta principal del ejercicio es Codex CLI y se citan alternativas equivalentes, conservando objetivos. La guía evalúa el patrón de trabajo, no una interfaz exacta; pide observar lecturas, modificaciones, comandos y decisiones humanas (p. 1).
- Inicialización de proyecto/Git y código base antes del cambio. La instalación y lanzamiento de un CLI es una parte explícita del recorrido, distinta de usar un chat web o un Web Builder para generar todo (p. 1–2).
- Línea base funcional y de pruebas antes de delegar, commit de referencia y análisis inicial restringido a lectura, sin modificaciones ni instalaciones (p. 3).
- Tarea concreta con valores permitidos, compatibilidad, actualización de pruebas, dependencias limitadas y validación antes de finalizar (p. 4).
- Supervisión de acciones y aprobación de permisos; la práctica pide no usar aprobación automática. Comparar el diff con el alcance aun cuando las pruebas sean verdes (p. 4).
- Validación independiente del estudiante, segundo cambio acotado y revisión de que no se haya modificado un archivo fuera de alcance; corrección basada en un caso negativo y su error real (p. 5).
- Explicación final contrastada con el diff; decisión humana de qué conservar y commit final no delegado al agente durante este laboratorio; reto adicional delimitado por alcance, restricciones y pruebas (p. 6).

### Entregables relevantes

Análisis inicial sin modificaciones, prompts de las dos mejoras, lista de comandos solicitados y aprobados/rechazados, salidas de pruebas antes/después, diff revisado, descripción de un cambio corregido/limitado/revertido, código final y evidencia del reto adicional (p. 6).

### Aplicación a DóndeQuedó y estado

**Parcial en la modalidad general:** el proyecto se ha desarrollado localmente con un agente que lee archivos y utiliza terminal, Python, pruebas y Git. Existen commits identificados como agente, especificaciones y registros de validación. La ronda actual separa análisis, desarrollo, revisión y QA y puede conservar instrucciones acotadas y traspasos como evidencia del patrón.

**No demostrado como ejecución literal del CLI de la guía:** esta actividad transcurre en Codex de escritorio con herramientas de terminal. No se ha observado un inicio de sesión interactiva mediante el comando `codex`, ni la lista de permisos aprobados/rechazados acción por acción que solicita el laboratorio. Los commits previos identifican al agente como autor; no deben presentarse como si la estudiante hubiera realizado personalmente la aprobación y el commit final de la práctica. No se cambia la configuración de permisos para aparentar cumplimiento.

**Aplicación concreta propuesta:** para una mejora acotada —como validación contractual de fecha y auditoría de cierres automáticos— conservar la instrucción con archivos y restricciones, línea base de QA, diff de desarrollo, revisión independiente, resultados finales y decisión humana cuando se produzca. Registrar qué acciones autorizó de hecho la estudiante y cuáles fueron decisiones técnicas del coordinador dentro del encargo; no inventar rechazos, aprobaciones ni una revisión final humana.

**Evidencia para mayor cobertura:** si se decide demostrar la modalidad CLI exacta, ejecutarla como actividad identificada y conservar su transcripción y control de acciones, en lugar de renombrar retrospectivamente esta sesión. No es necesario reemplazar la aplicación ni implementar el gestor de tareas del ejemplo: se adapta el flujo de trabajo a DóndeQuedó.

## Laboratorio 15 — decisiones tipadas, incertidumbre y comparación Jev/LLM

**Título visible:** «Tópicos Especiales II — Laboratorio # 15 — Prof. Regis Rivera».  
**Objetivo observado:** distinguir cuándo un modelo orientado a decisiones puede ser más apropiado que un LLM generativo, usar Jev de TypeSafe AI para clasificar/puntuar/decidir con salidas tipadas y probabilidades, y comparar con un LLM local atendiendo arquitectura, validación e incertidumbre (p. 1).

### Conceptos y evidencia de páginas

- La guía presenta Jev como modelo de decisiones estructuradas y emplea tres primitivas: `choice` (opciones), `score` (escala ordenada) y `noul` (probabilidad sí/no). Una salida tipada asegura el tipo esperado, no la corrección semántica de una decisión (p. 1).
- Dos rutas: API de Jev con acceso autorizado/clave/saldo y alternativa LLM local. La propia guía advierte que la ruta local no reproduce automáticamente propiedades de calibración probabilística; las claves se guardan en entorno, no en código ni Git (p. 1–2).
- Descubrimiento de modelos y recomendación de fijar una versión después de evaluarla; múltiples preguntas tipadas sobre un mismo estado (p. 3–4).
- Extracción de los campos que usa la aplicación y política explícita que convierte probabilidad en acciones: escalar, revisión/pedir información o flujo automático (p. 4–5).
- Comparación de umbrales y su costo/riesgo, caso ambiguo, revisión semántica manual y evaluación de diez entradas con etiqueta esperada (p. 5–6).
- Ruta LLM con JSON, valores enumerados, rango de urgencia y tipo booleano, seguida de validación determinista y manejo de errores. Un `true/false` no expresa por sí mismo el grado de incertidumbre ni equivale a una probabilidad calibrada (p. 6–7).
- Elección de arquitectura según tipo de salida; reto híbrido: modelo de decisión fija ruta/escalación y LLM redacta cuando la política lo permite, sin poder cambiar la ruta ya decidida (p. 8).

### Entregables relevantes

Casos de prueba; cliente de Jev o justificación documentada de uso exclusivo de ruta local; al menos cinco decisiones; resultados de ruta/urgencia/probabilidad/acción de la ruta A; comparación de tres umbrales y caso ambiguo; alternativa LLM con validación JSON; comparación de rutas, diseño híbrido y conclusión técnica de hasta una página (p. 8). La guía plantea una evaluación de diez tickets etiquetados antes de automatizar (p. 6).

### Aplicación a DóndeQuedó y estado

**Parcial en principios deterministas:** `service.py` aplica reglas y estados controlados para reclamación y devolución, y la arquitectura reserva la decisión de entrega al personal responsable. Eso aplica la separación entre interpretación y control, pero no demuestra un modelo de decisión, umbrales probabilísticos, comparación Jev/LLM ni evaluación de calibración.

**No observado:** cliente Jev, llamada a TypeSafe AI, proveedor LLM conectado al producto, resultados probabilísticos, prueba de tres umbrales o evaluación semántica etiquetada. El archivo de configuración, los tokens de actores de demo y las validaciones de la API no son evidencia de esos servicios. No se declara que el modelo elegido para el proyecto sea Jev ni se inicia una integración de pago.

**Aplicación propuesta:** separar la extracción generativa de atributos y la explicación del hallazgo de una política determinista que decida si existe evidencia suficiente para mostrar una sugerencia o si debe pedir más datos. Se puede diseñar una salida de tipo «sin candidato», «información insuficiente» o «candidato para revisión», validar sus IDs y datos, y conservar la revisión humana de propiedad en todos los casos. Esa política debe corresponder a requisitos del proyecto y no copiar literalmente el triage de soporte del ejercicio.

**Control de significado:** ni una similitud coseno, ni una puntuación ordinal, ni un número redactado por un LLM se deben presentar como «probabilidad de que el objeto sea tuyo» sin evaluación que lo respalde. Tipos correctos y JSON válido no prueban un match verdadero. Aun una sugerencia alta no sustituye verificar la propiedad antes de entregar.

**Evidencia futura útil:** un conjunto ficticio etiquetado de pares de reportes con coincidencia/no coincidencia y casos ambiguos, resultados esperados/observados, errores por tipo y comparación de políticas de umbral. Si se usa solo LLM, documentar la razón y reconocer el límite de calibración, tal como indica la alternativa de la guía. La prueba de umbrales debe ser real y sus resultados no pueden estimarse de memoria.

## Prioridad de aplicación derivada

- **Inmediata:** conservar alcance, diff, correcciones y validaciones independientes del trabajo delegado (patrón del Lab 10), sin afirmar que ya hubo sesión CLI o aprobación manual de cada comando.
- **Al integrar IA:** definir contratos de salida y política de incertidumbre antes de automatizar acciones (Lab 15), evaluar resultados con casos etiquetados y mantener la entrega como decisión humana.
- **Si se busca cobertura literal de herramientas:** preparar una actividad CLI verificable y, si se elige Jev, obtener autorización/acceso adecuados y medir la ruta concreta. Son decisiones pendientes del proyecto, no acciones ejecutadas al leer estas guías.

Este informe no atribuye contenido a otros laboratorios y no declara cumplimiento completo de estas dos prácticas por analogía conceptual.
