# Preparación de defensa y ensayo

La guía del profesor asigna 60 % a presentación y respuestas. Este material sirve para estudiar y ensayar; no registra una exposición ya realizada ni garantiza una nota. Ajusta las respuestas a tus palabras y comprueba en pantalla la evidencia que quieras mostrar.

## Ensayo de cuatro minutos

- **0:00–0:25:** problema, usuario y resultado esperado.
- **0:25–0:55:** recorrido reportar, comparar, reclamar y devolver.
- **0:55–1:40:** arquitectura original/final, MCP y modelo local.
- **1:40–2:15:** tu dirección, roles de agentes, cuatro entregables y AI Development Log.
- **2:15–3:40:** demo con coincidencia ya preparada, revisión humana, vínculo y devolución.
- **3:40–4:00:** margen para cambios de ventana o una transición lenta. No llenes ese margen con otra lámina.

Haz al menos un ensayo completo con cronómetro. Si excede cuatro minutos, reduce explicación repetida antes de recortar la demostración esencial. Preabre la sesión de estudiante, la de responsable y los enlaces del repositorio. Usa la misma computadora que llevará el modelo y no dependas de regenerar IA durante la exposición.

## Preguntas que debes poder responder

### ¿Qué problema resuelve y para quién?

Centraliza reportes dispersos de objetos perdidos/encontrados para la comunidad universitaria y permite seguir una reclamación hasta una devolución registrada. Es un prototipo; todavía no se ha medido reducción de tiempo en un piloto real.

### ¿Cuál fue tu aporte como directora?

Elegí el tema y el nombre, definí requisitos y prioridades, aporté referencias visuales, pedí roles separados y di feedback sobre las versiones. Delegué implementación y comprobaciones a los agentes. La participación humana y 24 referencias a commits están en `docs/PARTICIPACION-HUMANA.md`; el log distingue mis solicitudes de las decisiones técnicas de los agentes.

### ¿Dónde están los multiagentes?

En el proceso DevSoft trabajaron análisis, desarrollo, revisión y QA con tareas e informes separados. En el producto hay otros dos roles: extraer atributos y comparar objetos. Su secuencia está fijada por código; no es un agente autónomo que decide libremente herramientas y acciones.

### ¿Cómo aceleró el ciclo sin sacrificar calidad?

Delegué tareas delimitadas, permití trabajo independiente por rol y utilicé pruebas y revisión antes de integrar. Como ejemplo, revisión detectó un problema de límites de intentos detrás del proxy y se corrigió con regresiones. Los informes y Git muestran esos traspasos. No medimos una línea base humana comparable, así que no afirmo un porcentaje de aceleración.

### ¿Qué hace MCP exactamente?

Un proceso stdio con SDK MCP oficial ofrece dos herramientas de solo lectura: buscar candidatos y consultar su detalle autorizado. Backend fija actor y reporte fuente. MCP limita el acceso al contexto; no es el modelo y no aprueba reclamaciones.

### ¿Por qué Ollama y Gemma 3?

Permiten analizar texto y fotografías localmente sin necesitar una clave de un proveedor externo para esta demo. Implican consumo de memoria y latencia dependiente del equipo. Las imágenes de reportes se comparten dentro de la comunidad autenticada; la evidencia privada de propiedad no se envía al modelo.

### ¿Cómo sabemos que la IA funciona?

Hay ejecuciones reales registradas con MCP y modelo local. Se evaluaron seis pares sintéticos con expectativas previas y cinco cumplen; uno es un falso positivo. Las unitarias simulan el modelo para ser repetibles. Esas evidencias no establecen precisión poblacional ni demuestran rendimiento con fotografías naturales.

### ¿Por qué no dice 83 % de precisión?

Cinco de seis es cumplimiento de criterios en un corpus técnico muy pequeño, no una estimación representativa de precisión. El caso ambiguo y los negativos/positivos tienen criterios distintos. Expongo el tamaño, el tipo de datos y el fallo E02 para que se pueda evaluar el resultado correctamente.

