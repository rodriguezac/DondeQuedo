"""Correo de ciclo de cuenta: buzón privado de desarrollo o SMTP configurado.

Ningún transporte imprime enlaces o credenciales. SMTP se despacha en segundo
plano para no condicionar la respuesta pública a la existencia de una cuenta.
"""
import os
import time
import email
from email import policy
import httpx
import re
import smtplib
import ssl
import threading
from concurrent.futures import ThreadPoolExecutor
from email.header import decode_header, make_header
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, parseaddr
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4


class MailDeliveryError(Exception):
    pass


class Mailer:
    def __init__(self, transport='local', base_url='http://127.0.0.1:8765',
                 mailbox_dir='var/private-mailbox', smtp_host='', smtp_port=587,
                 smtp_username='', smtp_password='',
                 sender='DóndeQuedó <no-reply@dondequedo.local>', smtp_tls='starttls',
                 brevo_api_key='', service=None, http_client=None):
        if transport not in ('local', 'smtp', 'brevo'):
            raise ValueError('El transporte de correo debe ser local, smtp o brevo')
        parsed = urlsplit(base_url)
        if (parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username
                or parsed.password or parsed.query or parsed.fragment or parsed.path not in ('', '/')
                or (parsed.scheme == 'http' and parsed.hostname not in ('127.0.0.1', 'localhost', '::1'))):
            raise ValueError('Configura un origen de aplicación fijo con HTTPS o loopback local')
        try:
            parsed.port
        except ValueError:
            raise ValueError('El puerto del origen de aplicación es inválido') from None
        if not isinstance(sender, str) or '\r' in sender or '\n' in sender or '@' not in parseaddr(sender)[1]:
            raise ValueError('Configura un remitente de correo válido')
        if transport == 'brevo' and not brevo_api_key:
            raise ValueError('Configura la clave privada API de Brevo')
        self.brevo_api_key = brevo_api_key
        self.service = service
        self.http_client = http_client or httpx.Client(timeout=15,follow_redirects=False,trust_env=False)
        self.transport = transport
        self.base_url = base_url.rstrip('/')
        self.mailbox_dir = Path(mailbox_dir).resolve()
        for web_name in ('web', 'demo_web'):
            if self.mailbox_dir.is_relative_to((Path(__file__).parent / web_name).resolve()):
                raise ValueError('El buzón de correo debe estar fuera de los directorios web')
        self.mailbox_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.mailbox_dir.chmod(0o700)
        self.smtp_host = smtp_host
        self.smtp_port = int(smtp_port)
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password
        self.sender = sender
        self.smtp_tls = smtp_tls
        if transport == 'smtp' and (not smtp_host or smtp_tls not in ('starttls', 'ssl')
                                    or not 1 <= self.smtp_port <= 65535):
            raise ValueError('Configura host, puerto y TLS SMTP (starttls o ssl)')
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix='dondequedo-mail') if transport in ('smtp','brevo') else None
        self._slots = threading.BoundedSemaphore(20)
        self._futures = []
        self._lock = threading.Lock()
        self._closed = False
        if self.service:
            with self.service.connection() as db:
                db.executescript("""CREATE TABLE IF NOT EXISTS mail_outbox (
                    id TEXT PRIMARY KEY, payload TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('pending','sent')),
                    attempts INTEGER NOT NULL DEFAULT 0, created_at DOUBLE PRECISION NOT NULL
                );""")
            self.retry_pending()

    @classmethod
    def from_env(cls, base_urlfallback='http://127.0.0.1:8765', *, service=None):
        return cls(transport=os.environ.get('DQ_MAIL_TRANSPORT', 'local'),
                   base_url=os.environ.get('DQ_BASE_URL', base_urlfallback),
                   mailbox_dir=os.environ.get('DQ_MAILBOX_DIR', 'var/private-mailbox'),
                   smtp_host=os.environ.get('DQ_SMTP_HOST', ''),
                   smtp_port=int(os.environ.get('DQ_SMTP_PORT', '587')),
                   smtp_username=os.environ.get('DQ_SMTP_USERNAME', ''),
                   smtp_password=os.environ.get('DQ_SMTP_PASSWORD', ''),
                   sender=os.environ.get('DQ_SMTP_FROM', 'DóndeQuedó <no-reply@dondequedo.local>'),
                   smtp_tls=os.environ.get('DQ_SMTP_TLS', 'starttls'),
                   brevo_api_key=os.environ.get('DQ_BREVO_API_KEY',''),service=service)

    def public_status(self):
        return {'transport': self.transport, 'external_delivery': self.transport in ('smtp','brevo')}

    def _message(self, recipient, name, subject, body):
        if (not isinstance(recipient, str) or not recipient.isascii() or '\n' in recipient
                or '\r' in recipient or '@' not in recipient):
            raise MailDeliveryError('No se pudo preparar el correo')
        display_name = name if isinstance(name, str) else ''
        display_name = display_name.replace('\r', '').replace('\n', '')[:80]
        message = EmailMessage()
        message['From'] = self.sender
        message['To'] = recipient
        message['Subject'] = subject
        message['Date'] = formatdate(localtime=False)
        message['Message-ID'] = make_msgid(domain='dondequedo.local')
        message.set_content(f'Hola, {display_name or "comunidad"}:\n\n{body}\n\nDóndeQuedó\nLo perdido tiene punto de encuentro.\n', charset='utf-8')
        return message

    def _store(self, message):
        path = self.mailbox_dir / (uuid4().hex+'.eml')
        created = False
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            created = True
            with os.fdopen(fd, 'wb') as stream:
                stream.write(message.as_bytes())
        except OSError:
            if created:
                path.unlink(missing_ok=True)
            raise MailDeliveryError('No se pudo preparar el correo') from None
        return path

    def _smtp_delivery(self, message, queued_path):
        try:
            context = ssl.create_default_context()
            smtp = (smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, timeout=10, context=context)
                    if self.smtp_tls == 'ssl' else smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10))
            with smtp as connection:
                connection.ehlo()
                if self.smtp_tls == 'starttls':
                    connection.starttls(context=context)
                    connection.ehlo()
                if self.smtp_username:
                    connection.login(self.smtp_username, self.smtp_password)
                connection.send_message(message)
            queued_path.unlink(missing_ok=True)
            return True
        except Exception:
            # Se conserva el .eml privado para revisión local; nunca imprimir excepciones SMTP.
            return False
        finally:
            self._slots.release()

    def _brevo_delivery(self, message, queued_path):
        try:
            sender_name,sender_email=parseaddr(str(message['From']))
            sender_name=str(make_header(decode_header(sender_name))).strip() if sender_name else ''
            sender={'email':sender_email,'name':sender_name or 'DóndeQuedó'}
            response=self.http_client.post('https://api.brevo.com/v3/smtp/email',
                headers={'api-key':self.brevo_api_key},json={'sender':sender,
                'to':[{'email':parseaddr(str(message['To']))[1]}], 'subject':str(message['Subject']),
                'textContent':message.get_payload(decode=True).decode('utf-8'),
                'headers':{'IdempotencyKey':str(message['Message-ID'])}})
            if response.status_code not in (200,201,202):
                return False
            queued_path.unlink(missing_ok=True)
            return True
        except Exception:
            return False
        finally:
            self._slots.release()

    def _durable_delivery(self, identifier, message, path):
        delivery=self._brevo_delivery if self.transport=='brevo' else self._smtp_delivery
        success=delivery(message,path)
        with self.service.connection() as db:
            db.execute('UPDATE mail_outbox SET status=?,attempts=attempts+1 WHERE id=?',
                       ('sent' if success else 'pending',identifier))
            # Delivered tokens/content have no reason to remain in the durable spool.
            if success:
                db.execute('DELETE FROM mail_outbox WHERE id=?',(identifier,))
        return success

    def retry_pending(self):
        if not self.service or self.transport=='local':
            return
        with self.service.connection() as db:
            # Expired recovery/verification links must not be replayed days later.
            db.execute('DELETE FROM mail_outbox WHERE created_at<?',(time.time()-3600,))
            rows=db.execute("SELECT * FROM mail_outbox WHERE status='pending' AND attempts<3 ORDER BY created_at LIMIT 10").fetchall()
        for row in rows:
            if not self._slots.acquire(blocking=False):
                break
            message=email.message_from_string(row['payload'],policy=policy.default)
            try:
                path=self._store(message)
                self._futures.append(self._executor.submit(self._durable_delivery,row['id'],message,path))
            except Exception:
                self._slots.release()
                raise MailDeliveryError('No se pudo recuperar el correo pendiente') from None

    def _send(self, message):
        with self._lock:
            if self._closed:
                raise MailDeliveryError('El servicio de correo está detenido')
            if self.transport in ('smtp','brevo') and not self._slots.acquire(blocking=False):
                raise MailDeliveryError('El servicio de correo está ocupado')
            try:
                path = self._store(message)
                if self.service:
                    identifier=uuid4().hex
                    with self.service.connection() as db:
                        db.execute('DELETE FROM mail_outbox WHERE created_at<?',(time.time()-3600,))
                        db.execute("INSERT INTO mail_outbox(id,payload,status,created_at) VALUES(?,?,'pending',?)",
                                   (identifier,message.as_string(),time.time()))
                if self.transport in ('smtp','brevo'):
                    if self.service:
                        future=self._executor.submit(self._durable_delivery,identifier,message,path)
                    else:
                        delivery=self._brevo_delivery if self.transport=='brevo' else self._smtp_delivery
                        future=self._executor.submit(delivery,message,path)
                    self._futures = [item for item in self._futures if not item.done()]
                    self._futures.append(future)
            except Exception:
                if self.transport in ('smtp','brevo'):
                    self._slots.release()
                raise

    def _action_message(self, recipient, name, token, kind):
        if not isinstance(token, str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}', token):
            raise MailDeliveryError('No se pudo preparar el correo')
        if kind == 'verify':
            path, subject, sentence, expiry = '/verify-email', 'Confirma tu correo en DóndeQuedó', 'Confirma que este correo es tuyo usando el siguiente enlace:', 'una hora'
        else:
            path, subject, sentence, expiry = '/reset-password', 'Recupera tu cuenta de DóndeQuedó', 'Puedes elegir una contraseña nueva usando el siguiente enlace:', '30 minutos'
        link = self.base_url+path+'#'+token
        body = f'{sentence}\n\n{link}\n\nEl enlace vence en {expiry} y solo puede usarse una vez. Si no solicitaste este correo, puedes ignorarlo. No compartas este enlace con otras personas.'
        return self._message(recipient, name, subject, body)

    def send_verification(self, recipient, name, token):
        self._send(self._action_message(recipient, name, token, 'verify'))

    def send_password_reset(self, recipient, name, token):
        self._send(self._action_message(recipient, name, token, 'reset'))

    def send_password_changed(self, recipient, name):
        self._send(self._message(recipient, name, 'Tu contraseña de DóndeQuedó fue actualizada',
            'La contraseña de tu cuenta se actualizó y las sesiones anteriores se cerraron. Si no realizaste este cambio, solicita una recuperación de contraseña desde la página de acceso de DóndeQuedó. Nunca responderemos pidiendo tu contraseña.'))

    def send_match_found(self, recipient, name, found_report_id):
        if not isinstance(found_report_id, str) or not re.fullmatch(r'[0-9a-f]{32}', found_report_id):
            raise MailDeliveryError('No se pudo preparar el correo')
        link = self.base_url+'/app?object='+found_report_id
        self._send(self._message(recipient, name, 'Hay una posible coincidencia para tu objeto perdido',
            'Encontramos un reporte de un objeto encontrado que podría corresponder a tu pérdida. '
            'Es una sugerencia de similitud; la propiedad requiere verificación humana.\n\n'
            'Inicia sesión con tu cuenta para revisar el objeto:\n'+link+'\n\n'
            'Si crees que es tuyo, selecciona «Creo que es mío» y aporta un detalle privado. '
            'El personal responsable revisará la reclamación y registrará la entrega. '
            'No respondas a este correo con contraseñas ni pruebas de propiedad.'))

    def send_claim_approved(self, recipient, name, claim_id, report_title, pickup_instructions=None):
        if not isinstance(claim_id, str) or not re.fullmatch(r'[0-9a-f]{32}', claim_id):
            raise MailDeliveryError('No se pudo preparar el correo')
        title = (report_title if isinstance(report_title, str) else 'tu objeto').replace('\r', ' ').replace('\n', ' ').strip()[:120] or 'tu objeto'
        code = '#'+claim_id[:8].upper()
        link = self.base_url+'/app?view=claims&claim='+claim_id
        details = ''
        if isinstance(pickup_instructions, str):
            cleaned = pickup_instructions.replace('\r\n', '\n').replace('\r', '\n').strip()[:600]
            if cleaned:
                details = f'Instrucciones de retiro:\n{cleaned}\n\n'
        if not details:
            details = 'Coordina el retiro con el personal responsable del campus presentando tu identificación y tu código de solicitud.\n\n'
        self._send(self._message(recipient, name, 'Tu reclamación fue aprobada · DóndeQuedó',
            f'¡Buenas noticias! El personal responsable aprobó tu reclamación sobre «{title}».\n\n'
            f'Código de solicitud: {code}\n\n'
            f'{details}'
            f'Puedes consultar los detalles en tu cuenta:\n{link}\n\n'
            'No respondas a este correo con contraseñas ni pruebas privadas de propiedad.'))

    def send_reunion_thanks(self, recipient, name, claim_id, report_title):
        if not isinstance(claim_id, str) or not re.fullmatch(r'[0-9a-f]{32}', claim_id):
            raise MailDeliveryError('No se pudo preparar el correo')
        title = (report_title if isinstance(report_title, str) else 'tu objeto').replace('\r', ' ').replace('\n', ' ').strip()[:120] or 'tu objeto'
        code = '#'+claim_id[:8].upper()
        link = self.base_url+'/app?view=claims&claim='+claim_id
        self._send(self._message(recipient, name, '¡Qué alegría! Tu objeto volvió contigo · DóndeQuedó',
            f'¡Nos alegra muchísimo saber que «{title}» ya está de vuelta contigo y que se pudieron reencontrar!\n\n'
            'Gracias por usar DóndeQuedó y por ser parte de una comunidad universitaria que cuida lo que importa. '
            'Cada objeto tiene una historia, y nos hace muy felices haber ayudado a cerrar la tuya con éxito.\n\n'
            f'Tu caso ({code}) quedó cerrado como devuelto. Puedes consultar el historial en tu cuenta:\n{link}\n\n'
            '¡Gracias por confiar en nosotros!'))

    def flush(self, timeout=15):
        """Solo operación local de administración/pruebas, nunca un endpoint público."""
        with self._lock:
            futures = list(self._futures)
        return all(future.result(timeout=timeout) for future in futures)

    def close(self, wait=True):
        with self._lock:
            self._closed = True
        if self._executor is not None:
            self._executor.shutdown(wait=wait)
