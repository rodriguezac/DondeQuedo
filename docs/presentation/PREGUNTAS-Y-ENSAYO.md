# Preparación de defensa y ensayo

La guía del profesor asigna 60 % a presentación y respuestas. Uso este material para estudiar y ensayar; todavía no registra mi exposición ni garantiza una nota. Respondo con mis palabras y compruebo en pantalla la evidencia.

## Ensayo de cuatro minutos

- **0:00–0:25:** problema, usuario y resultado esperado.
- **0:25–0:55:** recorrido reportar, comparar, reclamar y devolver.
- **0:55–1:40:** arquitectura original/final, MCP y nube actual.
- **1:40–2:15:** mi dirección, roles de agentes, cuatro entregables y AI Development Log.
- **2:15–3:40:** demo con coincidencia ya preparada, revisión humana, vínculo y devolución.
- **3:40–4:00:** margen para cambios de ventana o una transición lenta. No llenes ese margen con otra lámina.

Haz al menos un ensayo completo con cronómetro. Si excede cuatro minutos, reduce explicación repetida antes de recortar la demostración esencial. Preabre la sesión de estudiante, la de responsable y los enlaces del repositorio. Compruebo la conexión a la aplicación pública y mi respaldo local y no dependas de regenerar IA durante la exposición.

## Preguntas que debes poder responder

### ¿Qué problema resuelve y para quién?

Centraliza reportes dispersos de objetos perdidos/encontrados para la comunidad universitaria y permite seguir una reclamación hasta una devolución registrada. Es un prototipo; todavía no se ha medido reducción de tiempo en un piloto real.

### ¿Cuál fue tu aporte como directora?

Elegí el tema y el nombre, definí requisitos y prioridades, aporté referencias visuales, pedí roles separados y di feedback sobre las versiones. Delegué implementación y comprobaciones a los agentes. El AI Development Log distingue mis solicitudes de las decisiones técnicas de los agentes.

### ¿Dónde están los multiagentes?

En el proceso DevSoft trabajaron análisis, desarrollo, revisión y QA con tareas e informes separados. En el producto hay otros dos roles: extraer atributos y comparar objetos. Su secuencia está fijada por código; no es un agente autónomo que decide libremente herramientas y acciones.

### ¿Cómo aceleró el ciclo sin sacrificar calidad?

Delegué tareas delimitadas, permití trabajo independiente por rol y utilicé pruebas y revisión antes de integrar. Como ejemplo, revisión detectó un problema de límites de intentos detrás del proxy y se corrigió con regresiones. Los informes y Git muestran esos traspasos. No medimos una línea base humana comparable, así que no afirmo un porcentaje de aceleración.

### ¿Qué hace MCP exactamente?

Un proceso stdio con SDK MCP oficial ofrece dos herramientas de solo lectura: buscar candidatos y consultar su detalle autorizado. Backend fija actor y reporte fuente. MCP limita el acceso al contexto; no es el modelo y no aprueba reclamaciones.

### ¿Por qué Gemini en nube y Ollama local?

Uso Gemini en la demo pública para que funcione sin mi Mac encendida, limitado a objetos ficticios verificados por hash. Conservo Ollama/Gemma como alternativa local; consume memoria y depende del equipo. No envío fotografías reales a Gemini gratuito ni evidencia privada de propiedad a ningún modelo.

### ¿Cómo sabemos que la IA funciona?

Conservo ejecuciones reales con MCP y seis pares sintéticos congelados. La reevaluación cumple 6/6 tanto en Gemini como en Ollama tras restringir IDs y descartar conflictos explícitos. Conservo también las corridas anteriores y sus fallos; no cambié los esperados para aprobar. Las unitarias simulan el modelo y no sustituyen esa evaluación.

### ¿Por qué no digo 100 % de precisión?

Seis de seis es cumplimiento en un corpus técnico pequeño, con positivos, negativos y un caso ambiguo; no es una estimación representativa de precisión. Explico el tamaño, el tipo de datos y los controles añadidos tras E02/E03. Necesito un piloto y más fotografías naturales para medir calidad en uso real.

