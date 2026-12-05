# QA independiente — línea base

- **Fecha del cliente:** 5 de diciembre de 2026, America/Panama.
- **Agente ejecutor:** `/root/qa`.
- **Rol:** QA independiente del autor de la implementación.
- **Solicitud recibida:** leer las pruebas existentes, ejecutar su línea base y comprobar sintaxis JavaScript, sin modificar código ni tests.
- **Repositorio:** DóndeQuedó, directorio `outputs/CampusRecupera`.
- **Revisión observada:** `d0539a422b2cc39e9463493c080e098d04d2ed46`.
- **Entorno observado:** Python 3.14.7; Node v25.9.0.
- **Estado inicial observado:** `git status --short` sin cambios antes de crear este informe.

## Ejecuciones reales

### Suite Python

Comando ejecutado desde la raíz del repositorio:

```sh
python3 -m unittest discover -s tests -v
```

Resultado: código de salida **0**. Resumen literal del runner:

```text
Ran 21 tests in 3.235s

OK
```

No se observaron errores ni advertencias en esta ejecución. Los 3.235 segundos son el tiempo informado por `unittest`; no representan el tiempo de desarrollo, una medición de productividad ni una comparación con trabajo humano.

### Sintaxis de la aplicación

```sh
node --check campus_recupera/web/app.js
```

Resultado: código de salida **0**, sin salida de diagnóstico.

### Sintaxis de la portada

```sh
node --check campus_recupera/web/home.js
```

Resultado: código de salida **0**, sin salida de diagnóstico.

## Cobertura observada por lectura de tests

Se leyeron los tres archivos de pruebas completos.

- `tests/test_service.py`: **11 pruebas** del dominio. Cubren filtros y ocultación de identidad del reportante; validaciones de reporte; acceso a evidencia; duplicados y reclamación del propio hallazgo; prohibición de reclamar pérdidas; permisos de revisión/devolución; auto-revisión; devolución sin aprobación; dos aprobaciones simultáneas; cierre, rechazo de solicitudes pendientes y auditoría de devolución; prohibición de aprobar después del rechazo.
- `tests/test_api.py`: **5 pruebas HTTP**. Cubren creación/consulta, declaración explícita de IA deshabilitada en salud, autenticación para reportes, JSON malformado o no objeto y ruta desconocida.
- `tests/test_demo.py`: **5 pruebas de integración del adaptador local**. Cubren portada/aplicación/CSS/JS/imagen como recursos servidos; listado de reclamaciones limitado por actor; rechazo de Host/Origin externos y perfil desconocido; bloqueo de revisión como miembro; semilla sin duplicación al ejecutarla otra vez.

Las pruebas HTTP arrancan servidores en loopback con puertos efímeros y bases temporales. No fue necesario utilizar ni alterar la base persistente de la demo del usuario.

## Resultado y límites

**Línea base aprobada para las comprobaciones ejecutadas.** Esto no equivale a afirmar que el proyecto final está completo ni que no existen defectos fuera de los casos cubiertos.

No se ejecutaron en esta tarea:

- Interacciones de navegador, validación visual, navegación por teclado o una matriz de dispositivos.
- Pruebas de IA generativa, agentes dentro del producto o MCP: la aplicación aún no tiene esas integraciones funcionando.
- Carga de fotografías, autenticación de producción, correo o despliegue.
- Cobertura cuantitativa de líneas/ramas, pruebas de carga ni una auditoría de seguridad exhaustiva.

`node --check` valida sintaxis; no demuestra que el DOM, los eventos, los permisos de interfaz o los flujos completos funcionen correctamente.

## Entrega al coordinador

Se entrega este informe como evidencia de ejecución independiente. No se modificaron código, tests ni otros documentos, no se crearon commits y no se iniciaron subagentes. Queda pendiente ejecutar la validación posterior cuando el agente desarrollador entregue una corrección concreta, comprobando tanto su regresión como la suite completa si el cambio lo justifica.
