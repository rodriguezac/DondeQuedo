"""Aplicación local con cuentas persistentes, medios privados y MCP/IA."""
import argparse
import hmac
import json
import re
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from .auth import AuthStore
from .media import MediaStore
from .matching import MatchingService
from .notifications import NotificationStore
from .mailer import Mailer
from .oauth import OAuthStore
from .service import DomainError, Service

WEB = Path(__file__).parent / 'web'
COOKIE = 'dq_session'
STATIC = {'/': ('home.html','text/html'), '/app': ('index.html','text/html'),
          '/login': ('auth.html','text/html'),
          '/forgot-password': ('account.html','text/html'),
          '/reset-password': ('account.html','text/html'),
          '/verify-email': ('account.html','text/html')}
for name in ('home.css','home.js','styles.css','app.js','auth.css','auth.js','account.js','password-ui.js','lifecycle.js','lifecycle.css','navigation.js','navigation.css'):
    STATIC['/'+name] = (name, 'text/css' if name.endswith('.css') else 'text/javascript')
STATIC['/accessibility.js'] = ('accessibility.js','text/javascript')
STATIC['/accessibility.css'] = ('accessibility.css','text/css')
STATIC['/a11y-audit.js'] = ('a11y-audit.js','text/javascript')
STATIC['/a11y/axe.min.js'] = ('a11y/axe.min.js','text/javascript')
STATIC['/assets/hero-objects.png'] = ('assets/hero-objects.png','image/png')


