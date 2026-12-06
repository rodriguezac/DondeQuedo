"""Web de demostración local con actores ficticios. No publicar este servidor."""
import os
import secrets
from datetime import datetime
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from .server import make_handler
from .service import Service

ACTORS = {
    'student': {'id': 'student-demo', 'role': 'member'},
    'finder': {'id': 'finder-demo', 'role': 'member'},
    'custodian': {'id': 'custodian-demo', 'role': 'custodian'},
}
WEB = Path(__file__).parent / 'demo_web'


def seed(service):
    with service.connection() as db:
        if db.execute('SELECT count(*) FROM reports').fetchone()[0]:
            return
    today = datetime.now(ZoneInfo('America/Panama')).date().isoformat()
    examples = [
        ('found', 'Botella térmica azul', 'Botella metálica azul con tapa negra. Se encontró en una mesa de estudio.', 'Botellas', 'Biblioteca central'),
        ('found', 'Audífonos inalámbricos', 'Audífonos negros dentro de su estuche. Encontrados después de clase.', 'Tecnología', 'Edificio 3 · Aula 204'),
        ('lost', 'Cuaderno de cálculo', 'Cuaderno verde de espiral con apuntes de integrales y una etiqueta en la portada.', 'Libros y útiles', 'Edificio 1 · Planta baja'),
        ('found', 'Juego de llaves', 'Tres llaves metálicas con un llavero circular rojo.', 'Llaves', 'Cafetería'),
        ('lost', 'Mochila gris', 'Mochila gris de dos compartimentos con una botella en el bolsillo lateral.', 'Bolsos', 'Parada del campus'),
        ('found', 'Libro de programación', 'Libro de programación con notas adhesivas de colores entre las páginas.', 'Libros y útiles', 'Laboratorio de informática'),
    ]
    first = None
    for kind, title, description, category, location in examples:
        report = service.create_report(ACTORS['finder' if kind == 'found' else 'student'],
            dict(kind=kind, title=title, description=description, category=category, location=location, event_date=today))
        first = first or report
    service.create_claim(ACTORS['student'], first['id'], {'evidence': 'Dato ficticio de demo: iniciales AR bajo la base.'})


def make_demo_handler(service):
    credentials = {role: 'Bearer '+secrets.token_urlsafe(32) for role in ACTORS}
    Base = make_handler(service, {credentials[key]: actor for key, actor in ACTORS.items()})
    class DemoHandler(Base):
        def dispatch(self):
            port = self.server.server_port
            hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
            if self.headers.get('Host') not in hosts:
                return self.respond(403, {'error': 'Demo disponible solo en localhost'})
            if self.command == 'POST':
                origin = self.headers.get('Origin')
                if origin and origin not in {'http://'+host for host in hosts}:
                    return self.respond(403, {'error': 'Origen no permitido'})
                if self.headers.get('Sec-Fetch-Site') == 'cross-site':
                    return self.respond(403, {'error': 'Origen no permitido'})
            path = urlsplit(self.path).path
            files = {'/': ('home.html','text/html; charset=utf-8'),
                     '/app': ('index.html','text/html; charset=utf-8'),
                     '/home.css': ('home.css','text/css; charset=utf-8'),
                     '/home.js': ('home.js','text/javascript; charset=utf-8'),
                     '/assets/hero-objects.png': ('assets/hero-objects.png','image/png'),
                     '/app.js': ('app.js','text/javascript; charset=utf-8'),
                     '/styles.css': ('styles.css','text/css; charset=utf-8')}
            if self.command == 'GET' and path in files:
                filename, content_type = files[path]
                raw = (WEB / filename).read_bytes()
                self.send_response(200)
                self.send_header('Content-Type', content_type)
                self.send_header('Content-Length', str(len(raw)))
                self.send_header('Cache-Control', 'no-store')
                self.send_header('X-Content-Type-Options', 'nosniff')
                self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'self'")
                self.end_headers()
                self.wfile.write(raw)
                return
            role = self.headers.get('X-Demo-Role', 'student')
            if role not in ACTORS:
                return self.respond(400, {'error': 'Perfil de demostración desconocido'})
            if self.headers.get('Authorization') is not None:
                del self.headers['Authorization']
            self.headers['Authorization'] = credentials[role]
            return super().dispatch()
        do_GET = dispatch
        do_POST = dispatch
    return DemoHandler


def main():
    db = Path(os.environ.get('CAMPUS_DEMO_DATABASE', 'var/demo-web.sqlite3'))
    db.parent.mkdir(parents=True, exist_ok=True)
    service = Service(db)
    seed(service)
    server = ThreadingHTTPServer(('127.0.0.1', int(os.environ.get('CAMPUS_DEMO_PORT', '8767'))), make_demo_handler(service))
    print(f'DóndeQuedó — demo web: http://127.0.0.1:{server.server_port}', flush=True)
    print('Solo local. Datos ficticios, perfiles simulados, IA pendiente.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == '__main__':
    main()
