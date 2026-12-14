"""ASGI production entry point; fixed public origin, private persistent state.

Run behind a TLS reverse proxy preserving Host. Forwarded headers are never
used for authentication, origins, cookies or generated links.
"""
import asyncio
import io
from ipaddress import ip_address
import os
from email.message import Message
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit

MAX_BODY = 6 * 1024 * 1024


def validate_public_origin(value, *, allow_local=False):
    if not isinstance(value, str) or any(ord(c) <= 32 for c in value):
        raise ValueError('DQ_PUBLIC_ORIGIN debe ser un origen HTTPS fijo')
    p = urlsplit(value)
    try:
        p.port
    except ValueError:
        raise ValueError('Puerto del origen público inválido') from None
    local = allow_local is True and p.scheme == 'http' and p.hostname in ('127.0.0.1', 'localhost', '::1')
    if ((p.scheme != 'https' and not local) or not p.hostname or p.username or p.password
            or p.path not in ('', '/') or p.query or p.fragment or p.netloc != p.netloc.lower()):
        raise ValueError('DQ_PUBLIC_ORIGIN debe ser un origen HTTPS sin ruta ni credenciales')
    return value.rstrip('/')


def trusted_proxy_ips(value):
    """Only exact socket-peer IP literals; never CIDRs, hostnames or wildcards."""
    if not isinstance(value, str):
        raise ValueError('DQ_TRUSTED_PROXY_IPS debe contener IPs literales separadas por comas')
    if not value.strip():
        return frozenset()
    try:
        values = value.split(',')
        if any(not v.strip() or '%' in v for v in values):
            raise ValueError()
        return frozenset(str(ip_address(v.strip())) for v in values)
    except ValueError:
        raise ValueError('DQ_TRUSTED_PROXY_IPS solo admite IPs literales exactas') from None


def configured_public_origin(*, allow_local=False):
    railway_domain = os.environ.get('RAILWAY_PUBLIC_DOMAIN', '')
    value = (os.environ.get('DQ_PUBLIC_ORIGIN') or os.environ.get('RENDER_EXTERNAL_URL')
             or ('https://'+railway_domain if railway_domain else ''))
    return validate_public_origin(value, allow_local=allow_local)


