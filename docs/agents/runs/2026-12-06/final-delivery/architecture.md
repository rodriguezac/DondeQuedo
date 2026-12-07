# Entrega de arquitectura final

- Fecha: 6 de diciembre de 2026.
- Rol: `/root/revision`, elaboración y comprobación del diagrama de arquitectura.
- Alcance: artefactos gráficos y guía; no implementación de funciones, aprobación humana o certificación de producción.

## Resultado

Se produjeron `docs/specs/architecture-final.drawio`, `architecture-final.svg`, `architecture-final.png` y `architecture-final-guide.md`. El diagrama editable contiene formas, textos y conectores vectoriales; no es una imagen pegada dentro de draw.io. Se conserva el diagrama original.

La vista muestra navegador HTML/CSS/JS, API y cuentas, gestión universitaria, persistencia, fotos privadas, dos roles de IA, MCP stdio de solo lectura y Ollama local con gemma3:4b. Se separan OIDC/SMTP externos preparados sin activar, los cuatro roles DevSoft fuera del producto y la autorización humana para devolver objetos. La guía precisa que la evidencia privada de reclamaciones queda fuera del modelo y del MCP.

Fuentes consultadas: versión en `pyproject.toml`; `app_server.py`, `auth.py`, `oauth.py`, `mailer.py`, `service.py`, `media.py`, `matching.py`, `mcp_server.py`; interfaz web y documentación de arquitectura/modelo existente. La guía diferencia la agrupación lógica de una topología de despliegue.

## Verificación realizada

- SVG y draw.io generados con XML vectorial nativo; ambos se analizaron como XML.
- PNG exportado mediante Sharp/libvips a **3600 × 2250**; SVG base **2400 × 1500**, relación **8:5**.
- Inspección visual de una previsualización de 1600 × 1000: textos legibles, sin recortes ni cruces sobre las etiquetas; colores blanco/negro, azul #244cf0, naranja #ff6c25 y lima #e7f64c con acento serif itálico.
- Se verificaron identificadores únicos y referencias válidas de los conectores en draw.io. No se abrió el editor diagrams.net; no se afirma una prueba interactiva de edición.
- No se usó navegador ni se modificaron código, bases de datos, README o registros de aplicación. No se configuraron servicios externos ni se enviaron correos. No se hicieron commits.

La representación documenta el estado local observado y las integraciones preparadas; no convierte esas integraciones en validación externa o despliegue público.
