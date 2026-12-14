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

## Reglas implementadas después de la primera iteración

- BR-11. Solo el propietario o el personal autorizado añade fotografías a reportes abiertos; su lectura requiere sesión de la comunidad. La evidencia de reclamación mantiene sus permisos separados.
- BR-12. Coincidencias son sugerencias validadas sobre candidatos autorizados, sin facultad de decidir propiedad o entrega.
- BR-13. Un vínculo requiere pérdida y hallazgo abiertos, personal autorizado y reclamación aprobada del dueño de la pérdida. Al devolver se cierran ambos en una transacción y se cuenta un único par recuperado.
- BR-14. Cada notificación pertenece a su destinatario; marcarla leída es idempotente y no permite consultar la de otro usuario.
- BR-15. El registro web crea miembros. La preferencia estudiante/persona que encuentra no cambia el rol; el personal se provisiona por CLI.
- BR-16. Las contraseñas tienen 12–128 caracteres, al menos una mayúscula y un número; se confirman al crear/restablecer. Tokens de verificación y restablecimiento son de un uso y propósito acotado.

## Criterios y evidencia

Los criterios CA-01…15 y su estado se mantienen en [acceptance-criteria.md](acceptance-criteria.md), con referencia a pruebas y límites. Las capacidades ya implementadas no se enumeran como pendientes del MVP.

La verificación escrita y la decisión del personal no prueban automáticamente la propiedad física: el personal aplica el procedimiento universitario y registra la entrega. El prototipo trabaja para un campus; no implementa multitenencia entre instituciones.

- BR-15. Una coincidencia persistida entre una pérdida y un hallazgo abiertos genera un aviso para el usuario registrado que reportó la pérdida y prepara un correo a su email de cuenta. Se aplica en ambos sentidos de búsqueda, deduplicado por pareja. El correo no incluye contactos de terceros ni prueba privada ni confirma propiedad. El transporte local no realiza entrega externa; SMTP requiere configuración.

- BR-16. En nube no se guardan datos oficiales en el disco efímero de Render: PostgreSQL y Storage privado son obligatorios. Las claves de infraestructura/modelo/correo solo están en backend. El esquema SQL no concede permisos a PUBLIC.
- BR-17. Adjuntar una foto a una IA externa requiere autorización al subirla; por defecto no está autorizada. Iniciar una búsqueda externa exige confirmación adicional. Sin autorización fotográfica puede usarse texto. Ninguna prueba privada de reclamación ni email de cuenta se entrega al modelo.
- BR-18. La migración usa snapshot sin modificar el origen, rechaza destinos poblados, conserva permisos/hashes y no copia sesiones ni tokens. El envío por correo depende de transporte externo configurado y no se presenta aceptación de API como recepción confirmada.
