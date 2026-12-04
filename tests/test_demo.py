import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from campus_recupera.demo_server import make_demo_handler, seed, ACTORS
from campus_recupera.service import Service

class DemoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.service = Service(Path(self.tmp.name) / 'demo.sqlite3')
        seed(self.service)
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), make_demo_handler(self.service))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()
    def request(self, path, headers=None, body=None):
        request = Request(self.url+path, headers=headers or {}, data=body)
        try:
            with urlopen(request, timeout=3) as response:
                return response.status, response.read()
        except HTTPError as error:
            with error:
                return error.code, error.read()
    def test_page_and_assets_served(self):
        for path in ['/', '/app', '/styles.css', '/app.js', '/home.css', '/home.js', '/assets/hero-objects.png']:
            with self.subTest(path=path):
                status, content = self.request(path)
                self.assertEqual(status, 200)
                self.assertTrue(content)
    def test_claims_list_scoped_to_actor(self):
        self.assertEqual(len(json.loads(self.request('/api/claims')[1])['items']), 1)
        self.assertEqual(json.loads(self.request('/api/claims', {'X-Demo-Role':'finder'})[1])['items'], [])
        self.assertEqual(len(json.loads(self.request('/api/claims', {'X-Demo-Role':'custodian'})[1])['items']), 1)
    def test_demo_rejects_external_host_origin_and_unknown_role(self):
        self.assertEqual(self.request('/api/reports', {'Host':'evil.example'})[0], 403)
        self.assertEqual(self.request('/api/reports', {'Origin':'https://evil.example','Content-Type':'application/json'}, b'{}')[0], 403)
        self.assertEqual(self.request('/api/reports', {'X-Demo-Role':'admin'})[0], 400)
    def test_demo_member_cannot_review(self):
        claim = self.service.list_claims(ACTORS['student'])[0]
        status, _ = self.request('/api/claims/'+claim['id']+'/review',
            {'Content-Type':'application/json'}, b'{"decision":"approved"}')
        self.assertEqual(status, 403)
    def test_seed_runs_only_once(self):
        seed(self.service)
        self.assertEqual(len(self.service.list_reports()), 6)
