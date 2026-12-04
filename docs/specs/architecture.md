# Arquitectura — actual y objetivo

## Original

Se conserva el diagrama previo en `architecture-original.png` y `architecture-original.drawio`: web, backend, base de datos, imágenes privadas, agente generativo y servicios externos de identidad, IA y correo. Fue una propuesta, no una implementación desplegada.

## Implementación actual

Navegador → HTML/CSS/JS local → adaptador de demostración → API Python en loopback → servicio de dominio → SQLite. La API con tokens de desarrollo sigue disponible por separado.

Las identidades son tres actores de demostración con tokens en entorno. La API verifica permisos; el servicio aplica reglas y transacciones. El modelo de IA no está conectado. La interfaz web permite catálogo, filtros, registro, reclamación y revisión por responsable en `/app`. La página principal `/` explica el proyecto, presenta un hero y consulta reportes recientes para enlazar directamente con sus detalles. Esta primera iteración verifica el proceso de reclamación antes de integrar agentes.

## Objetivo del MVP

Web accesible → backend autenticado → base de datos y fotografías privadas. El backend coordina análisis generativo por agentes, accede al modelo multimodal desde servidor y utiliza herramientas MCP autorizadas para consultar candidatos. Las coincidencias se guardan con explicación y trazabilidad. Correo avisa cambios; el detalle y la reclamación se consultan en la aplicación.

El rol agregado «agente de IA» del diagrama original se descompondrá en analista de atributos, comparador de candidatos y redactor de explicación. Cada rol tendrá contexto y herramientas limitadas. Un coordinador comprobará el formato de salida y los identificadores; solo el backend autorizado guarda el resultado. Ningún agente de producto puede aprobar ni devolver objetos.

## Decisiones iniciales

- Python y SQLite para una primera capa de dominio pequeña, persistente y comprobable sin instalar paquetes.
- Monolito modular para el MVP; los roles no requieren microservicios.
- Proveedor de LLM y framework de interfaz pendientes de selección según laboratorios y recursos disponibles.
- MCP forma parte del alcance pendiente de integración real, no se da por cumplido al usar HTTP.
- Diagramas finales y modelo de despliegue se actualizarán tras escoger identidad, archivos y proveedor de IA.
