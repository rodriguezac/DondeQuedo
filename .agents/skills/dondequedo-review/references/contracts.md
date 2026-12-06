# Contratos que afectan la revisión

- Aplicación principal: `campus_recupera/app_server.py`, loopback 8765, `var/app.sqlite3`. `demo_server.py`/`demo_web` es una demostración separada en 8767; no prueba identidad ni inferencia.
- El rol real sale de la cuenta. Student/finder son preferencias. No elevar por cuerpo, cabecera, identidad OAuth o dominio de correo; personal se provisiona por administración.
- Fotos del reporte: visibles a la comunidad autenticada, subidas por dueño/personal, fuera del directorio web, sin metadatos heredados. Evidencia de reclamación: solo reclamante/personal, excluida de MCP y modelo.
- Correo: tokens aleatorios hasheados, propósito/TTL/un solo uso; GET no consume. Restablecer revoca sesiones y tokens. Buzón local de pruebas no equivale a entrega externa o verificación institucional. No copiar enlaces secretos a evidencias.
- OAuth: code flow, PKCE, state ligado al navegador, nonce, firma/issuer/audience/expiración verificados. No fusionar cuentas por coincidencia de email; probar identidades proveedor+issuer+subject. Credenciales configuradas no equivalen a prueba real de login externo.
- Vinculación: personal, pérdida/hallazgo abiertos, reclamación aprobada cuyo autor es dueño de la pérdida. Una devolución vinculada cierra ambos, audita y notifica en una transacción. Un fallo revierte todo; dos solicitudes no pueden consumir el mismo reporte.
- Avisos: destinatario servidor, lectura aislada, evento idempotente; sin evidencia privada en texto ni URLs arbitrarias.
- Métricas: distinguir pares recuperados, entregas sin pérdida vinculada y tasa sobre pérdidas registradas. Sin denominador, mostrar ausencia de datos; no fabricar éxito del piloto.
- MCP: proceso stdio real, actor/fuente fijados por backend, SQLite solo lectura, dos herramientas de consulta. IA: dos roles en pipeline fijo; sin permisos para aprobar o entregar. Validar esquemas e IDs fuera del modelo.

Fuentes del contrato: `docs/specs/`, `docs/agents/PRODUCT-AGENTS.md`, pruebas y evidencia de la corrida concreta. Si cambian, informa la discrepancia y revisa la intención antes de tratar este resumen como una regla nueva.
