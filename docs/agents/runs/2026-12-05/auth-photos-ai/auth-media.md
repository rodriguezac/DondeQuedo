# Desarrollo independiente — autenticación, fotos e interfaz

**Agente:** `/root/desarrollo`. Ronda iniciada el 5 de diciembre de 2026 y continuada el 6 según la fecha del cliente America/Panama. La carpeta de evidencia conserva la fecha de inicio acordada con el coordinador.

**Encargo inicial:** módulos `auth.py`, `media.py`, `manage.py` y pruebas propias, sin modificar servidor ni dominio. **Ampliación explícita del coordinador:** integrar la interfaz live para cuentas, fotografías y coincidencias. El servidor HTTP/CSRF y los módulos IA/MCP pertenecen a otros agentes. No se atribuyen como implementaciones de este rol ni se registran aprobaciones humanas adicionales.

## Autenticación

Se implementaron cuentas persistentes con email normalizado, nombre acotado, contraseña de 12 a 128 caracteres y Argon2id configurado con 64 MiB de memoria, tres iteraciones, dos vías, sal de 16 bytes y hash de 32. Las respuestas públicas nunca incluyen contraseña o hash. El registro fija `role='member'`, genera un ID nuevo y no acepta `role`, `id` o `email_verified` aportados por el cliente como privilegios.

Las sesiones usan tokens opacos aleatorios de 256 bits; se persiste solo su SHA-256. Vencen a las 12 horas y llevan un token CSRF independiente para el servidor integrador. `resolve` rechaza sesiones vencidas/desconocidas y `logout` revoca la sesión. Los límites de intentos son persistentes: cinco por correo y treinta por cliente en una ventana de quince minutos. Los errores de credenciales no distinguen cuenta inexistente, correo malformado y contraseña incorrecta. Una autenticación satisfactoria no reinicia el presupuesto por cliente.

`update_profile` solo alterna `student`/`finder` y no cambia el rol. El responsable se crea por `python -m campus_recupera.manage create-custodian` con `getpass`, confirmación y sin contraseña por defecto. La CLI usa por defecto `var/app.sqlite3`, separado de la demo. No se apropian reportes antiguos de los actores simulados. **La verificación automática de correo no está implementada:** las cuentas nuevas devuelven `email_verified: false`.

## Fotografías

`MediaStore` acepta el contexto de actor ya autenticado por el servidor, exige rol miembro/responsable e identifica al dueño del reporte. Tanto dueño como responsable solo pueden cargar sobre reportes abiertos, decisión confirmada con el coordinador.

Acepta JPEG/PNG/WebP estáticos cuyo contenido real concuerde con el MIME declarado, hasta 6 MiB y 16 megapíxeles. Verifica con Pillow antes de decodificar, rechaza sus advertencias/errores de descompresión, aplica orientación y copia solo píxeles a un JPEG nuevo. No conserva EXIF, ICC o comentarios. Las fotos son de reportes compartidos con la comunidad autenticada; **no son evidencia privada de reclamación**.

Se usan nombres UUID opacos, ficheros 0600 y almacenamiento fuera de `web`. Las rutas y nombres de almacenamiento no aparecen en la metadata pública. Se comprueba traversal y enlaces simbólicos al leer. El límite de tres fotos se verifica dentro de `BEGIN IMMEDIATE`, junto a la inserción; se probó concurrencia. Si falla la inserción o transacción se elimina el archivo creado, sin dejar metadata. Esto no equivale a garantizar atomicidad ante corte de proceso o energía entre sistema de archivos y base de datos.

## Interfaz live

A petición del coordinador, se implementaron `web/auth.html`, `auth.css`, `auth.js` y se actualizaron `index.html`, `app.js`, `styles.css`, `home.html`, `home.js` conservando la identidad editorial y la portada. No se modificó `demo_web`, congelado para mantener la demostración anterior.