class HandlerApplication:
    """Bounded ASGI transport for the existing synchronous route implementation."""
    def __init__(self, handler, close=None, *, trusted_proxies=()):
        self.handler = handler
        self.close = close
        self.trusted_proxies = trusted_proxy_ips(','.join(trusted_proxies))

    def client_address(self, scope, headers):
        peer = scope.get('client') or ('unknown', 0)
        try:
            peer_ip = str(ip_address(peer[0]))
        except ValueError:
            return peer
        if peer_ip not in self.trusted_proxies:
            return peer  # Caller-supplied proxy headers cannot select rate-limit keys.
        values = [value for key, value in headers if key.lower() == b'x-dq-client-ip']
        if len(values) != 1:
            raise ValueError('Proxy confiable sin una IP de cliente única')
        try:
            raw = values[0].decode('ascii')
            if '%' in raw:
                raise ValueError()
            address = str(ip_address(raw))
        except (ValueError, UnicodeError):
            raise ValueError('IP de cliente delegada inválida') from None
        return address, peer[1]

    def dispatch(self, scope, headers, body):
        handler = self.handler.__new__(self.handler)
        handler.command = scope['method']
        handler.path = scope.get('raw_path', scope['path'].encode()).decode('ascii')
        if scope.get('query_string'):
            handler.path += '?' + scope['query_string'].decode('ascii')
        handler.headers = Message()
        for key, value in headers:
            handler.headers[key.decode('ascii')] = value.decode('latin-1')
        handler.rfile = io.BytesIO(body)
        handler.wfile = io.BytesIO()
        handler.server = SimpleNamespace(server_port=scope.get('server', ('', 8766))[1])
        handler.client_address = scope.get('client') or ('unknown', 0)
        status, response_headers = [500], []
        handler.send_response = lambda code, message=None: status.__setitem__(0, code)
        handler.send_header = lambda key, value: response_headers.append((key.lower().encode('ascii'), value.encode('latin-1')))
        handler.end_headers = lambda: None
        handler.dispatch()
        return status[0], response_headers, handler.wfile.getvalue()

    async def __call__(self, scope, receive, send):
        if scope['type'] == 'lifespan':
            while True:
                event = await receive()
                if event['type'] == 'lifespan.startup':
                    await send({'type': 'lifespan.startup.complete'})
                elif event['type'] == 'lifespan.shutdown':
                    if self.close:
                        await asyncio.to_thread(self.close)
                    await send({'type': 'lifespan.shutdown.complete'})
                    return
        if scope['type'] != 'http':
            return
        headers = scope.get('headers', [])
        # Reject ambiguous framing, duplicate security headers and noncanonical
        # lengths before allocating a body or invoking account/domain services.
        names = [key.lower() for key, _ in headers]
        guarded = (b'host', b'origin', b'content-length', b'cookie', b'x-csrf-token', b'x-dq-client-ip', b'x-dq-ai-consent')
        invalid = any(names.count(key) > 1 for key in guarded)
        lengths = [value for key, value in headers if key.lower() == b'content-length']
        size = None
        if lengths:
            if len(lengths[0]) > 10 or not lengths[0].isdigit():
                invalid = True
            else:
                size = int(lengths[0])
        if invalid or b'transfer-encoding' in names:
            return await self.reject(send, 400)
        if size is not None and size > MAX_BODY:
            return await self.reject(send, 413)
        try:
            scope = dict(scope, client=self.client_address(scope, headers))
        except ValueError:
            return await self.reject(send, 400)
        body = bytearray()
        deadline = asyncio.get_running_loop().time() + 30
        while True:
            try:
                event = await asyncio.wait_for(receive(), timeout=max(0, deadline - asyncio.get_running_loop().time()))
            except asyncio.TimeoutError:
                return await self.reject(send, 408)
            if event['type'] == 'http.disconnect':
                return
            body.extend(event.get('body', b''))
            if len(body) > MAX_BODY:
                return await self.reject(send, 413)
            if not event.get('more_body', False):
                break
        if size is not None and size != len(body):
            return await self.reject(send, 400)
        try:
            status, response_headers, raw = await asyncio.to_thread(self.dispatch, scope, headers, bytes(body))
        except Exception:
            return await self.reject(send, 500)
        await send({'type': 'http.response.start', 'status': status, 'headers': response_headers})
        await send({'type': 'http.response.body', 'body': raw})

    @staticmethod
    async def reject(send, status):
        raw = b'{"error":"Solicitud no permitida"}'
        await send({'type': 'http.response.start', 'status': status, 'headers': [
            (b'content-type', b'application/json'), (b'cache-control', b'no-store'),
            (b'content-length', str(len(raw)).encode()), (b'x-content-type-options', b'nosniff')]})
        await send({'type': 'http.response.body', 'body': raw})


