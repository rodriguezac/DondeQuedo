# DSaIA-242 — Proyecto final
## Outcome y arquitectura de alto nivel

**Tema:** Desarrollo de una aplicación web inteligente para la gestión de objetos perdidos y encontrados en entornos universitarios.

## 1. ¿Qué resultado queremos conseguir para el usuario?

### Problema

En un entorno universitario, los reportes de objetos perdidos y encontrados pueden quedar dispersos entre publicaciones, grupos de mensajería y consultas presenciales. Esta dispersión dificulta relacionar un objeto encontrado con la persona que lo busca, obliga a revisar información manualmente y dificulta dar seguimiento a las reclamaciones y devoluciones.

### Usuarios

- **Estudiantes, docentes y personal universitario:** personas que pierden o encuentran un objeto.
- **Personal responsable de objetos encontrados:** personas que revisan reclamaciones, verifican la propiedad y registran las entregas.

### Resultado esperado (Outcome)

Lograr que los miembros de la comunidad universitaria recuperen sus objetos perdidos con menor tiempo y esfuerzo de búsqueda, mediante un punto central de reportes que permita identificar posibles coincidencias y dar seguimiento a una reclamación hasta la devolución verificada del objeto.

**Desde la perspectiva del usuario:** “Cuando pierdo un objeto en la universidad, quiero reportarlo y recibir avisos de posibles coincidencias, para recuperarlo sin tener que buscar en múltiples canales y conocer el estado de mi reclamación”.

### ¿Cómo contribuye la solución?

La aplicación permitirá registrar objetos perdidos y encontrados con fotografías, descripciones, ubicación y fecha aproximada. Un agente de IA generativa, apoyado por un modelo multimodal, analizará texto e imágenes y utilizará herramientas de consulta para comparar reportes. Propondrá posibles coincidencias con una explicación, que se comunicarán al usuario.

La persona interesada podrá presentar una reclamación con información que ayude a demostrar la propiedad. El personal responsable revisará esa evidencia y registrará la aprobación o el rechazo de la reclamación y, cuando corresponda, la devolución. Las sugerencias de IA serán orientativas: no demostrarán por sí solas la propiedad ni autorizarán una entrega.

### ¿Cómo evaluaremos el resultado?

Durante el piloto se observarán los siguientes indicadores, comparándolos con el procedimiento actual cuando exista una línea base:

- **Recuperación:** porcentaje de reportes de pérdida resueltos con una devolución verificada en el periodo evaluado.
- **Tiempo de recuperación:** mediana del tiempo entre el reporte de pérdida y la devolución.
- **Utilidad de las coincidencias:** porcentaje de sugerencias de IA confirmadas como correspondientes al mismo objeto mediante revisión humana.
- **Experiencia del usuario:** valoración de la facilidad para reportar, reclamar y consultar el estado del caso.

Las metas numéricas se definirán al establecer la línea base; estos indicadores no representan resultados ya obtenidos.

## 2. ¿Qué elementos conocidos necesitamos para resolver el problema?

### Componentes e integraciones propuestos

- **Aplicación web:** interfaz para registrar reportes, consultar coincidencias, presentar reclamaciones y revisar su estado; incluye un panel para el personal responsable.
- **Backend / API:** aplica permisos por rol y reglas de negocio; gestiona reportes, coincidencias, reclamaciones y devoluciones. Es el único punto de acceso a los datos de la aplicación.
- **Autenticación:** servicio que identifica a los usuarios y emite credenciales que el backend valida. Para el prototipo se propone registro con correo verificado; un inicio de sesión institucional dependería de la disponibilidad y autorización de la universidad.
- **Base de datos:** almacena usuarios y roles, reportes, atributos de los objetos, coincidencias propuestas, reclamaciones, estados e historial de devoluciones.
- **Almacenamiento privado de fotografías:** conserva imágenes y evidencias con acceso autorizado mediante el backend.
- **Agente de IA generativa:** utiliza herramientas del backend para consultar candidatos, considerando tipo de objeto, ubicación y fechas; compara las fotografías y descripciones mediante el modelo multimodal y devuelve coincidencias ordenadas con una explicación. El backend valida y guarda los resultados.
- **API de modelo multimodal:** servicio externo que procesa texto e imágenes para apoyar el análisis del agente. Solo recibe la información necesaria para la comparación, excluyendo datos de contacto y pruebas privadas de propiedad.
- **Servicio de correo:** envía avisos de posibles coincidencias y cambios de estado. El usuario consulta el detalle dentro de la aplicación.

### Diagrama de arquitectura de alto nivel

Ver **Arquitectura_Objetos_Perdidos.png**. La versión **Arquitectura_Objetos_Perdidos.drawio** permite editar las cajas y conexiones en diagrams.net.

Las cajas muestran componentes lógicos, no servidores independientes. El agente puede formar parte del mismo backend en el prototipo. Las conexiones de doble sentido representan solicitudes y respuestas. Los proveedores y tecnologías concretos quedan pendientes de selección.

### Flujo principal

1. El usuario inicia sesión y registra un reporte con descripción, ubicación, fecha y, cuando disponga de ella, una fotografía.
2. El backend almacena el reporte y las imágenes e invoca al agente de IA.
3. El agente consulta reportes candidatos a través de las herramientas del backend y usa el modelo multimodal para proponer coincidencias con una explicación.
4. El backend guarda las sugerencias y envía un aviso al usuario cuando existe una posible coincidencia.
5. El usuario presenta una reclamación; el personal responsable verifica la evidencia y registra la devolución cuando procede. El sistema conserva el historial del caso.

### Consideraciones del diseño

- Las credenciales de servicios externos permanecen en el servidor.
- Los datos de contacto y las evidencias de propiedad no se publican en los reportes.
- El personal responsable confirma la entrega física; la aplicación registra la decisión y el cierre del caso.
- La solución requiere que la universidad defina quién custodia los objetos y quién está autorizado para validar y entregar.

**Referencia conceptual:** [Diagramas de Arquitectura — Héctor Abraham Romano](https://www.linkedin.com/pulse/diagramas-de-arquitectura-h%C3%A9ctor-abraham-romano/).
