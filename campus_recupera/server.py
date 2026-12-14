"""API local de desarrollo; no incluye autenticación de producción."""
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from .service import DomainError, Service


def make_handler(service, tokens):
    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, body):
            raw = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            for key, value in [('Content-Type', 'application/json; charset=utf-8'),
                               ('Content-Length', str(len(raw))), ('Cache-Control', 'no-store'),
                               ('X-Content-Type-Options', 'nosniff')]:
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(raw)

        def body(self):
            if self.headers.get('Transfer-Encoding'):
                raise DomainError('Transfer-Encoding no soportado')
            try:
                size = int(self.headers.get('Content-Length', '0'))
            except ValueError:
                raise DomainError('Content-Length inválido')
            if not 0 < size <= 32768:
                raise DomainError('Cuerpo requerido; máximo 32 KiB', 413)
            if self.headers.get_content_type() != 'application/json':
                raise DomainError('Usa Content-Type application/json', 415)
            try:
                payload = json.loads(self.rfile.read(size))
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise DomainError('JSON inválido')
            if not isinstance(payload, dict):
                raise DomainError('Se requiere un objeto JSON')
            return payload

        def dispatch(self):
            try:
                url = urlsplit(self.path)
                if self.command == 'GET' and url.path == '/health':
                    return self.respond(200, {'status': 'ok', 'iteration': 1, 'ai_enabled': False})
                actor = tokens.get(self.headers.get('Authorization', ''))
                if actor is None:
                    raise DomainError('Credencial de desarrollo requerida', 401)
                if url.path == '/api/reports':
                    if self.command == 'GET':
                        qs = parse_qs(url.query, keep_blank_values=True)
                        return self.respond(200, service.reports_page(**{k:qs[k][0] for k in ('page','page_size','snapshot','kind','category','q','location','status') if k in qs}))
                    if self.command == 'POST':
                        return self.respond(201, service.create_report(actor, self.body()))
                if self.command == 'GET' and url.path == '/api/claims':
                    return self.respond(200, {'items': service.list_claims(actor)})
                match = re.fullmatch(r'/api/reports/([a-f0-9]{32})(/claims)?', url.path)
                if match:
                    report_id, suffix = match.groups()
                    if self.command == 'GET' and not suffix:
                        return self.respond(200, service.get_report(report_id))
                    if self.command == 'POST' and suffix:
                        return self.respond(201, service.create_claim(actor, report_id, self.body()))
                match = re.fullmatch(r'/api/claims/([a-f0-9]{32})(/(review|return))?', url.path)
                if match:
                    claim_id, _, action = match.groups()
                    if self.command == 'GET' and action is None:
                        return self.respond(200, service.get_claim(actor, claim_id))
                    if self.command == 'POST' and action == 'review':
                        return self.respond(200, service.review_claim(actor, claim_id, self.body().get('decision')))
                    if self.command == 'POST' and action == 'return':
                        return self.respond(200, service.return_object(actor, claim_id))
                raise DomainError('Ruta o método no disponible', 404)
            except DomainError as error:
                self.respond(error.status, {'error': str(error)})
            except Exception:
                self.respond(500, {'error': 'Error interno del servidor'})
        do_GET = dispatch
        do_POST = dispatch
        def log_message(self, format, *args):
            pass  # No registrar credenciales ni evidencia privada.
    return Handler


def main():
    names = ('CAMPUS_STUDENT_TOKEN', 'CAMPUS_FINDER_TOKEN', 'CAMPUS_CUSTODIAN_TOKEN')
    secrets = [os.environ.get(name, '') for name in names]
    if any(len(token) < 24 for token in secrets) or len(set(secrets)) != 3:
        raise SystemExit('Configura tres tokens distintos de al menos 24 caracteres: '+', '.join(names))
    actors = [{'id': 'student-demo', 'role': 'member'}, {'id': 'finder-demo', 'role': 'member'},
              {'id': 'custodian-demo', 'role': 'custodian'}]
    tokens = {
        'Bearer '+token: actor for token, actor in zip(secrets, actors)}
    database = Path(os.environ.get('CAMPUS_DATABASE', 'var/campus.sqlite3'))
    database.parent.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', int(os.environ.get('CAMPUS_PORT', '8765'))),
                                make_handler(Service(database), tokens))
    print(f'DóndeQuedó API local: http://127.0.0.1:{server.server_port} (Ctrl+C para detener)')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == '__main__':
    main()
