# Mi presentación final — DóndeQuedó

**Cinco láminas, guion de 3:40 y 20 segundos de margen.** Conservo blanco/negro, azul cobalto, naranja, lima, sans y serif cursiva del sitio.

Mi presentación editable está en ChatGPT Slides, Page `page_0fc9db90cc888191a610fcab6382823f`. Puedo exportarla a PowerPoint desde el visor. Estos renders muestran la versión revisada el 14 de diciembre:

1. [Lo perdido tiene encuentro](slides/01.png).
2. [Lo perdido sigue esperando](slides/02.png): fotografías que aporté del campus.
3. [Arquitectura original y nube actual](slides/03.png).
4. [Mi dirección y las evidencias](slides/04.png).
5. [Demostración](slides/05.png).

Muestro cuatro entregables: repositorio/ramas, issues/PR, pruebas/CI y specs. Además muestro AI Development Log. Los diagramas completos original/final y el editable draw.io están en `docs/specs/`.

## Mi guion hablado

**0:00–0:25 · Lámina 1**

«Mi proyecto es DóndeQuedó. Busco que los objetos perdidos en la universidad vuelvan a sus dueños con menos incertidumbre. Reúno reportes, fotografías y posibles coincidencias para dar seguimiento hasta una devolución verificada.»

**0:25–0:55 · Lámina 2**

«Estas fotos que aporté muestran objetos reunidos en el campus. Mi pregunta es: ¿su dueño sabe dónde buscarlos? Propongo conectar cuatro pasos: reportar, comparar, reclamar y devolver. La coincidencia orienta; una persona verifica la propiedad. Las fotos muestran el contexto del problema, no resultados de un piloto.»

**0:55–1:40 · Lámina 3**

«Mi propuesta original dejaba el proveedor externo por definir. Hoy Railway ejecuta la web y la API; Supabase guarda PostgreSQL y fotos privadas. MCP consulta candidatos con dos herramientas de lectura. Un rol extrae atributos y otro compara. Gemini analiza solo ejemplos ficticios; conservo Ollama como alternativa local. Brevo envía correo transaccional. La aplicación funciona sin mi Mac encendida y el responsable decide la entrega.»

**1:40–2:15 · Lámina 4**

«Yo dirijo el proyecto: elegí el problema y el diseño, prioricé cambios y revisé resultados. Documenté análisis, desarrollo, revisión y QA. Muestro repositorio y ramas, issues y PR, pruebas y CI, y specs; además, AI Development Log. Tengo 193 pruebas automatizadas. La evaluación real cumple seis pares ficticios por proveedor, Gemini y Ollama. Este corpus pequeño no demuestra precisión general.»

**2:15–3:40 · Lámina 5 y demo**

«Uso datos ficticios. Muestro la coincidencia guardada y su explicación. Como responsable, reviso la reclamación, vinculo la pérdida y simulo la entrega. Ambos reportes se cierran, pero cuento una recuperación. El aviso queda en la cuenta del reclamante. La decisión y la entrega siguen bajo control humano.»

## Cómo preparo mi demo

Mi aplicación pública está en [dondequedo-production.up.railway.app](https://dondequedo-production.up.railway.app/). Abro dos sesiones separadas: comunidad y responsable. Uso únicamente los objetos **DEMO** y evidencia ficticia; evito abrir expedientes reales al proyectar. No muestro contraseñas ni archivos de acceso.

Antes de mi ensayo:

1. Compruebo el inicio de sesión y abro Coincidencias con una búsqueda ficticia completada. No genero IA durante los cuatro minutos.
2. Compruebo que tengo una reclamación ficticia preparada. El panel puede contener expedientes reales: no los uso para ensayar ni los marco como entregados.
3. Recorro explicación → revisión e instrucciones → vínculo → entrega simulada → Indicadores/Avisos. Si ya cerré esa demo, preparo otro par ficticio antes de exponer.
4. Pruebo con cronómetro y termino antes de 3:40. Si falla internet, uso el respaldo local o capturas anteriores identificadas como tales. No presento una captura como ejecución en vivo.

La demo local aislada anterior está en `var/presentation.sqlite3`, con fotos y accesos privados separados. No presupongo que su servidor siga encendido o su reclamación siga pendiente. Para preparar otra copia, uso destinos nuevos:

```sh
.venv/bin/python -m campus_recupera.presentation_demo \
  --database var/ensayo2.sqlite3 --photos var/ensayo2-photos \
  --access-file var/ensayo2-access.txt --prepare-ai
.venv/bin/python -m campus_recupera.app_server \
  --database var/ensayo2.sqlite3 --photos var/ensayo2-photos --port 8769
```

Compruebo primero que el puerto esté libre. Para separar cookies, abro comunidad en `http://localhost:8769/app` y responsable en `http://127.0.0.1:8769/app`. Esta alternativa usa Ollama local y no envía correo externo. La inferencia real debe completarse antes de exponer.

## Mis fotografías y la evaluación

Aporté `IMG_7135.JPG`, `IMG_7137.JPG` e `IMG_7859.JPG`. Elegí dos encuadres distintos de las últimas dos para la lámina del problema; la primera es una vista amplia del mismo estante. Recorté la vista del estante para que no se vean nombres ni calificaciones. Los originales no se incluyen en el repositorio público ni se envían a Gemini; las fotos insertadas pertenecen a mi presentación personal. No afirmo cantidades, duración de abandono ni resultados de recuperación a partir de estas fotos.

La evaluación técnica usa otro material: seis pares sintéticos con expectativas congeladas. Conservo tanto las corridas anteriores con fallos como las nuevas: [Gemini](../evidence/evaluation-2026-12-14-gemini-consistency.json) y [Ollama](../evidence/evaluation-2026-12-14-ollama-consistency.json). Los tests unitarios simulan respuestas del modelo; no los cuento como inferencia real.

## Lo que me queda para exponer

Reviso [mis preguntas y ensayo](PREGUNTAS-Y-ENSAYO.md). Mi ensayo completo y la entrega en Teams siguen pendientes de realizarse. Confirmo el plazo efectivo con el profesor: el PDF y la consulta histórica de Teams difieren. La guía asigna 60 % a presentación/respuestas y 40 % al proyecto y sus evidencias; no hay una nota garantizada por completar archivos.
