# Presentación final — DóndeQuedó

**Cinco láminas, guion de 3:40 y 20 segundos de margen.** Mantiene blanco/negro, azul cobalto, naranja, lima, tipografía sans y serif cursiva del sitio.

La presentación editable está en ChatGPT Slides, Page `page_0fc9db90cc888191a610fcab6382823f`, creada en el chat de desarrollo. La propietaria puede exportarla a PowerPoint desde el visor. El repositorio contiene renders completos para consulta pública:

1. [Lo perdido tiene encuentro](slides/01.png).
2. [Una pista puede conectar todo](slides/02.png).
3. [Arquitectura original simplificada y final](slides/03.png).
4. [Roles y evidencias](slides/04.png).
5. [Demostración](slides/05.png).

No se añade una sexta lámina. Los diagramas completos original/final y el editable draw.io están en `docs/specs/`. Los cuatro entregables seleccionados para explicar son repositorio con ramas, issues/PR, pruebas/CI y specs. Además se muestra AI Development Log como pide la guía.

## Guion hablado

**0:00–0:25 · Lámina 1**

«Soy Angélica Rodríguez. DóndeQuedó busca que los objetos perdidos en la universidad vuelvan a sus dueños con menos incertidumbre. Reunimos reportes, fotografías y posibles coincidencias en un mismo lugar, hasta completar una devolución verificada.»

**0:25–0:55 · Lámina 2**

«Una persona registra lo que perdió o encontró. La IA compara descripciones y fotografías y explica similitudes y diferencias. Para reclamar, se aporta un detalle privado. El personal responsable revisa y registra la entrega. La coincidencia orienta; la decisión sobre la propiedad sigue siendo humana.»

**0:55–1:40 · Lámina 3**

«La propuesta original tenía un agente y proveedor externos por definir. La versión implementada usa API Python, cuentas, permisos, SQLite y fotografías privadas. MCP consulta candidatos mediante dos herramientas de solo lectura. Un rol extrae atributos y otro compara y explica; Gemma funciona localmente con Ollama. Los agentes que desarrollan el software son distintos de estos dos roles del producto. Google, Microsoft y correo externo están preparados, pero su activación necesita credenciales. El diagrama final completo queda en el repositorio.»

**1:40–2:15 · Lámina 4**

«Trabajé como directora de agentes de análisis, desarrollo, revisión y QA. Sus aportes y correcciones están en el log. Muestro cuatro evidencias: repositorio con ramas, issues y PR, pruebas/CI y specs. El AI Development Log conserva decisiones y correcciones. Hay más de cien pruebas. La evaluación real de seis pares sintéticos cumple cinco: conservamos un falso positivo como issue en lugar de cambiar el esperado para aprobarlo. No afirmamos precisión general ni un porcentaje de aceleración no medido.»

**2:15–3:40 · Lámina 5 y demo**

«Estos datos son ficticios. Aquí vemos la coincidencia real ya preparada y su explicación. El responsable revisa la reclamación, vincula la pérdida con el hallazgo y registra la entrega. Ambos reportes quedan cerrados, pero el indicador cuenta una sola recuperación. La persona reclamante recibe el aviso. El proceso queda trazado y la entrega la verifica una persona.»

## Preparación de la demo

La copia local preparada tiene una coincidencia real persistida y la reclamación pendiente. El servidor se inició en **http://127.0.0.1:8769/app**. No generar IA durante los cuatro minutos: la espera depende del equipo.

Credenciales ficticias y aleatorias: archivo privado local `var/presentation-access.txt` (no está en Git). Para separar sesiones sin cerrar cada vez, usar estudiante en `http://localhost:8769/app` y responsable en `http://127.0.0.1:8769/app`; son hosts distintos para las cookies. No usar OAuth en este recorrido.

Antes de exponer:

1. Entrar como estudiante, abrir Coincidencias y comprobar que la búsqueda preparada aparece completada.
2. Entrar como responsable en la otra sesión; dejar su reclamación pendiente.
3. Durante la demo: mostrar explicación; aprobar; vincular la pérdida; registrar devolución; mostrar Indicadores y Avisos.
4. Ensayar con cronómetro y cerrar antes de 3:40. Las capturas guardadas son respaldo identificado como prueba anterior si falla el entorno, sin presentarlas como ejecución en vivo.

Si ya completaste la entrega, prepara otra copia con destinos nuevos (el preparador se niega a sobrescribir):

```sh
.venv/bin/python -m campus_recupera.presentation_demo \
  --database var/ensayo2.sqlite3 --photos var/ensayo2-photos \
  --access-file var/ensayo2-access.txt --prepare-ai
.venv/bin/python -m campus_recupera.app_server \
  --database var/ensayo2.sqlite3 --photos var/ensayo2-photos --port 8769
```

Detén primero el servidor previo de 8769 si vas a reutilizar ese puerto. No confundas esta demo autenticada con el selector de perfiles simulados de 8767.

## Preparar las respuestas

Revisa [preguntas y ensayo](PREGUNTAS-Y-ENSAYO.md). La guía original asigna 60 % a presentación/respuestas y 40 % al proyecto y sus evidencias. El ensayo con Angélica sigue pendiente.
