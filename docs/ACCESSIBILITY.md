# Accesibilidad de DóndeQuedó

La interfaz conserva la identidad editorial (blanco, negro, cobalto, naranja y lima). Esta revisión usa WCAG 2.2 nivel AA como referencia; los cambios y las pruebas disponibles no constituyen una certificación universal de conformidad.

## Comportamiento disponible

- Enlaces para saltar el encabezado en inicio, acceso, recuperación y aplicación; estructura de encabezados y regiones en español.
- Navegación y filtros con estado accesible. Al cambiar de sección, el foco pasa a su título; no hay índices de tabulación positivos.
- Diálogos nativos con nombre, foco inicial en el título, cierre por Escape, recorrido modal de Tab/Mayús+Tab y retorno al elemento que los abrió. Si el origen desapareció al actualizar datos, se enfoca el título de la sección visible.
- Controles con etiquetas. Los botones para mostrar contraseña tienen su propia etiqueta, relación con el campo y estado pulsado; aceptamos pegado y gestores de contraseñas. Los requisitos indican cumplimiento con texto, además del color.
- Validación nativa y mensajes persistentes de error asociados al formulario; los errores de una solicitud reciben foco. Los campos inválidos incluyen `aria-invalid` y lo eliminan al corregirse.
- Recuento de resultados, búsquedas con IA y avisos mediante resúmenes `role=status`. El historial completo no se anuncia cada dos segundos. La actualización de avisos no sustituye el elemento que tiene el foco.
- Texto secundario y placeholders oscurecidos, bordes de controles y foco visibles; botones de contraseña/cierre y navegación con área de al menos 44 px de alto.
- Preferencia de movimiento reducido respetada, estilos de colores forzados y adaptación móvil sin cambiar los contratos HTTP.

## Ejecutar la inspección automatizada real

1. Iniciar el servidor local según README y abrir una cuenta de prueba.
2. Añadir `?a11y=1` a la ruta (si ya hay parámetros, usar `&a11y=1`). No usar datos personales reales en las pruebas.
3. Pulsar **Ejecutar auditoría de accesibilidad**. Con un diálogo abierto, usar **Alt+Mayús+A**.
4. Leer o guardar el JSON del elemento `#a11y-report`. Repetir después de abrir cada estado: registro, error de formulario, reporte, detalle, reclamación, vinculación y entrega; probar ambos perfiles y el personal responsable.

El motor es **axe-core 4.14.1**, distribuido localmente desde el paquete oficial `axe-core`, sin CDN ni transmisiones a terceros. Licencia MPL-2.0 incluida en `campus_recupera/web/a11y/LICENSE`. SHA-256 de `axe.min.js`: `29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c`.

El arnés se activa solo con el parámetro explícito. El informe conserva reglas, selectores, resúmenes técnicos, fecha y ruta; excluye HTML, valores de campos, query y fragmento de URL. Un `incomplete` requiere revisión humana; cero incidencias automáticas no equivale a cumplimiento completo. El propio panel de inspección queda fuera del análisis.

## Regresiones estructurales

```sh
.venv/bin/python -m unittest discover -s tests -p test_accessibility.py -v
node --test tests/accessibility.test.cjs
```

Estas pruebas verifican las cuatro plantillas HTML: etiquetas, relaciones ARIA válidas, nombres de diálogos, un único `main`, idioma, título, salto de contenido, alternativas de imagen, IDs únicos y ausencia de tabulación positiva. También comprueban que el verificador detecta etiquetas ambiguas, nombres en elementos genéricos y referencias rotas. Seis pruebas de comportamiento JavaScript verifican apertura, retorno de foco, origen retirado, transición entre modales y foco en errores mediante un DOM mínimo; el teclado nativo del navegador se comprueba por separado. No simulan estilos calculados ni sustituyen la inspección del navegador.

## Revisión manual necesaria

Recorrer con Tab y Mayús+Tab desde el salto de contenido, abrir/cerrar cada modal con teclado, comprobar foco al actualizar datos, utilizar el selector de archivos, mostrar/ocultar contraseña y corregir errores. Revisar zoom 200 %, reflujo equivalente a 320 CSS px, espaciado de texto, movimiento reducido y modos de alto contraste. La lectura con VoiceOver/NVDA, todas las combinaciones navegador/tecnología de asistencia, y estados con datos reales requieren revisión adicional; no se declaran verificados sin evidencia.

La primera evidencia CUA conservada contiene seis pantallas públicas con cero infracciones axe. Persisten casos `incomplete` no textuales y de solapamiento que requieren revisión manual; los estados autenticados y la navegación por teclado se documentan con la evidencia final del coordinador.

Los resultados concretos de la ronda se registran en `docs/agents/runs/2026-12-06/final-delivery/accessibility.md` y las evidencias de navegador se conservan separadas de información privada.

Referencias: [WCAG 2.2 — guía oficial](https://www.w3.org/WAI/WCAG22/quickref/), [patrón de diálogo modal WAI-ARIA](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/), [axe-core oficial](https://github.com/dequelabs/axe-core).

## Cierre de la revisión en navegador — 2026-12-06

CUA con axe local: registro, login, recuperación, reset sin token, verificación sin token, portada, reportes, coincidencias, reclamaciones, avisos, información, perfil responsable, métricas y panel; diálogos de reporte, detalle, reclamación, vinculación y entrega. Las últimas ejecuciones de estos estados registran **cero infracciones automáticas**. Se conserva el historial completo, incluidos los hallazgos iniciales, en `evidence/accessibility-audit.json`.

El coordinador corrigió nombres de tarjetas que no incluían su texto visible, región duplicada de banner, saltos de encabezado y envoltura de foco modal. CUA confirmó Tab del último control al primero, Mayús+Tab del primero al último, Escape con retorno al botón de origen y envío inválido con foco en el campo requerido. Se añadieron dos regresiones JS de envoltura de foco.

Persisten resultados `incomplete` de contraste en elementos decorativos/iconos y del nombre del botón × (etiquetado Cerrar). Se revisaron visualmente y se reforzaron fondos sólidos y texto oscuro; se conservan como revisión manual, sin convertirlos en aprobaciones automáticas. No se realizó una prueba formal con lector de pantalla ni una certificación de todas las combinaciones de zoom y asistencia.

**Reflujo comprobado:** portada y aplicación autenticada inspeccionadas a 320×800 CSS px. Se corrigió el tamaño mínimo del título y el ancho de la cuadrícula para evitar recorte del título/etiqueta. Aplicación: scrollWidth 320; portada: 321 por redondeo/decoración, sin texto relevante fuera del viewport. Ambos escaneos finales registran cero infracciones y mantienen las reglas incompletas de contraste. Viewport restablecido.

## Navegación compartida — 2026-12-13

Portada, acceso/registro, recuperación, restablecimiento, verificación y aplicación usan `navigation.js` y `navigation.css`. El encabezado se oculta durante el desplazamiento y reaparece tras 400ms de pausa; permanece accesible al enfocar sus controles. El botón flotante aparece después de 80px y enlaza al inicio real del documento. Se conserva movimiento reducido y un área táctil de 48px.

CUA verificó seis pantallas públicas, aplicación estudiante/responsable y vistas internas; portada y registro a 390px sin desbordamiento. Evidencia saneada en `evidence/navigation-shared.json`. El resultado guarda tanto estados durante la animación como estados estabilizados; los valores intermedios de regreso no se interpretan como un desplazamiento final detenido. No se modificaron las credenciales de los usuarios.
