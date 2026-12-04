# Agentes dentro del producto — diseño pendiente de implementar

Estos agentes ayudan a encontrar objetos; los roles del archivo ROLES.md ayudan a desarrollar software. Ambos usos deben demostrarse sin confundir sus evidencias.

## Analista de atributos

Entrada: descripción y fotografía autorizada de un reporte. Salida estructurada: categoría, color, materiales, marca visible, detalles observables y atributos desconocidos. No inferir propiedad ni identidad. Registrar incertidumbre y no inventar atributos que no puedan observarse.

## Comparador de candidatos

Entrada: atributos del reporte y candidatos recuperados mediante herramientas MCP del backend. Compara tipo de objeto, detalles, lugar y fechas. Salida: IDs de candidatos, similitudes, diferencias y nivel de similitud orientativo; no expresarlo como probabilidad calibrada de propiedad.

## Redactor de explicación

Entrada: comparaciones válidas. Produce una explicación breve y comprensible para el usuario, usando solo atributos del reporte. No revela datos de contacto ni evidencia privada. No anuncia una devolución como aprobada.

## Coordinador y validación

El coordinador limita iteraciones, llamadas y tiempo; valida esquemas y que todos los IDs procedan de los candidatos autorizados. Se registra modelo, versión de prompt, reportes usados, resultado y errores sin almacenar secretos. Si falla el modelo, conserva el reporte y permite consulta manual.

Herramientas MCP propuestas: `search_candidate_reports` y `get_report_for_matching`, solo lectura. El servidor decide qué datos pueden devolverse. No exponer aprobar/rechazar/devolver como herramientas de los agentes. Antes de implementar se verificará la documentación oficial vigente de MCP y del proveedor elegido.

Pruebas previstas: objetos similares pero distintos, color incompleto, fechas ambiguas, ausencia de foto, JSON inválido del modelo, ID inexistente, instrucciones maliciosas dentro de descripción o imagen, caída del proveedor y reintentos sin duplicar resultados.