### ¿Qué pasa si alguien intenta engañar a la IA o reclamar algo ajeno?

Las descripciones son datos no confiables. El modelo solo recibe herramientas de lectura; el código rechaza salidas inválidas. La evidencia privada y los permisos se comprueban fuera del modelo. El personal verifica propiedad antes de entregar. Estos controles no garantizan inmunidad a todas las inyecciones ni sustituyen comprobar físicamente la propiedad.

### ¿Qué validaciones demuestran calidad?

Hay pruebas de permisos, sesiones, fotografías, concurrencia, rollback, MCP, notificaciones y despliegue. GitHub Actions las ejecuta y construye/comprueba Docker. La revisión de accesibilidad documenta teclado, foco, responsive y axe. Cero infracciones automáticas en ciertos estados no equivale a certificación universal.

### ¿Qué cambió de la arquitectura original?

Se concretó el backend Python con SQLite, almacenamiento privado y ejecución local de Ollama. La comparación usa dos roles y MCP de solo lectura. Se añadieron cuentas, permisos, notificaciones y cierre vinculado. Explica la simplificación original de la lámina y ten disponibles los diagramas completos del repositorio.

### ¿Quién decide la entrega y cómo evitan duplicar recuperaciones?

Personal responsable con rol validado en el servidor. Vincula una pérdida del reclamante aprobado con el hallazgo. Al devolver, ambos reportes se cierran junto con vínculo, auditoría y avisos en una transacción. El indicador cuenta una recuperación por par; las entregas sin pérdida vinculada se muestran aparte.

### ¿Por qué Google/Microsoft están deshabilitados?

El flujo OIDC está implementado y probado con intercambio simulado, pero faltan aplicaciones/credenciales y pruebas reales con esos proveedores. La demo usa correo y contraseña; no se presenta el SSO como activo. El correo de desarrollo se guarda localmente y no acredita recepción externa.

### ¿Está desplegado en internet?

Hay ejecución local y Docker persistente. Existe perfil de producción ASGI/Caddy/HTTPS, pendiente de servidor y dominio. La guía permite trabajo local o nube. Puedo explicar cómo se publicaría, sin afirmar un despliegue público que no existe.

### ¿Qué conceptos de los laboratorios usaste y cuáles omitiste?

Specs, contexto, feedback, roles, pruebas, IA local, MCP, skill propia, salidas estructuradas, controles de permisos, Git/PR y CI. El mapa de los 16 laboratorios distingue concepto aplicado y herramienta literal. No usamos RAG con embeddings, agente cloud ni n8n; la recuperación actual es MCP/SQL y el flujo lo coordina Python.

### ¿Qué mejorarías después?

Evaluación con fotografías naturales y casos adversariales, resolución del falso positivo E02, recuperación semántica si la escala lo requiere, activación de proveedores/correo y piloto con usuarios para medir recuperación y usabilidad. Priorizaría según evidencia del piloto, en lugar de prometer resultados aún no medidos.

## Controles de entrega y exposición

- Confirmar que tema, outcome y arquitectura original fueron enviados previamente al profesor.
- Exportar las cinco láminas desde el visor a PowerPoint si lo necesitas para exponer y comprobarlas en el equipo de presentación.
- Verificar acceso al repositorio y que los enlaces abran sin depender de una sesión privada.
- Abrir la demo de presentación según README de esta carpeta y revisar sus cuentas ficticias sin mostrar contraseñas en el proyector.
- Confirmar la fecha efectiva en Teams: el PDF indica exposición 14 de diciembre y entrega 16 a las 5:30 p. m.; la consulta histórica de Teams mostró plazo más temprano.
- Realizar la entrega y comprobar el acuse en Teams. No hay una entrega efectuada por los agentes.
- Llegar puntual al salón 3-418 y permanecer durante todas las exposiciones, como indica la guía.
