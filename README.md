# DóndeQuedó

Aplicación universitaria de objetos perdidos y encontrados. Proyecto final DSaIA-242: IA generativa y multiagentes para acelerar el ciclo de desarrollo de software.

## Estado real — 5 de diciembre de 2026

Aplicación web local con catálogo, búsqueda y filtros, registro de reportes, reclamaciones privadas y panel del responsable para revisar y registrar devoluciones. Backend con SQLite y 25 pruebas automatizadas. Se revisaron las 16 guías del curso y se ejecutó una primera ronda real de cuatro agentes separados de análisis, desarrollo, revisión y QA. IA generativa y agentes dentro del producto, fotografías, MCP propio, correo e identidad real siguen pendientes. Los roles de demo son simulados; no equivalen a autenticación real.

## Ver la demo web

```sh
python3 -m campus_recupera.demo_server
```

Abre `http://127.0.0.1:8765/` para la página principal: hero, explicación, pasos, reportes recientes y preguntas frecuentes. Los tres perfiles comparten el estilo editorial de la portada. El catálogo y la aplicación están en `http://127.0.0.1:8765/app`. Los botones «Perdí algo» y «Encontré algo» abren el formulario con el tipo correcto. No necesitas configurar tokens para esta demo: usa el selector «Perfil de demo» para probar estudiante, persona que encuentra un objeto y personal responsable. Solo escucha en loopback y no debe publicarse este servidor.

Se crean seis reportes ficticios y una reclamación al arrancar por primera vez. Los cambios se conservan en `var/demo-web.sqlite3`, separado de la base de la API. Las ilustraciones representan categorías y no son fotografías. Puedes cambiar puerto con `CAMPUS_DEMO_PORT` y ruta de base con `CAMPUS_DEMO_DATABASE`.

Recorrido: abre un objeto encontrado, presenta una reclamación, cambia a personal responsable, aprueba y registra devolución. En el perfil estudiante se muestra el estado actualizado.

## Ejecutar

Requiere Python 3.11 o posterior y no instala dependencias externas. Desde esta carpeta:

```sh
python3 -m unittest discover -s tests -v
python3 -m campus_recupera.demo
```

Para iniciar la API de desarrollo, genera tres credenciales distintas en la sesión de terminal. No las publiques ni las incluyas en capturas:

```sh
export CAMPUS_STUDENT_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export CAMPUS_FINDER_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export CAMPUS_CUSTODIAN_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
python3 -m campus_recupera.server
```

La API escucha únicamente en `127.0.0.1:8765`. Estos tokens representan tres identidades de demostración; no sustituyen autenticación real ni permiten desplegar este servidor en producción. La base de datos se crea en `var/campus.sqlite3` y queda excluida de Git.

En otra terminal puedes consultar salud sin autenticación:

```sh
curl http://127.0.0.1:8765/health
```

Para crear un reporte, usa la terminal donde definiste las variables o configura el token correspondiente en tu cliente de API:

```sh
curl http://127.0.0.1:8765/api/reports \
  -H "Authorization: Bearer $CAMPUS_FINDER_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"kind":"found","title":"Botella azul","description":"Botella metálica con tapa negra","category":"Botellas","location":"Biblioteca","event_date":"2026-12-04"}'
```

## Documentación

- `docs/course/LABORATORIOS.md`: revisión completa y aplicación de conceptos de las 16 guías; no equivale a ejecutar las 16 prácticas.
- `docs/course/SOURCES.md`: catálogo de 16 fuentes y 112 páginas, con copias y hashes.
- `docs/agents/runs/2026-12-05/TRACEABILITY.md`: primera ronda multiagente real, criterios, cambios, revisión y QA.

- `docs/CONSIGNA.md`: requisitos leídos directamente en Teams y diferencia de fechas.
- `docs/specs/outcome.md`: problema, usuarios, outcome y métricas.
- `docs/specs/business-rules.md`: reglas y criterios de aceptación.
- `docs/specs/api.md`: endpoints implementados y uso de roles.
- `docs/specs/data-model.md`: entidades, restricciones y crecimiento previsto.
- `docs/specs/architecture.md`: estado actual y arquitectura objetivo.
- `docs/agents/ROLES.md`: roles, entregables y coordinación de agentes para DevSoft.
- `docs/agents/PRODUCT-AGENTS.md`: agentes propuestos dentro del producto.
- `docs/issues/BACKLOG.md`: issues locales con prioridad y estado.
- `docs/AI-DEVELOPMENT-LOG.md`: evidencia real de trabajo con IA.
- `docs/reviews/ITERACION-01.md`: autorrevisión y comprobaciones; no es una revisión independiente.
- `docs/CHANGELOG.md`: historial funcional.

## Alcance del MVP completo

Reportar objetos con fotografías, consultar y recibir coincidencias explicadas por IA, reclamar con evidencia privada y registrar la devolución mediante personal responsable. El usuario conserva la dirección del proyecto. El uso de agentes para construir software y el uso de agentes dentro del producto se documentan por separado.

## Entrega

Se prioriza el 14 de diciembre de 2026 a las 5:30 p. m., fecha mostrada en Teams. El PDF menciona el 16; confirmar la diferencia antes de asumir una extensión. Presentación el 14: máximo 4 minutos, hasta 5 diapositivas y demo. Revisar `docs/CONSIGNA.md`.
