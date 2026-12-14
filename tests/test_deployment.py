"""Production transport tests: real domain/auth stores, model replaced explicitly."""
import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from campus_recupera.app_server import make_app_handler
from campus_recupera.auth import AuthStore, CLIENT_ATTEMPTS, REQUEST_CLIENT_ATTEMPTS, digest
from campus_recupera.deployment import HandlerApplication, MAX_BODY, create_application, validate_public_origin, trusted_proxy_ips, configured_public_origin
from campus_recupera.matching import MatchingService
from campus_recupera.media import MediaStore
from campus_recupera.service import Service


class ModelDouble:
    def status(self):
        return {'available': False, 'vision': False, 'model': 'explicit-test-double'}


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.service = Service(Path(self.tmp.name) / 'db.sqlite3')
        self.auth = AuthStore(self.service)
        self.media = MediaStore(self.service, Path(self.tmp.name) / 'photos')
        self.app = HandlerApplication(make_app_handler(self.service, self.auth, self.media,
                                    ModelDouble(), public_origin='https://campus.example'))

    def tearDown(self):
        self.tmp.cleanup()

    def request(self, path='/health', method='GET', data=None, headers=(), app=None, peer='127.0.0.1', host='campus.example'):
        body = json.dumps(data).encode() if data is not None else b''
        h = [(b'host', host.encode())]
        if data is not None:
            h.extend([(b'content-type', b'application/json'), (b'content-length', str(len(body)).encode())])
        h.extend(headers)
        scope = {'type': 'http', 'method': method, 'path': path, 'raw_path': path.encode(),
                 'query_string': b'', 'headers': h, 'client': (peer, 1), 'server': ('127.0.0.1', 8766)}
        sent = []
        async def receive():
            return {'type': 'http.request', 'body': body, 'more_body': False}
        async def send(event):
            sent.append(event)
        asyncio.run((app or self.app)(scope, receive, send))
        return sent[0]['status'], dict(sent[0]['headers']), sent[1]['body']

    def test_fixed_host_origin_forwarded_headers_and_https_headers(self):
        status, headers, _ = self.request(headers=[(b'x-forwarded-host', b'evil.example'), (b'x-forwarded-proto', b'http')])
        self.assertEqual(status, 200)
        self.assertEqual(headers[b'strict-transport-security'], b'max-age=31536000')
        self.assertEqual(self.request(headers=[(b'host', b'evil.example')])[0], 400)
        self.assertEqual(self.request(method='POST', data={}, headers=[(b'origin', b'http://campus.example')])[0], 403)
        self.assertEqual(self.request(method='POST', data={}, headers=[(b'origin', b'https://campus.example'),
                         (b'sec-fetch-site', b'cross-site')])[0], 403)
        self.assertEqual(self.request('/api/reports', headers=[(b'x-demo-role', b'custodian')])[0], 401)

    def test_real_registration_secure_cookie_csrf_and_logout(self):
        payload = {'name': 'Test', 'email': 'asgi@example.test', 'password': 'Private password123!',
                   'password_confirmation': 'Private password123!', 'profile': 'student'}
        status, headers, raw = self.request('/api/auth/register', 'POST', payload,
                                          [(b'origin', b'https://campus.example')])
        self.assertEqual(status, 201)
        self.assertIn(b'; Secure', headers[b'set-cookie'])
        self.assertIn(b'HttpOnly', headers[b'set-cookie'])
        session = json.loads(raw)
        self.assertNotIn('token', session)
        cookie = headers[b'set-cookie'].split(b';')[0]
        h = [(b'origin', b'https://campus.example'), (b'cookie', cookie)]
        self.assertEqual(self.request('/api/auth/logout', 'POST', {}, h)[0], 403)
        h.append((b'x-csrf-token', session['csrf_token'].encode()))
        status, headers, _ = self.request('/api/auth/logout', 'POST', {}, h)
        self.assertEqual(status, 200)
        self.assertIn(b'; Secure', headers[b'set-cookie'])

    def test_framing_body_limit_and_duplicate_origin(self):
        self.assertEqual(self.request(headers=[(b'content-length', str(MAX_BODY + 1).encode())])[0], 413)
        self.assertEqual(self.request(headers=[(b'content-length', b'2')])[0], 400)
        self.assertEqual(self.request(headers=[(b'content-length', b'-1')])[0], 400)
        self.assertEqual(self.request(headers=[(b'transfer-encoding', b'chunked')])[0], 400)
        self.assertEqual(self.request(headers=[(b'origin', b'https://campus.example'), (b'origin', b'evil')])[0], 400)

    def test_disallowed_private_paths_never_resolve_as_static(self):
        for path in ('/app.sqlite3', '/private-photos/test.jpg', '/private-mailbox/test.eml', '/.env'):
            self.assertEqual(self.request(path)[0], 401)

    def test_oauth_routes_keep_fixed_callback_cookie_security(self):
        class OAuthDouble:
            def begin(self, *args):
                return {'url': 'https://accounts.google.com/o/oauth2/v2/auth?test=1', 'browser_token': 'test-browser'}
            def complete(self, *args):
                return {'token': 'explicit-test-session'}
        app = HandlerApplication(make_app_handler(self.service, self.auth, self.media,
                    ModelDouble(), oauth=OAuthDouble(), public_origin='https://campus.example'))
        status, headers, _ = self.request('/api/auth/oauth/google/start', app=app)
        self.assertEqual(status, 302)
        self.assertTrue(headers[b'location'].startswith(b'https://accounts.google.com/'))
        self.assertIn(b'; Secure', headers[b'set-cookie'])
        status, headers, _ = self.request('/api/auth/oauth/google/callback', app=app)
        self.assertEqual(status, 302)
        self.assertEqual(headers[b'location'], b'/app')
        self.assertIn(b'; Secure', headers[b'set-cookie'])
        self.assertIn(b'strict-transport-security', headers)

    def test_streamed_body_limit_disconnect_and_lifespan_cleanup(self):
        sent = []
        scope = {'type': 'http', 'method': 'POST', 'path': '/api/auth/login',
                 'headers': [(b'host', b'campus.example')]}
        async def oversized():
            return {'type': 'http.request', 'body': b'x' * (MAX_BODY + 1)}
        async def send(event):
            sent.append(event)
        asyncio.run(self.app(scope, oversized, send))
        self.assertEqual(sent[0]['status'], 413)
        sent.clear()
        async def disconnected():
            return {'type': 'http.disconnect'}
        asyncio.run(self.app(scope, disconnected, send))
        self.assertEqual(sent, [])
        events = iter([{'type': 'lifespan.startup'}, {'type': 'lifespan.shutdown'}])
        closed = []
        app = HandlerApplication(self.app.handler, lambda: closed.append(True))
        async def lifespan():
            return next(events)
        asyncio.run(app({'type': 'lifespan'}, lifespan, send))
        self.assertEqual(closed, [True])
        self.assertEqual([e['type'] for e in sent], ['lifespan.startup.complete', 'lifespan.shutdown.complete'])

    def test_configuration_fails_closed(self):
        for origin in ('http://campus.example', 'https://user:pass@campus.example',
                       'https://campus.example/path', 'https://campus.example?x=1', '', 'https://campus.example\n'):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                validate_public_origin(origin)
        self.assertEqual(validate_public_origin('https://campus.example/'), 'https://campus.example')
        with patch.dict('os.environ', {'DQ_PUBLIC_ORIGIN': 'https://campus.example', 'DQ_BASE_URL': 'https://evil.example'}):
            with self.assertRaises(ValueError):
                create_application()

    def test_railway_origin_and_cloud_database_requirement(self):
        with patch.dict('os.environ', {'RAILWAY_PUBLIC_DOMAIN':'demo.up.railway.app',
                'RAILWAY_ENVIRONMENT_ID':'fixture','DQ_DATA_DIR':self.tmp.name}, clear=True):
            self.assertEqual(configured_public_origin(),'https://demo.up.railway.app')
            with self.assertRaisesRegex(ValueError,'DQ_DATABASE_URL'):create_application()
        with patch.dict('os.environ', {'RAILWAY_PUBLIC_DOMAIN':'bad.example/path'}, clear=True):
            with self.assertRaises(ValueError):configured_public_origin()

    def test_railway_health_host_cannot_access_other_routes(self):
        app=HandlerApplication(make_app_handler(self.service,self.auth,self.media,ModelDouble(),
            public_origin='https://campus.example',healthcheck_hosts=('healthcheck.railway.app',)))
        self.assertEqual(self.request(app=app,host='healthcheck.railway.app')[0],200)
        for path in ('/','/api/reports','/api/config'):
            self.assertEqual(self.request(path=path,app=app,host='healthcheck.railway.app')[0],403)
        self.assertEqual(self.request(method='POST',data={},app=app,host='healthcheck.railway.app')[0],403)
        self.assertEqual(self.request(app=app,host='evil.example')[0],403)
        self.assertEqual(self.request(host='healthcheck.railway.app')[0],403)

    def test_local_http_mode_is_explicit_and_loopback_only(self):
        self.assertEqual(validate_public_origin('http://127.0.0.1:8780', allow_local=True), 'http://127.0.0.1:8780')
        with self.assertRaises(ValueError):
            validate_public_origin('http://127.0.0.1:8780')
        with self.assertRaises(ValueError):
            validate_public_origin('http://campus.example', allow_local=True)
        local = HandlerApplication(make_app_handler(self.service, self.auth, self.media,
            ModelDouble(), public_origin='http://127.0.0.1:8780', local_deployment=True))
        async def exercise():
            sent = []
            async def receive():
                return {'type': 'http.request', 'body': b''}
            async def send(event):
                sent.append(event)
            await local({'type': 'http', 'method': 'GET', 'path': '/health',
                'headers': [(b'host', b'127.0.0.1:8780')], 'server': ('127.0.0.1', 8766)}, receive, send)
            self.assertEqual(sent[0]['status'], 200)
            self.assertNotIn(b'strict-transport-security', dict(sent[0]['headers']))
        asyncio.run(exercise())

    def proxy_app(self):
        return HandlerApplication(make_app_handler(self.service, self.auth, self.media,
            ModelDouble(), mailer=object(), public_origin='https://campus.example'),
            trusted_proxies=('172.29.247.2',))

    def test_trusted_proxy_keeps_separate_real_login_and_reset_budgets(self):
        app = self.proxy_app()
        client_a, client_b = '198.51.100.10', '198.51.100.11'
        for i in range(CLIENT_ATTEMPTS - 1):
            self.auth._consume_login_attempt(f'seed{i}@example.test', client_a)
        def login(client):
            return self.request('/api/auth/login', 'POST',
                {'email': 'unknown@example.test', 'password': 'Private password123!'},
                [(b'origin', b'https://campus.example'), (b'x-dq-client-ip', client.encode())],
                app=app, peer='172.29.247.2')[0]
        self.assertEqual(login(client_a), 401)  # 30th attempt consumes A's remaining slot.
        self.assertEqual(login(client_a), 429)  # A exhausted, even through Caddy.
        self.assertEqual(login(client_b), 401)  # B retains a separate budget.
        for i in range(REQUEST_CLIENT_ATTEMPTS):
            self.assertTrue(self.auth._consume_account_request('reset', f'seed{i}@example.test', client_a))
        for client in (client_a, client_b):
            self.assertEqual(self.request('/api/auth/forgot-password', 'POST', {'email': 'unknown@example.test'},
                [(b'origin', b'https://campus.example'), (b'x-dq-client-ip', client.encode())],
                app=app, peer='172.29.247.2')[0], 200)  # Generic anti-enumeration response.
        with self.service.connection() as db:
            a = db.execute('SELECT attempts FROM auth_request_limits WHERE key_hash=?',
                (digest('request:reset:client:'+client_a),)).fetchone()['attempts']
            b = db.execute('SELECT attempts FROM auth_request_limits WHERE key_hash=?',
                (digest('request:reset:client:'+client_b),)).fetchone()['attempts']
        self.assertEqual(a, REQUEST_CLIENT_ATTEMPTS)
        self.assertEqual(b, 1)

    def test_untrusted_peer_cannot_rotate_header_to_evade_login_budget(self):
        app = self.proxy_app()
        peer = '192.0.2.5'
        for i in range(CLIENT_ATTEMPTS - 1):
            self.auth._consume_login_attempt(f'seed{i}@example.test', peer)
        for spoof, expected in (('198.51.100.10', 401), ('198.51.100.11', 429)):
            status = self.request('/api/auth/login', 'POST',
                {'email': 'unknown@example.test', 'password': 'Private password123!'},
                [(b'origin', b'https://campus.example'), (b'x-dq-client-ip', spoof.encode()),
                 (b'x-forwarded-for', spoof.encode())], app=app, peer=peer)[0]
            self.assertEqual(status, expected)
        self.assertEqual(HandlerApplication(self.app.handler).client_address(
            {'client': ('172.29.247.2', 1)}, [(b'x-dq-client-ip', b'198.51.100.10')]), ('172.29.247.2', 1))

    def test_trusted_proxy_configuration_and_delegated_ip_fail_closed(self):
        self.assertEqual(trusted_proxy_ips(''), frozenset())
        self.assertEqual(trusted_proxy_ips('172.29.247.2, ::1'), frozenset(('172.29.247.2', '::1')))
        for bad in ('*', '172.29.247.0/28', 'caddy', '172.29.247.2,', 'fe80::1%eth0'):
            with self.subTest(config=bad), self.assertRaises(ValueError):
                trusted_proxy_ips(bad)
        for headers in ([], [(b'x-dq-client-ip', b'not-an-ip')],
                        [(b'x-dq-client-ip', b'198.51.100.10,198.51.100.11')],
                        [(b'x-dq-client-ip', b'198.51.100.10'), (b'x-dq-client-ip', b'198.51.100.11')]):
            self.assertEqual(self.request(headers=headers, app=self.proxy_app(), peer='172.29.247.2')[0], 400)

    def test_ollama_only_explicit_container_or_loopback(self):
        for url in ('http://evil.example:11434', 'http://ollama:11434', 'http://127.0.0.1:11434/path',
                    'http://localhost:11434?redirect=evil', 'http://localhost:bad'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                MatchingService(self.service, self.media, ollama_url=url)
        for url in ('http://ollama:1234', 'http://ollama.evil:11434'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                MatchingService(self.service, self.media, ollama_url=url, allow_container_ollama=True)
        matching = MatchingService(self.service, self.media, ollama_url='http://ollama:11434', allow_container_ollama=True)
        self.assertEqual(matching.ollama_url, 'http://ollama:11434')
        matching.close()


if __name__ == '__main__':
    unittest.main()
