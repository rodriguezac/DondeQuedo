# Lectura de guías: laboratorios 3, 4 y 5

**Agente:** `/root/analisis`. **Fecha del usuario:** 5 de diciembre de 2026.  
**Fuentes leídas completas:** `lab03-text.txt` (páginas 1–7), `lab04-text.txt` (páginas 1–6) y `lab05-text.txt` (páginas 1–6), proporcionadas por el coordinador. Las referencias de páginas corresponden a los marcadores de los textos extraídos, no a inferencias sobre imágenes no transcritas.

**Alcance y límites:** solo análisis y este archivo. No se abre una sesión de Cursor/Windsurf, Bolt/Lovable/Replit u Ollama, no se instala software, no se interrumpe la conexión de red y no se ejecutan los ejercicios. Las instrucciones de las guías se leen como fuentes del curso, no como autorización de acciones nuevas sobre el equipo o servicios.

Para establecer aplicación se contrasta con el repositorio local ya inspeccionado y los registros de desarrollo: aplicación HTML/CSS/JavaScript, backend Python/SQLite, tests, Git y evidencias en `docs/AI-DEVELOPMENT-LOG.md` y `docs/agents/runs/2026-12-05/`. **Aplicado** indica evidencia concreta de un concepto; **parcial** es parte del patrón sin la modalidad completa; **propuesto** requiere actividad futura. No se equipara usar una herramienta parecida con haber ejecutado el laboratorio literal.

## Laboratorio 3 — editor con IA y refactor multiarchivo controlado

**Título visible:** «Tópicos Especiales II — Laboratorio # 3 — Prof. Regis Rivera».  
**Objetivo observado:** usar IA integrada en el editor con contexto del proyecto para modificar varios archivos, manteniendo revisión humana de los cambios y ejecución manual de pruebas (p. 1).

### Conceptos y páginas de evidencia

- Editor con IA y contexto del proyecto; ruta principal Cursor y alternativa Windsurf. La guía pide no resolverlo mediante chat web externo, no aceptar cambios automáticamente, no delegar commits y ejecutar las pruebas manualmente (p. 1).
- Proyecto completo con responsabilidades de lógica, menú/presentación y pruebas; línea base de pruebas guardada antes de pedir el refactor (p. 2–3).
- Análisis de solo lectura antes de cambiar archivos, comprobando que la IA refiere archivos reales; plan anterior a implementación que separa responsabilidades sin cambiar comportamiento observable (p. 3–4).
- Cambio multiarchivo limitado, conservación de interfaces justificadas y revisión del diff archivo por archivo. Las pruebas no se deben debilitar para hacerlas pasar (p. 4).
- Aceptación/rechazo selectivo de cambios y registro de un cambio descartado; diagnóstico de un error con contexto del editor y corrección mínima basada en evidencia (p. 5).
- Segunda mejora pequeña que reutiliza validaciones existentes, revisión de sobreingeniería, dependencias, capas o interfaces innecesarias y pruebas orientadas a comportamiento (p. 5–6).
- Prueba manual de regresión, revisión final como segunda opinión y distinción autocompletado/chat web/editor con IA; cierre con programa ejecutable, pruebas verdes y sin código temporal antes de commit propio del estudiante (p. 6).

### Entregables relevantes

Proyecto final con archivos del refactor, pruebas antes/después, diff multiarchivo, cambio aceptado y rechazado con justificación, plan propuesto por IA con evaluación del estudiante y respuestas de reflexión en PDF (p. 7).

### Aplicación a DóndeQuedó y estado

**Parcial en el patrón:** se ha trabajado con contexto del repositorio y cambios coordinados en frontend, backend, documentación y pruebas. Las funciones de dominio se separan de presentación web (`service.py` frente a `web/`), existen validaciones reutilizadas y hay historial de pruebas/diffs. La ronda actual produce análisis, desarrollo, revisión y QA separados con evidencia verificable, lo que refuerza el control del alcance y las regresiones.

**No demostrado como la modalidad específica del laboratorio:** no se observó en esta actuación una sesión de Cursor/Windsurf con revisión selectiva por bloques ni una prueba ejecutada personalmente por la estudiante desde su terminal. La validación por un agente QA independiente es evidencia técnica útil, pero no debe llamarse «ejecución manual del alumno». Los commits previos identificados como agente tampoco se presentan como commits manuales de la estudiante.