### ¿Qué pasa si alguien intenta engañar a la IA o reclamar algo ajeno?

Las descripciones son datos no confiables. El modelo solo recibe herramientas de lectura; el código rechaza salidas inválidas. La evidencia privada y los permisos se comprueban fuera del modelo. El personal verifica propiedad antes de entregar. Estos controles no garantizan inmunidad a todas las inyecciones ni sustituyen comprobar físicamente la propiedad.

### ¿Qué validaciones demuestran calidad?

Hay pruebas de permisos, sesiones, fotografías, concurrencia, rollback, MCP, notificaciones y despliegue. GitHub Actions las ejecuta y construye/comprueba Docker. La revisión de accesibilidad documenta teclado, foco, responsive y axe. Cero infracciones automáticas en ciertos estados no equivale a certificación universal.

### ¿Qué cambió de la arquitectura original?

Concreté el backend Python en Railway, PostgreSQL y Storage privado en Supabase, Gemini para objetos ficticios y Brevo por HTTPS. La comparación usa dos roles y MCP de lectura. Conservo SQLite/Ollama para local. Los diagramas completos original/final están en el repositorio.

### ¿Quién decide la entrega y cómo evitan duplicar recuperaciones?

Personal responsable con rol validado en el servidor. Vincula una pérdida del reclamante aprobado con el hallazgo. Al devolver, ambos reportes se cierran junto con vínculo, auditoría y avisos en una transacción. El indicador cuenta una recuperación por par; las entregas sin pérdida vinculada se muestran aparte.

### ¿Por qué Google/Microsoft están deshabilitados?

Dejé OIDC implementado y probado con intercambio simulado, pero sin activación ni pruebas reales con esos proveedores. Oculté las opciones inactivas y uso correo/contraseña. Brevo sí está activo en Railway: distingo aceptación HTTP 201, entrega y recepción comprobada en su evidencia, sin mostrar direcciones ni claves.

### ¿Está desplegado en internet?

Sí: https://dondequedo-production.up.railway.app/ funciona sin mi Mac encendida. Uso Railway Free, Supabase privado y HTTPS. El plan gratuito puede dormir y detenerse si agota crédito. No prometo disponibilidad permanente. Las actualizaciones requieren comprobar la nueva versión en Railway porque no hay autodeploy activo.

### ¿Qué conceptos de los laboratorios usaste y cuáles omitiste?

Specs, contexto, feedback, roles, pruebas, IA local, MCP, skill propia, salidas estructuradas, controles de permisos, Git/PR y CI. El mapa de los 16 laboratorios distingue concepto aplicado y herramienta literal. No uso RAG con embeddings, un bucle autónomo de agente cloud ni n8n; la recuperación actual es MCP/SQL y el flujo lo coordina Python.

### ¿Qué mejorarías después?

Ampliaría evaluación con fotografías naturales y casos adversariales, dominio institucional autenticado para correo, recuperación semántica si la escala lo requiere y un piloto con usuarios para medir recuperación y usabilidad. E02/E03 quedaron controlados en el corpus congelado; eso no garantiza ausencia de otros errores. Priorizaría según evidencia del piloto, en lugar de prometer resultados aún no medidos.

## Controles de entrega y exposición

- Confirmar que tema, outcome y arquitectura original fueron enviados previamente al profesor.
- Exportar las cinco láminas desde el visor a PowerPoint si lo necesitas para exponer y comprobarlas en el equipo de presentación.
- Verificar acceso al repositorio y que los enlaces abran sin depender de una sesión privada.
- Abrir la demo de presentación según README de esta carpeta y revisar sus cuentas ficticias sin mostrar contraseñas en el proyector.
- Confirmar la fecha efectiva en Teams: el PDF indica exposición 14 de diciembre y entrega 16 a las 5:30 p. m.; la consulta histórica de Teams mostró plazo más temprano.
- Realizar la entrega y comprobar el acuse en Teams. No hay una entrega efectuada por los agentes.
- Llegar puntual al salón 3-418 y permanecer durante todas las exposiciones, como indica la guía.
