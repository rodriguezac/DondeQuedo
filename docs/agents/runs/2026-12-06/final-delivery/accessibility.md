# Aporte independiente: accesibilidad frontend

Fecha: 2026-12-06. Agente: `/root/desarrollo`. Alcance: `web/**`, prueba estructural y documentación de accesibilidad. Sin cambios de backend, contratos HTTP, datos demo ni commits. La integración de rutas estáticas la realiza el coordinador.

## Entradas y decisiones

Se leyó el estado actual de la versión 0.4 y los tres commits más recientes, sin retomar trabajo antiguo de autenticación. Se consultaron las fuentes oficiales WCAG 2.2/WAI-ARIA citadas en `docs/ACCESSIBILITY.md`. Hallazgos de código: diálogos sin nombre, etiquetas de contraseña que contenían dos controles, texto secundario/placeholder claro, foco perdido al sustituir contenidos y regiones vivas que anunciaban todo el historial de IA y avisos periódicamente.

Se añadieron utilidades compartidas de foco, errores, anuncios y contraste. Se conservan HTML/CSS/JS sin frameworks y la estética existente. Diálogos nativos mantienen la contención de teclado y Escape. El foco vuelve al origen o al título visible si el origen desapareció. Se evitaron anuncios repetidos al mantener idéntico estado y sustitución del botón enfocado en la lista de avisos.

Se fijó axe-core oficial 4.14.1 con licencia MPL-2.0 local. El coordinador autorizó un arnés de inspección opt-in `?a11y=1`, con JSON saneado y sin envío externo. Atajo Alt+Mayús+A para analizar diálogos modales sin romper su semántica. No se usan navegadores CLI/Playwright fuera de CUA.

## Validación ejecutada por este agente

- `npm view axe-core version`: 4.14.1.
- `npm pack axe-core@4.14.1 --pack-destination … --silent`: paquete oficial descargado; se copiaron exclusivamente motor y licencia al árbol web.
- `.venv/bin/python -m unittest discover -s tests -p test_accessibility.py -v`: **4 pruebas OK**, incluidas las cuatro plantillas y casos negativos del verificador. En la primera ejecución el verificador confundió nodos HTML iguales por comparación de diccionarios; se corrigió usando identidad de nodos y se repitió correctamente.
- `node --test tests/accessibility.test.cjs`: **4 pruebas OK** de foco al abrir/cerrar, origen retirado, transición modal y errores. DOM mínimo: no se atribuye a estas pruebas el comportamiento nativo de Tab/Escape.
- `node --check` para todos `web/*.js`: **OK**, repetido después de la última modificación.

## Evidencia pendiente de coordinación

El coordinador controla la sesión CUA. Primer reporte recibido: registro `/login?mode=register&a11y=1`, axe 4.14.1, cero infracciones y dos reglas incompletas. Su revisión manual detectó grupo de acceso externo con nombre sin rol y símbolos decorativos de requisitos; se corrigieron `role=group` y `aria-hidden` en HTML inicial. Se extendió la corrección a resumen de reportes, franja decorativa y contador, con regresión estructural para evitar nombres en `div`/`span` genéricos. Las auditorías restantes y el recorrido de teclado se registrarán con el JSON del coordinador. Este informe no atribuye resultados de navegador aún no recibidos, ni certifica conformidad WCAG completa. Actualizar esta sección con la evidencia final y cualquier corrección resultante.


## Auditoría real recibida y reproducibilidad de presentación

Se leyó `docs/evidence/accessibility-audit.json`: seis pantallas públicas (registro, login, recuperación, reset sin token, verificación sin token y portada), todas con **0 infracciones axe**. Registro y reset mantienen revisión manual de tres `.rule-mark` no textuales ya ocultos a tecnología de asistencia. Portada requiere revisión manual de `.collage-caption` (imagen impide resolver el fondo), `.collage-small-print` y `.hero-bottomline > a[href$="#que-es"]` (solapamiento). No se presentan estos casos como contraste automáticamente aprobado. El coordinador conserva la comprobación CUA de aplicación autenticada y modales.

El coordinador amplió el alcance de este agente para un preparador de demo aislada: `campus_recupera/presentation_demo.py`. Se usan AuthStore, MediaStore y Service reales; tres cuentas ficticias, pérdida/hallazgo de cuaderno rojo L9, dos fotos provenientes de la fixture y reclamación pendiente. Cada contraseña aleatoria independiente se guarda solo en un archivo nuevo 0600; nunca sale en stdout. Base 0600 y directorio de fotos 0700. La creación exclusiva rechaza cualquier destino existente y limpia únicamente recursos recién creados si la preparación falla. No envía correos ni arranca un servidor.

`--prepare-ai` es optativo y ejecuta MatchingService real en un proceso independiente con límite de 300 s; nunca fabrica coincidencias. Los estados y trazas del pipeline se guardan en sus tablas reales. `.venv/bin/python -m unittest discover -s tests -p test_presentation_demo.py -v`: **2 pruebas OK**, verificación de login real de tres perfiles, fotos, reclamación pendiente, secretos fuera de stdout, modos de archivo, default sin inferencia y colisión independiente de los tres destinos sin modificaciones. `py_compile` OK. No se repitió la suite completa mientras otro agente la revisaba.

Se ejecutó el preparador por defecto y creó `var/presentation.sqlite3`, `var/presentation-photos` y `var/presentation-access.txt`; los tres destinos están ignorados por Git. El coordinador autorizó después una búsqueda real única sobre la demo existente, sin regenerar datos: resultado se añadirá al finalizar.

## Cierre del coordinador

El coordinador completó la revisión CUA autenticada y los modales, corrigió los hallazgos reales y añadió dos pruebas de foco. Resultado final: 112 pruebas Python y 6 pruebas Node aprobadas. Los escaneos finales de portada y aplicación vuelven a registrar cero infracciones; el historial conserva fallos iniciales y reglas incompletas. Ver `docs/ACCESSIBILITY.md` para alcance y límites. La demo aislada completó una inferencia real y persistió una sugerencia; no se fabricaron resultados.