- Acceso y registro por cookie de sesión HttpOnly emitida por el servidor; el JS no persiste tokens de sesión en localStorage/sessionStorage.
- La ruta de retorno tras login se restringe a `/app`; no se admiten destinos externos.
- Todas las escrituras autenticadas adjuntan `X-CSRF-Token`. Registro/login usan los endpoints públicos específicos y el navegador envía su origen.
- Nombre de cuenta, cierre de sesión y cambio de preferencia estudiante/comunidad. El responsable no se puede elegir desde el selector; deriva del rol devuelto por el servidor.
- Catálogo con fotos privadas autenticadas, filtro «Mis reportes», registro con hasta tres archivos y carga adicional desde el detalle de un reporte gestionable.
- Si una foto falla después de crear el reporte, se conserva el reporte y se informa; no se repite su creación al reintentar el formulario.
- Detalles por endpoint individual, sin depender de que el reporte esté dentro de los cien del listado.
- Vista de coincidencias que consume `ai/status`, inicia una ejecución, consulta progreso, presenta roles/pasos, similitud orientativa, explicación y diferencias. Los estados de error/no disponibilidad permiten continuar con búsqueda manual. No simula resultados.
- La portada no consulta reportes anónimamente: presenta acceso a cuenta y pide autenticación antes de mostrar pistas/fotos.

Los mensajes sobre entrega conservan revisión humana. No se implementaron correos de notificación. El funcionamiento real del modelo y MCP requiere la validación del agente que los construye y del coordinador; este rol no afirma haber ejecutado una búsqueda generativa por el mero hecho de implementar la vista.

## Pruebas efectivamente ejecutadas por este agente

Primera comprobación de módulos:

```text
.venv/bin/python -m unittest discover -s tests -p test_auth.py -v
Ran 10 tests in 3.097s — OK

.venv/bin/python -m unittest discover -s tests -p test_media.py -v
Ran 10 tests in 1.369s — OK
```

Después de corregir el tratamiento de contraseñas con Unicode inválido:

```text
.venv/bin/python -m unittest discover -s tests -v
Ran 45 tests in 6.576s — OK
```

Ese resultado corresponde al inventario descubierto en ese momento; otros agentes agregaron pruebas posteriormente. Se añadió además una regresión para comprobar que la CLI por defecto crea `var/app.sqlite3` y no toca la base de demo. La ejecución dirigida final de `test_auth.py` aprobó **11 pruebas en 3.542s**. No se reutiliza el total anterior de 45 como si incluyera el caso nuevo.

También se ejecutaron `node --check` sobre `web/app.js`, `auth.js` y `home.js`, sin errores de sintaxis, y `git diff --check`, sin incidencias de espacios. Las pruebas cubren hash y no escalada, expiración y revocación, errores genéricos, límites por email/cliente persistentes, provisión CLI, no apropiación de reportes legacy, formatos reales, anonimato/permisos, EXIF/orientación, bombas de descompresión, límite concurrente, rollback y traversal.

**Verificación de interfaz:** queda a cargo del coordinador, que está usando el navegador y el servidor aislado 8766. Este agente no intervino en esa sesión ni declara sus observaciones como propias. Tampoco ejecutó pruebas de correo o HTTPS remoto.

## Referencias técnicas consultadas

- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html): fundamento para usar Argon2id con coste de memoria e iteraciones explícitos.
- [Pillow — Image](https://pillow.readthedocs.io/en/stable/reference/Image.html): verificación de formato y defensas de descompresión.
- [Pillow — Security](https://pillow.readthedocs.io/en/stable/handbook/security.html): eliminación explícita de metadatos y límites de procesamiento.

## Coordinación y límites de propiedad

Se comunicaron esquemas de `users` y `photos` al agente IA/MCP, sin campos ficticios active/is_active. Se confirmaron con el coordinador los contratos de sesión, CSRF, reporte enriquecido y estados de búsqueda. El servidor devuelve cookie en registro/login; el frontend no hace un segundo login innecesario. No se crearon commits desde este rol ni se cambiaron `service.py`, `app_server.py`, `matching.py`, `mcp_server.py`, dependencias o datos de la demo. Los cambios visibles en esos archivos o documentación general pertenecen a otros roles.


## Corrección tras revisión visual del coordinador

El coordinador observó que una foto vertical quedaba recortada en su tarjeta. Aunque la regla ya indicaba `object-fit: contain`, la imagen participaba en las pistas de tamaño intrínseco del grid del contenedor. Se fijó la imagen con posicionamiento absoluto dentro del marco de alto conocido, `contain` y fondo neutro. Así el objeto completo se ajusta al recuadro sin deformarse. El coordinador conserva la validación visual final; no se atribuye esa observación a una sesión de navegador de este agente.