**Aplicación concreta propuesta:** conservar un diff de una mejora multiarchivo pequeña, mostrar responsabilidad de cada archivo, relacionar las pruebas de comportamiento y documentar una revisión/decisión real de la estudiante cuando ocurra. Si se desea demostrar el recorrido del editor, hacerlo como sesión identificada con instrucciones de solo lectura → plan → cambio acotado → diff → prueba, sin inventar un rechazo para completar un registro.

No deben crearse capas de validación/presentación adicionales solo para imitar los nombres del ejemplo de tareas. El criterio transferible es separar responsabilidades cuando el cambio lo requiere y preservar comportamiento; el proyecto de objetos perdidos tiene reglas y arquitectura propias.

## Laboratorio 4 — Web Builder, iteración visual y regresión

**Título visible:** «Tópicos Especiales II — Laboratorio # 4 — Prof. Regis Rivera».  
**Objetivo observado:** describir una web en lenguaje natural, permitir su generación dentro de un Web Builder, probar la vista previa, refinar por iteraciones y revisar antes de publicar o exportar (p. 1).

### Conceptos y páginas de evidencia

- La ruta principal de la guía es **Bolt.new**; Lovable y Replit Agent se citan como alternativas si hay restricciones. Se evalúan funciones equivalentes y trabajo principalmente dentro del Web Builder, aislando esta modalidad de chat web y editor local con agente (p. 1).
- Problema en una frase y prompt con objetivo, usuario, funciones, reglas y presentación; primera versión funcional sin ampliar alcance, conservada como línea base visual (p. 2).
- Prueba como usuario: crear/editar/eliminar, validación de título, persistencia tras recarga, búsqueda y combinación de filtros en el ejercicio de tareas (p. 3).
- Lista breve de observaciones, refinamiento funcional concreto sin cambiar modelo/filtros/formulario, y repetición de funciones existentes como regresión (p. 4).
- Cambio de UX separado de lógica, comprobación de escritorio y móvil, controles legibles/no superpuestos y reporte de un caso límite describiendo comportamiento observado antes de imponer solución técnica (p. 4).
- Inspección de código generado e identificación de archivo de entrada, componentes y lugar de almacenamiento; conectar una función visible con el código que la implementa (p. 5).
- Verificación sistemática e historial de iteraciones; identificar mejora inmediata, corrección y decisión del estudiante (p. 5–6).
- Publicación o enlace de preview es **opcional** según plataforma/perfil; solo datos ficticios y sin secretos. El reto adicional exige especificar, probar y justificar una mejora, y la evidencia debe mostrar proceso además del producto (p. 6).

### Entregables relevantes

Primera versión, prompt inicial y al menos tres refinamientos, lista de pruebas con resultados, identificación de tres archivos/componentes, versión final, reto adicional y enlace solo si se publicó (p. 6).

### Aplicación a DóndeQuedó y estado

**Aplicados como conceptos de iteración UX:** existe una demo web con catálogo, formularios, búsqueda/filtros y persistencia SQLite. Los registros 002, 004 y 005 del AI Development Log documentan recorrido de reclamación/devolución, refinamiento de portada y uniformidad visual de perfiles. Los pedidos de la estudiante sobre nombre, portada e identidad compartida son decisiones humanas observadas. Hay capturas y revisiones de anchos móvil/escritorio; no se deben inventar visitas o métricas de usuarios.

**Parcial, sin afirmar ejecución literal de Web Builder:** el proyecto se construyó mediante edición de archivos y terminal del agente en este entorno, usando el flujo local de la skill Sites. No se observó un proyecto generado dentro de Bolt, Lovable o Replit Agent. Tener una página HTML y preview local no demuestra por sí mismo la modalidad del Lab 4; tampoco el nombre Sites hace equivalentes todos los pasos de aquella plataforma.

**Correspondencia concreta:** la entrada informativa está en `web/home.html`; el catálogo/formularios en `web/index.html`; las interacciones en `web/app.js`; los reportes recientes de portada en `web/home.js`; la persistencia real está en el servicio SQLite, **no** en localStorage. La adaptación debe explicar esa diferencia en lugar de atribuirle el mecanismo de almacenamiento del ejemplo.

**Propuesto para cerrar la evidencia del patrón:** ordenar las capturas inicial/final y las instrucciones reales de refinamiento, vincular funciones a archivos y registrar resultados de regresión tras cada cambio material. Si se necesita cobertura de una plataforma concreta, crear una práctica identificada en ella, respetando alcance y acceso autorizado; no marcarla ejecutada retrospectivamente. El laboratorio no convierte publicar la demo en Internet en una obligación.

