# Reglas de negocio y criterios de aceptación

## Implementadas en iteración 1

- BR-01. Un reporte es `lost` o `found`; exige título, descripción, categoría, lugar y fecha válida sin futuro según America/Panama, con formato ASCII YYYY-MM-DD y calendario válido.
- BR-02. Los reportes visibles para miembros no exponen la identidad interna del reportante ni las evidencias privadas.
- BR-03. Solo se reclaman reportes encontrados y abiertos. Quien registró el hallazgo no puede reclamarlo.
- BR-04. Cada persona tiene como máximo una reclamación activa por objeto.
- BR-05. Solo el reclamante y el personal responsable pueden consultar una reclamación y su evidencia.
- BR-06. Solo el personal responsable revisa. No puede aprobar ni rechazar su propia reclamación.
- BR-07. Un objeto admite como máximo una reclamación aprobada o devuelta. El control es transaccional incluso con solicitudes concurrentes.
- BR-08. Una devolución requiere aprobación previa y actuación del personal responsable; el reclamante no autoriza su propia devolución.
- BR-09. Al devolver, se cierra el reporte encontrado, se rechazan otras reclamaciones pendientes y se registra el evento de devolución y un evento claim.rejected_on_return por cada rechazo automático, todo dentro de la misma transacción. Ningún evento contiene la evidencia privada; un fallo de auditoría revierte los estados y todos los eventos de esa operación.
- BR-10. Una reclamación revisada no vuelve a revisarse ni se devuelve dos veces.

## Criterios verificados

- CA-01. Dado un reporte válido, cuando un miembro lo registra, recibe un identificador y puede consultarlo posteriormente.
- CA-02. Una petición sin token no obtiene reportes por API.
- CA-03. Un tercero no puede leer la evidencia de una reclamación ajena.
- CA-04. Si dos responsables intentan aprobar reclamaciones distintas del mismo objeto, solo una aprobación prospera; la otra devuelve conflicto.
- CA-05. Al confirmar una devolución autorizada, el reporte queda `returned`, se rechazan reclamaciones pendientes y existe una entrada de auditoría.
- CA-06. Una petición JSON malformada devuelve un error 400 y no crea datos.

## Pendientes para el MVP

- CA-07. Registrar fotografía privada y validar formato, tamaño y permisos de acceso.
- CA-08. Generar coincidencias mediante llamadas reales al modelo; mostrar explicación y reportes utilizados. No etiquetar reglas deterministas como IA generativa.
- CA-09. Tratar fotografías y descripciones como datos no confiables; ninguna instrucción contenida en ellas puede aprobar reclamaciones o ampliar permisos.
- CA-10. Agentes consultan solo datos autorizados a través de MCP; no acceden a evidencia privada ni entregan objetos.
- CA-11. Si el modelo no está disponible, el reporte permanece guardado y la búsqueda manual sigue disponible.
- CA-12. Relacionar, cuando se confirme, el reporte perdido y encontrado para cerrar ambos y calcular métricas de recuperación sin duplicados.
- CA-13. Autenticación real, sesiones, permisos por institución y acceso del personal responsable antes de publicar el producto.

La evidencia escrita y la decisión humana no prueban automáticamente la propiedad física: el personal aplica el procedimiento universitario y registra la entrega.