def create_application():
    from .app_server import WEB, make_app_handler
    from .auth import AuthStore
    from .mailer import Mailer
    from .matching import MatchingService
    from .media import MediaStore
    from .oauth import OAuthStore
    from .service import Service
    mode = os.environ.get('DQ_DEPLOY_MODE', 'production')
    if mode not in ('production', 'local'):
        raise ValueError('DQ_DEPLOY_MODE inválido')
    proxies = trusted_proxy_ips(os.environ.get('DQ_TRUSTED_PROXY_IPS', ''))
    origin = configured_public_origin(allow_local=mode == 'local')
    if os.environ.get('DQ_BASE_URL', origin).rstrip('/') != origin:
        raise ValueError('DQ_BASE_URL debe coincidir con DQ_PUBLIC_ORIGIN')
    raw_data = Path(os.environ.get('DQ_DATA_DIR', '/data'))
    data = raw_data.resolve()
    if (not raw_data.is_absolute() or data.is_relative_to(WEB.resolve())
            or data.is_relative_to((WEB.parent / 'demo_web').resolve()) or data == Path('/')):
        raise ValueError('DQ_DATA_DIR debe ser un directorio privado fuera de web')
    data.mkdir(parents=True, exist_ok=True, mode=0o700)
    data.chmod(0o700)
    # Mailbox is fixed under the same private data volume in production.
    os.environ['DQ_MAILBOX_DIR'] = str(data / 'private-mailbox')
    os.umask(0o077)
    database_url=os.environ.get('DQ_DATABASE_URL','')
    railway=bool(os.environ.get('RAILWAY_ENVIRONMENT_ID'))
    cloud=os.environ.get('RENDER')=='true' or railway
    from .database import is_postgres
    if (cloud and not database_url) or (database_url and not is_postgres(database_url)):
        raise ValueError('La nube requiere DQ_DATABASE_URL; no se permite SQLite efímero')
    service = Service(database_url or data / 'app.sqlite3')
    if not database_url:
        (data / 'app.sqlite3').chmod(0o600)
    auth = AuthStore(service)
    object_store=None
    if os.environ.get('DQ_STORAGE_BACKEND')=='supabase':
        from .cloud_storage import SupabasePhotos
        object_store=SupabasePhotos(os.environ.get('DQ_SUPABASE_URL',''),
            os.environ.get('DQ_SUPABASE_SERVICE_ROLE_KEY',''),os.environ.get('DQ_SUPABASE_BUCKET','dondequedo-photos'))
    elif cloud:
        raise ValueError('La nube requiere almacenamiento privado Supabase')
    media = MediaStore(service, data / 'private-photos',object_store=object_store)
    mailer = Mailer.from_env(base_urlfallback=origin, service=service if database_url else None)
    oauth = OAuthStore(auth, base_url=origin)
    cloud_model=None
    if os.environ.get('DQ_AI_PROVIDER')=='groq':
        from .cloud_ai import GroqModel
        cloud_model=GroqModel(os.environ.get('DQ_GROQ_API_KEY',''),os.environ.get('DQ_GROQ_MODEL','qwen/qwen3.8-27b'))
    elif os.environ.get('DQ_AI_PROVIDER')=='gemini-demo':
        from .cloud_ai import GeminiDemoModel
        cloud_model=GeminiDemoModel(os.environ.get('DQ_GEMINI_API_KEY',''),os.environ.get('DQ_GEMINI_MODEL','gemini-3.5-flash-lite'))
    elif cloud:
        raise ValueError('La nube requiere un proveedor de IA en la nube')
    matching = MatchingService(service, media, cloud_model=cloud_model, model=os.environ.get('DQ_MODEL', 'gemma3:4b'),
        ollama_url=os.environ.get('DQ_OLLAMA_URL', 'http://127.0.0.1:11434'),
        allow_container_ollama=os.environ.get('DQ_OLLAMA_ALLOW_CONTAINER') == '1', mailer=mailer)
    def close():
        matching.close()
        mailer.close()
    return HandlerApplication(make_app_handler(service, auth, media, matching, mailer, oauth,
                                               public_origin=origin, local_deployment=mode == 'local',
                                               healthcheck_hosts=('healthcheck.railway.app',) if railway else ()), close, trusted_proxies=proxies)


def main():
    import uvicorn
    # One process: SQLite writes, in-process bounded model queue and SMTP queue.
    uvicorn.run(create_application(), host='0.0.0.0', port=int(os.environ.get('PORT', '8766')),
                proxy_headers=False, access_log=False, server_header=False,
                workers=1, limit_concurrency=32, timeout_keep_alive=5,
                h11_max_incomplete_event_size=16384)


if __name__ == '__main__':
    main()
