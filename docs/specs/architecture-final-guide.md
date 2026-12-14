# Arquitectura final de DóndeQuedó

Vista revisada el **14 de diciembre de 2026**: arquitectura en nube **preparada en código**, con PostgreSQL real probado localmente y APIs externas simuladas. Supabase ya conserva la migración real y se verificó extracción multimodal con Gemini sobre un objeto ficticio. Publicación Render y Brevo pendientes. No se afirma un despliegue ya realizado.

## Archivos

- `architecture-final.drawio`: fuente editable en diagrams.net, con objetos y conectores independientes.
- `architecture-final.svg`: vector 2400 × 1500.
- `architecture-final.png`: imagen 2400 × 1500 para documentos/presentación.
- El diagrama original se conserva como antecedente. SQLite/Ollama siguen disponibles para la versión local, representada en Git antes de esta revisión.

## Lectura

El recuadro representa componentes lógicos del sistema; no significa que Supabase esté dentro del contenedor de Render. Render ejecuta interfaz/API/pipeline/MCP. Supabase aloja PostgreSQL y Storage privado; Gemini realiza inferencia multimodal por HTTPS solo con ejemplos ficticios. OIDC y Brevo necesitan credenciales. Supabase y extracción Gemini ya se verificaron; Render sigue pendiente; las líneas describen rutas implementadas en código, no disponibilidad observada.

Las fotos requieren sesión para lectura, permiso para subida y autorización explícita para adjuntarlas a la IA externa. La evidencia privada de reclamación no forma parte del contexto del modelo. MCP usa actor/fuente fijados por backend y transacciones READ ONLY; no expone correos ni pruebas privadas ni herramientas para devolver objetos. Los roles analista/comparador tienen orden fijo y salida validada; no deciden propiedad. El responsable verifica y registra la entrega.

Los agentes DevSoft de la franja inferior pertenecen al proceso de construcción del software y no son agentes autónomos de la aplicación. La dirección humana y sus aportes se registran en AI Development Log.

## Referencias

La guía de operación y límites está en `../../deploy/RENDER-SUPABASE.md`. Las pruebas nuevas están en `../../tests/test_cloud.py`; no sustituyen probar los servicios reales con credenciales de la propietaria. La implementación local anterior y sus resultados de Ollama no se presentan como inferencia de Groq. El diagrama se actualizará a estado publicado solo después de comprobar URL, persistencia y búsqueda real.
