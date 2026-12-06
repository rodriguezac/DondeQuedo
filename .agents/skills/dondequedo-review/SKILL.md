---
name: dondequedo-review
description: Revisa cambios de DóndeQuedó con evidencia de permisos, privacidad y transacciones; distingue pruebas automatizadas de evaluación real de coincidencias. Úsala al revisar este proyecto o preparar su evidencia técnica.
---

Revisa el cambio solicitado en la copia de DóndeQuedó indicada por la persona. Respeta el alcance; no publiques, envíes correo ni cambies cuentas del usuario para demostrar un hallazgo.

Lee el diff y las reglas relacionadas en [contratos del proyecto](references/contracts.md). Recorre desde la entrada HTTP hasta la transacción y su efecto observable. Comprueba el actor que decide el permiso, no solo la visibilidad del botón.

Para validar, usa `scripts/verify_project.py --project RUTA` con la `.venv` existente. Ejecuta pruebas adicionales solo si el cambio o un hallazgo lo justifican. Las pruebas usan bases temporales; no uses `var/app.sqlite3` como fixture. Un error de infraestructura es una limitación, no una prueba aprobada.

Al revisar IA, consulta el manifiesto y el JSON de evaluación existente. No confundas respuestas LLM simuladas con inferencia real ni cambies expectativas para aprobar una corrida. Si piden una nueva evaluación, usa el comando documentado por `python -m campus_recupera.evaluation --help`, con un archivo de evidencia nuevo y Ollama local disponible. El caso ambiguo puede sugerir similitud media; nunca lo describas como prueba de propiedad.

Entrega solo hallazgos reproducibles: consecuencia, disparador, archivo/línea y comprobación. Distingue revisión de código, pruebas ejecutadas, inferencia observada y aceptación humana. Si no encuentras defectos, indica qué validaste y sus límites. Registra contribuciones y decisiones en el AI Development Log cuando la tarea incluya actualizar la evidencia del proyecto.