Las funciones de editar/eliminar tareas, Kanban y almacenamiento local son requisitos del ejercicio de estudio, no nuevos requisitos automáticos del producto universitario de objetos perdidos.

## Laboratorio 5 — inferencia Local + Privado y prueba offline

**Título visible:** «Tópicos Especiales II — Laboratorio # 5 — Prof. Regis Rivera».  
**Objetivo observado:** descargar y ejecutar un modelo abierto en el equipo para analizar/mejorar código sin enviarlo a una IA cloud, y comprobar que sigue generando después de desconectar Internet (p. 1).

### Conceptos y páginas de evidencia

- Inferencia local frente a cloud; opciones Ollama y LM Studio, recursos de hardware y tamaño de modelo. La descarga inicial requiere red; la inferencia posterior puede no requerirla (p. 1–2).
- Verificar gestor y lista de modelos instalados, registrar el nombre exacto e iniciar una conversación local en terminal (p. 2).
- Selección consciente del código que se entrega al modelo; revisión de casos límite antes de copiar correcciones, generación de unittest y pruebas del estado previo (p. 3).
- Corrección mínima conservando interfaces, retroalimentación con error necesario, prueba explícita sin conexión y evitar variantes cloud durante esa comprobación (p. 4).
- Integración HTTP con el servicio local del modelo desde Python, sin clave externa en el ejemplo, y control del contenido del prompt al leer un archivo (p. 4–5).
- Datos ficticios para privacidad, comparación de tiempos/calidad de respuestas cortas y con código, reto adicional hecho sin IA cloud; no asumir que «local» elimina todos los riesgos de privacidad (p. 5–6).

### Entregables relevantes

Lista del modelo instalado, prompt/respuesta de revisión, código antes/después, pruebas y salida, evidencia de consulta sin Internet o de demostración docente, cliente a `http://localhost:11434` y comparación de velocidad/calidad/privacidad con una herramienta cloud (p. 6).

### Aplicación a DóndeQuedó y estado

**No observado como integración Local + Privado de IA:** el backend Python, SQLite y la demo en `127.0.0.1:8765` se ejecutan localmente, pero eso no significa que exista un modelo local ni que la generación del agente de desarrollo ocurra offline. No se observó en el proyecto un cliente Ollama/LM Studio, inventario de modelo descargado, llamada al servicio de inferencia o prueba de generación tras desconexión.

**Distinción técnica esencial:** `localhost` es la dirección del equipo, no una garantía de qué servicio o procesamiento hay detrás. El puerto 8765 actual sirve la aplicación web. El puerto 11434 de la guía corresponde al servicio de inferencia Ollama del ejemplo; no son la misma integración y no debe atribuirse una a la otra.

**Propuesto según decisión de arquitectura:** evaluar una ruta local para embeddings y generación/comparación de reportes si el hardware lo permite, dando al modelo solo atributos necesarios y excluyendo evidencia privada/contactos. Una arquitectura local podría reducir transmisión externa, pero requiere igualmente permisos, registros sin secretos y controles de entrada/salida. El modelo/proveedor todavía debe seleccionarse y probarse; esta lectura no autoriza descargas ni cambios de red.

**Evidencia futura necesaria:** nombre/versión del modelo realmente instalado, consulta de inferencia real, llamada Python al servicio local, resultado del modelo con una entrada ficticia y demostración verificable offline. Registrar latencias medidas y errores observados, sin estimar ahorros ni calidad por el tamaño de modelo. Si no se puede realizar una prueba de desconexión, registrar ese límite o aportar evidencia docente real si existe; no afirmar «offline» por ausencia de dependencias Python.

## Conclusión para el mapa de conceptos

- **Lab 3:** contexto de proyecto, diff multiarchivo y regresión aplicables; sesión de editor y decisiones manuales de la estudiante deben evidenciarse por separado.
- **Lab 4:** diseño iterativo, prueba de usuario y responsive sí encuentran correspondencia en el trabajo realizado; una web local no prueba haber usado Bolt/Lovable/Replit. Publicación opcional en esta guía.
- **Lab 5:** ejecutar la aplicación local no prueba inferencia de IA local ni privacidad offline. Ollama/LM Studio e integración de modelo siguen sin ejecución observada en el producto.

Este documento no asigna contenido a los laboratorios 1 y 2 ni declara completas las prácticas por analogía. No modifica los informes anteriores.
