# Integración 0.4

Solicitud humana: evaluación, ciclo de correo, avisos, devolución vinculada, métricas y skill; después Google/Microsoft y política/confirmación/visibilidad de contraseña.

Desarrollo, análisis y QA entregaron código inicial antes de que un límite del entorno interrumpiera sus turnos. Root retomó el trabajo y no atribuye informes o aprobaciones que no se emitieron. Revisión completó posteriormente el informe independiente y la prueba real de la skill propia en `review.md`.

## Resultado verificable

94 pruebas únicas aprobadas por root y revisor. Dos casos ampliados se volvieron a comprobar tras corregir Unicode; no se suman. Sintaxis JS, diff y estructura de skill correctos. La prueba forward de la skill produjo revisión con un defecto Unicode reproducido y luego resuelto, y una limitación de calidad correctamente mantenida abierta.

Ollama/MCP reales: seis casos congelados antes de inferir. Baseline5/6 y v2 5/6; E02 sigue falso positivo. Ambas evidencias conservadas, incluyendo latencias, hashes y limitaciones. No son resultados simulados ni benchmark poblacional.

CUA: registro/confirmación/mostrar; correo local verificado; aprobación, vínculo, entrega y un par recuperado; avisos por destinatario y lectura; viewport390 sin overflow. Capturas: `password-controls.jpg`, `register-passwords.jpg`, `register-mobile.jpg`, `notifications-live.jpg`, `recovery-metrics.jpg` en docs/evidence. QA usa base/credenciales fuera del repositorio, sin datos personales reales.

Aplicación principal loopback8765 con base persistente `var/app.sqlite3`; modo correo local. SMTP y Google/Microsoft requieren configuración externa y prueba real posterior. No se simula su disponibilidad en UI. No se publicaron servicios, repositorios o mensajes.