def make_app_handler(service, auth, media, matching, mailer=None, oauth=None, *, public_origin=None, local_deployment=False, healthcheck_hosts=()):
    notifications = NotificationStore(service)
    if public_origin is not None:
        from .deployment import validate_public_origin
        public_origin = validate_public_origin(public_origin, allow_local=local_deployment)
    secure_cookie = "; Secure" if public_origin and public_origin.startswith("https://") else ""
    class Handler(BaseHTTPRequestHandler):
        def send(self, status, body, mime='application/json; charset=utf-8', cookie=None):
            raw = json.dumps(body, ensure_ascii=False).encode() if isinstance(body, (dict,list)) else body
            self.send_response(status)
            for k,v in [('Content-Type',mime),('Content-Length',str(len(raw))),
                        ('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),
                        ('Referrer-Policy','no-referrer'),('X-Frame-Options','DENY'),
                        ('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")]:
                self.send_header(k,v)
            if secure_cookie:
                self.send_header('Strict-Transport-Security','max-age=31536000')
            if cookie:
                self.send_header('Set-Cookie',cookie+secure_cookie)
            self.end_headers()
            self.wfile.write(raw)

        def redirect(self, location, cookies=()):
            self.send_response(302)
            self.send_header('Location',location)
            self.send_header('Content-Length','0')
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            if secure_cookie:
                self.send_header('Strict-Transport-Security','max-age=31536000')
            for value in cookies:
                self.send_header('Set-Cookie',value+secure_cookie)
            self.end_headers()

        def token(self):
            try:
                cookies = SimpleCookie(self.headers.get('Cookie',''))
                return cookies[COOKIE].value if COOKIE in cookies else ''
            except Exception:
                return ''

        def body(self, limit=32768, binary=False):
            if self.headers.get('Transfer-Encoding'):
                raise DomainError('Transfer-Encoding no soportado')
            try:
                size = int(self.headers.get('Content-Length','0'))
            except ValueError:
                raise DomainError('Content-Length inválido')
            if not 0 < size <= limit:
                raise DomainError('Tamaño del cuerpo no permitido',413)
            raw = self.rfile.read(size)
            if binary:
                return raw
            if self.headers.get_content_type() != 'application/json':
                raise DomainError('Usa application/json',415)
            try:
                result = json.loads(raw)
            except (ValueError,UnicodeError):
                raise DomainError('JSON inválido')
            if not isinstance(result,dict):
                raise DomainError('Se requiere un objeto JSON')
            return result

        def report(self, actor, report):
            with service.connection() as db:
                row = db.execute('SELECT reporter_id FROM reports WHERE id=?',(report['id'],)).fetchone()
            return dict(report,photos=media.list_for_report(actor,report['id']),
                        can_manage=actor['role']=='custodian' or row['reporter_id']==actor['id'])

        def claim(self, actor, item):
            return dict(item,report_photos=media.list_for_report(actor,item['report_id']))

        def dispatch(self):
            try:
                host = self.headers.get('Host','')
                url = urlsplit(self.path)
                path = url.path
                allowed = {urlsplit(public_origin).netloc} if public_origin else {f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'}
                if self.command == 'GET' and path == '/health':
                    allowed.update(healthcheck_hosts)
                if host not in allowed:
                    raise DomainError('Host no permitido',403)
                if self.command == 'POST':
                    if self.headers.get('Origin') != (public_origin or 'http://'+host) or self.headers.get('Sec-Fetch-Site') == 'cross-site':
                        raise DomainError('Origen no permitido',403)
                if self.command == 'GET' and path == '/health':
                    return self.send(200,{'status':'ok','authentication':'sessions','ai_configured':True})
                if self.command == 'GET' and path in STATIC:
                    filename,mime = STATIC[path]
                    return self.send(200,(WEB/filename).read_bytes(),mime+'; charset=utf-8' if mime.startswith('text/') else mime)
                m = re.fullmatch(r'/api/auth/oauth/(google|microsoft)/(start|callback)',path)
                if m and self.command == 'GET':
                    if not oauth:
                        raise DomainError('Los accesos externos requieren configuración',503)
                    provider,action=m.groups()
                    qs=parse_qs(url.query)
                    actor=None
                    try:
                        actor=auth.resolve(self.token())['user']
                    except DomainError:
                        pass
                    if action=='start':
                        linking=qs.get('link',[''])[0]=='1'
                        if linking and actor is None:
                            raise DomainError('Inicia sesión para vincular tu cuenta',401)
                        result=oauth.begin(provider,actor['id'] if linking else None,self.token() if linking else None)
                        return self.redirect(result['url'],[f'dq_oauth={result["browser_token"]}; Path=/api/auth/oauth/; HttpOnly; SameSite=Lax; Max-Age=600'])
                    try:
                        cookie=SimpleCookie(self.headers.get('Cookie',''))
                        browser_token=cookie['dq_oauth'].value if 'dq_oauth' in cookie else ''
                        result=oauth.complete(provider,qs.get('state',[''])[0],browser_token,qs.get('code',[''])[0],actor)
                        return self.redirect('/app',[f'{COOKIE}={result["token"]}; Path=/; HttpOnly; SameSite=Strict; Max-Age=43200','dq_oauth=; Path=/api/auth/oauth/; HttpOnly; SameSite=Lax; Max-Age=0'])
                    except DomainError:
                        return self.redirect('/login?oauth_error=1',['dq_oauth=; Path=/api/auth/oauth/; HttpOnly; SameSite=Lax; Max-Age=0'])
                if self.command == 'GET' and path == '/api/auth/config':
                    return self.send(200,{'mail':mailer.public_status() if mailer else {'transport':'disabled','external_delivery':False},
                        'providers':oauth.status() if oauth else {'google':False,'microsoft':False}})
                if self.command == 'POST' and path in ('/api/auth/forgot-password','/api/auth/reset-password','/api/auth/verify-email'):
                    data = self.body()
                    if path.endswith('/reset-password') and data.get('password') != data.get('password_confirmation'):
                        raise DomainError('Las contraseñas no coinciden')
                    if path.endswith('/forgot-password'):
                        if not mailer:
                            raise DomainError('El servicio de correo no está configurado',503)
                        return self.send(200,auth.request_password_reset(data.get('email'),mailer,self.client_address[0]))
                    if path.endswith('/reset-password'):
                        return self.send(200,auth.reset_password(data.get('token'),data.get('password')),
                            cookie=f'{COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0')
                    auth.confirm_email(data.get('token'))
                    return self.send(200,{'ok':True,'message':'Correo verificado. Ya puedes volver a tu cuenta.'})
                if self.command == 'POST' and path in ('/api/auth/register','/api/auth/login'):
                    data = self.body()
                    if path.endswith('register'):
                        if not isinstance(data.get('password_confirmation'),str) or data.get('password') != data['password_confirmation']:
                            raise DomainError('Las contraseñas no coinciden')
                        auth.register(data)
                    session = auth.login(data.get('email'),data.get('password'),self.client_address[0])
                    if path.endswith('register') and mailer:
                        auth.request_email_verification(session['user'],mailer,self.client_address[0])
                    cookie = f'{COOKIE}={session["token"]}; Path=/; HttpOnly; SameSite=Strict; Max-Age=43200'
                    return self.send(201 if path.endswith('register') else 200,
                                     {k:session[k] for k in ('user','csrf_token')},cookie=cookie)
                session = auth.resolve(self.token())
                actor = session['user']
                csrf = self.headers.get('X-CSRF-Token','')
                if self.command == 'POST' and (not csrf.isascii() or len(csrf) > 128 or not hmac.compare_digest(csrf,session['csrf_token'])):
                    raise DomainError('Sesión inválida; recarga la página',403)
                if self.command == 'GET' and path == '/api/auth/me':
                    return self.send(200,session)
                if self.command == 'POST' and path == '/api/auth/request-verification':
                    if not mailer:
                        raise DomainError('El servicio de correo no está configurado',503)
                    return self.send(200,auth.request_email_verification(actor,mailer,self.client_address[0]))
                if self.command == 'GET' and path == '/api/notifications':
                    qs = parse_qs(url.query, keep_blank_values=True)
                    return self.send(200,notifications.list(actor, **{k:qs[k][0] for k in ('page','page_size','snapshot') if k in qs}))
                m = re.fullmatch(r'/api/notifications/([a-f0-9]{32})/read',path)
                if self.command == 'POST' and m:
                    return self.send(200,notifications.mark_read(actor,m[1]))
                m = re.fullmatch(r'/api/notifications/([a-f0-9]{32})/(dismiss|restore)',path)
                if self.command == 'POST' and m:
                    return self.send(200,notifications.set_dismissed(actor,m[1],dismissed=m[2]=='dismiss'))
                if self.command == 'GET' and path == '/api/metrics':
                    return self.send(200,service.metrics(actor))
                if self.command == 'POST' and path == '/api/report-links':
                    data = self.body()
                    return self.send(201,service.link_reports(actor,data.get('lost_report_id'),data.get('found_report_id')))
                m = re.fullmatch(r'/api/claims/([a-f0-9]{32})/recovery-candidates',path)
                if self.command == 'GET' and m:
                    return self.send(200,{'items':service.recovery_candidates(actor,m[1])})
                if self.command == 'POST' and path == '/api/auth/logout':
                    auth.logout(self.token())
                    return self.send(200,{'ok':True},cookie=f'{COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0')
                if self.command == 'POST' and path == '/api/auth/profile':
                    if actor['role']=='custodian':
                        raise DomainError('El perfil de personal se administra fuera de la web',403)
                    return self.send(200,{'user':auth.update_profile(actor['id'],self.body().get('profile'))})
                if self.command == 'GET' and path in ('/api/reports', '/api/me/reports'):
                    qs = parse_qs(url.query, keep_blank_values=True)
                    options = {k:qs[k][0] for k in ('page','page_size','snapshot','kind','category','q','location','status') if k in qs}
                    if path == '/api/me/reports':
                        options['reporter_id'] = actor['id']
                    result = service.reports_page(**options)
                    result['items'] = [self.report(actor,r) for r in result['items']]
                    return self.send(200,result)
                if path == '/api/reports' and self.command == 'POST':
                    return self.send(201,self.report(actor,service.create_report(actor,self.body())))
                if self.command == 'GET' and path == '/api/ai/status':
                    return self.send(200,matching.status())
                m = re.fullmatch(r'/api/photos/([a-f0-9]{32})',path)
                if m and self.command == 'GET':
                    raw,mime = media.read(actor,m[1])
                    return self.send(200,raw,mime)
                m = re.fullmatch(r'/api/match-runs/([a-f0-9]{32})',path)
                if m and self.command == 'GET':
                    return self.send(200,matching.get_run(actor,m[1]))
                m = re.fullmatch(r'/api/reports/([a-f0-9]{32})/photos/([a-f0-9]{32})/delete',path)
                if m and self.command == 'POST':
                    return self.send(200,media.delete(actor,m[1],m[2]))
                m = re.fullmatch(r'/api/reports/([a-f0-9]{32})(?:/(claims|photos|match-runs|matches|edit))?',path)
                if m:
                    report_id,action = m.groups()
                    if self.command == 'GET' and action is None:
                        return self.send(200,self.report(actor,service.get_report(report_id)))
                    if self.command == 'POST' and action == 'edit':
                        return self.send(200,self.report(actor,service.update_report(actor,report_id,self.body())))
                    if self.command == 'GET' and action == 'photos':
                        return self.send(200,{'items':media.list_for_report(actor,report_id)})
                    if self.command == 'POST' and action == 'photos':
                        return self.send(201,media.upload(actor,report_id,self.body(6*1024*1024,True),self.headers.get_content_type(),ai_consent=self.headers.get('X-DQ-AI-Consent')=='true'))
                    if self.command == 'POST' and action == 'claims':
                        return self.send(201,service.create_claim(actor,report_id,self.body()))
                    if self.command == 'POST' and action == 'match-runs':
                        if getattr(matching,'cloud_model',None) and self.body().get('cloud_ai_consent') is not True:
                            raise DomainError('Confirma el análisis con IA en la nube antes de continuar')
                        return self.send(202,matching.start(actor,report_id))
                    if self.command == 'GET' and action == 'matches':
                        return self.send(200,matching.for_report(actor,report_id))
                if self.command == 'GET' and path == '/api/claims':
                    return self.send(200,{'items':[self.claim(actor,item) for item in service.list_claims(actor)]})
                m = re.fullmatch(r'/api/claims/([a-f0-9]{32})(?:/(review|return))?',path)
                if m:
                    claim_id,action = m.groups()
                    if self.command == 'GET' and not action:
                        return self.send(200,self.claim(actor,service.get_claim(actor,claim_id)))
                    if self.command == 'POST' and action == 'review':
                        body = self.body()
                        result = service.review_claim(actor,claim_id,body.get('decision'),body.get('pickup_instructions'))
                        if mailer and result.get('status') == 'approved' and result.get('claimant_email'):
                            try:
                                mailer.send_claim_approved(
                                    result['claimant_email'],result.get('claimant_name',''),
                                    result['id'],result.get('report_title',''),result.get('pickup_instructions'))
                            except Exception:
                                pass
                        return self.send(200,self.claim(actor,result))
                    if self.command == 'POST' and action == 'return':
                        result = service.return_object(actor,claim_id)
                        if mailer and result.get('status') == 'returned' and result.get('claimant_email'):
                            try:
                                mailer.send_reunion_thanks(
                                    result['claimant_email'],result.get('claimant_name',''),
                                    result['id'],result.get('report_title',''))
                            except Exception:
                                pass
                        return self.send(200,self.claim(actor,result))
                raise DomainError('Ruta o método no disponible',404)
            except DomainError as error:
                self.send(error.status,{'error':str(error)})
            except Exception:
                self.send(500,{'error':'Error interno del servidor'})

        do_GET = dispatch
        do_POST = dispatch
        def log_message(self,*args):
            pass
    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--database',default='var/app.sqlite3')
    parser.add_argument('--photos',default='var/private-photos')
    parser.add_argument('--port',type=int,default=8765)
    args = parser.parse_args()
    Path(args.database).parent.mkdir(parents=True,exist_ok=True)
    service = Service(args.database)
    Path(args.database).chmod(0o600)
    auth = AuthStore(service)
    media = MediaStore(service,args.photos)
    mailer = Mailer.from_env(base_urlfallback=f'http://127.0.0.1:{args.port}')
    matching = MatchingService(service,media,mailer=mailer)
    oauth = OAuthStore(auth,base_url=mailer.base_url)
    server = ThreadingHTTPServer(('127.0.0.1',args.port),make_app_handler(service,auth,media,matching,mailer,oauth))
    print(f'DóndeQuedó: http://127.0.0.1:{server.server_port}',flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        matching.close()
        mailer.close()

if __name__=='__main__':
    main()
