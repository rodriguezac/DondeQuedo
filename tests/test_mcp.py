import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from campus_recupera.mcp_server import ReadOnlyContext
from campus_recupera.service import Service

ROOT = Path(__file__).resolve().parent.parent


def fixture(folder):
    service = Service(Path(folder)/'mcp.sqlite3')
    actors = {name: {'id': uuid4().hex, 'role': 'custodian' if name == 'staff' else 'member'}
              for name in ('owner', 'finder', 'other', 'staff')}
    with service.connection() as db:
        db.executescript('''CREATE TABLE users(id TEXT PRIMARY KEY,role TEXT,email TEXT,password_hash TEXT);
            CREATE TABLE photos(id TEXT PRIMARY KEY,report_id TEXT,storage_name TEXT);''')
        for name, actor in actors.items():
            db.execute('INSERT INTO users VALUES(?,?,?,?)', (actor['id'], actor['role'], name+'@private.example', 'password-private'))
    def report(actor, kind='found', category='Botellas', title='Botella azul'):
        return service.create_report(actor, {'kind': kind, 'category': category, 'title': title,
            'description': 'Botella azul con tapa negra. contacto accidental hola@private.example',
            'location': 'Biblioteca', 'event_date': '2026-01-01'})
    source = report(actors['owner'], 'lost')
    candidate = report(actors['finder'])
    unrelated = report(actors['other'], 'lost', 'Libros')
    photo_id = uuid4().hex
    with service.connection() as db:
        db.execute('INSERT INTO photos VALUES(?,?,?)', (photo_id, candidate['id'], '/private/photos/secret-disk-name.jpg'))
    service.create_claim(actors['owner'], candidate['id'], {'evidence': 'PRUEBA-PRIVADA-NO-MCP'})
    return service, actors, source, candidate, unrelated


class MCPTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.service, self.actors, self.source, self.candidate, self.unrelated = fixture(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def params(self, actor_id):
        return StdioServerParameters(command=sys.executable, args=['-m','campus_recupera.mcp_server',
            '--db',self.service.database,'--actor-id',actor_id,'--source',self.source['id']],cwd=str(ROOT))
    @staticmethod
    def content(result):
        return result.structuredContent or json.loads(next(block.text for block in result.content if block.type == 'text'))

    async def test_stdio_initialize_list_and_calls_are_real_and_read_only(self):
        async with stdio_client(self.params(self.actors['owner']['id'])) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                tools = (await client.list_tools()).tools
                self.assertEqual({tool.name for tool in tools}, {'search_candidate_reports','get_report_for_matching'})
                for tool in tools:
                    self.assertTrue(tool.annotations.readOnlyHint)
                    self.assertNotIn('actor_id', tool.inputSchema.get('properties', {}))
                blocked = await client.call_tool('get_report_for_matching', {'report_id':self.candidate['id']})
                self.assertTrue(blocked.isError)
                result = await client.call_tool('search_candidate_reports', {'limit':4})
                self.assertFalse(result.isError)
                bundle = self.content(result)
                self.assertEqual(bundle['source_report']['id'], self.source['id'])
                self.assertEqual([item['id'] for item in bundle['candidates']], [self.candidate['id']])
                candidate = self.content(await client.call_tool('get_report_for_matching', {'report_id':self.candidate['id']}))
                self.assertEqual(candidate['photos'][0]['url'], '/api/photos/'+candidate['photos'][0]['id'])
                serialized = json.dumps(bundle)+json.dumps(candidate)
                for secret in ['reporter_id','password_hash','private.example','PRUEBA-PRIVADA','storage_name','/private/photos']:
                    self.assertNotIn(secret, serialized)
                other = await client.call_tool('get_report_for_matching', {'report_id':self.unrelated['id']})
                self.assertTrue(other.isError)
                for limit in (0,9,True,'4'):
                    with self.subTest(limit=limit):
                        self.assertTrue((await client.call_tool('search_candidate_reports', {'limit':limit})).isError)
                self.assertTrue((await client.call_tool('return_object', {'report_id':self.source['id']})).isError)

    async def test_actor_context_cannot_be_forged_by_tool_argument(self):
        async with stdio_client(self.params(self.actors['other']['id'])) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                result = await client.call_tool('search_candidate_reports', {'limit':4,'actor_id':self.actors['staff']['id']})
                self.assertTrue(result.isError)
        async with stdio_client(self.params(uuid4().hex)) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                self.assertTrue((await client.call_tool('search_candidate_reports', {})).isError)

    def test_database_is_opened_read_only_and_source_access_is_rechecked(self):
        context = ReadOnlyContext(self.service.database, self.actors['owner']['id'], self.source['id'])
        with self.assertRaises(ValueError), context.connection() as db:
            db.execute("UPDATE reports SET status='returned'")
        context.search()
        with self.service.connection() as db:
            db.execute("UPDATE reports SET status='returned' WHERE id=?", (self.candidate['id'],))
        with self.assertRaises(ValueError):
            context.get(self.candidate['id'])
        staff = ReadOnlyContext(self.service.database, self.actors['staff']['id'], self.source['id'])
        self.assertEqual(staff.get(self.source['id'])['id'], self.source['id'])
        with self.service.connection() as db:
            db.execute('DELETE FROM users WHERE id=?', (self.actors['owner']['id'],))
        with self.assertRaises(ValueError):
            context.get(self.source['id'])
