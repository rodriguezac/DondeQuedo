import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from campus_recupera.server import make_handler
from campus_recupera.service import Service

class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(
            Service(Path(cls.tmp.name) / 'api.sqlite3'),
            {'Bearer test': {'id': 'test', 'role': 'member'}}))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.tmp.cleanup()
    def request(self, path, data=None, auth=True):
        headers = {'Content-Type': 'application/json'}
        if auth:
            headers['Authorization'] = 'Bearer test'
        req = Request(self.url+path, data=data, headers=headers)
        try:
            with urlopen(req, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as error:
            with error:
                return error.code, json.load(error)
    def test_health_honestly_reports_no_ai(self):
        status, body = self.request('/health', auth=False)
        self.assertEqual(status, 200)
        self.assertIs(body['ai_enabled'], False)
    def test_protected_reports(self):
        self.assertEqual(self.request('/api/reports', auth=False)[0], 401)
    def test_create_then_read_report(self):
        payload = {'kind': 'lost', 'title': 'Libro', 'description': 'Libro de cálculo',
                   'location': 'Aula', 'event_date': '2026-01-01', 'category': 'Libros'}
        status, report = self.request('/api/reports', json.dumps(payload).encode())
        self.assertEqual(status, 201)
        self.assertEqual(self.request('/api/reports/'+report['id'])[1]['title'], 'Libro')
    def test_malformed_json_and_non_object(self):
        for body in [b'{', b'[]', b'null']:
            with self.subTest(body=body):
                self.assertEqual(self.request('/api/reports', body)[0], 400)
    def test_report_date_contract_rejects_noncanonical_and_impossible_dates(self):
        payload = {'kind': 'lost', 'title': 'Fecha de prueba', 'description': 'Reporte ficticio',
                   'location': 'Aula', 'event_date': '2026-01-01', 'category': 'Libros'}
        before = self.request('/api/reports')[1]['items']
        for event_date in ['20260101', '2026-W01-1', '２０２６-01-01', '2026-02-30']:
            with self.subTest(event_date=event_date):
                status, body = self.request('/api/reports',
                    json.dumps(payload | {'event_date': event_date}).encode())
                self.assertEqual(status, 400)
                self.assertEqual(body, {'error': 'event_date debe tener formato YYYY-MM-DD'})
        self.assertEqual(self.request('/api/reports')[1]['items'], before)
        status, report = self.request('/api/reports', json.dumps(payload).encode())
        self.assertEqual(status, 201)
        self.assertEqual(report['event_date'], '2026-01-01')
    def test_unknown_route(self):
        self.assertEqual(self.request('/api/unknown')[0], 404)
