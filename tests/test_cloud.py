"""Cloud boundaries use HTTP fixtures; PostgreSQL tests require an isolated local DB."""
import asyncio
import base64
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.parse import urlsplit
from uuid import uuid4
import httpx
from PIL import Image

from campus_recupera.auth import AuthStore
from campus_recupera.cloud_ai import GroqModel
from campus_recupera.cloud_storage import SupabasePhotos
from campus_recupera.mailer import Mailer
from campus_recupera.matching import MatchingService, Attributes, ModelFailure
from campus_recupera.media import MediaStore
from campus_recupera.mcp_server import ReadOnlyContext
from campus_recupera.service import Service, DomainError


def image_bytes():
    output=io.BytesIO();Image.new('RGB',(100,80),'blue').save(output,'JPEG');return output.getvalue()


class CloudBoundaryTests(unittest.TestCase):
    def test_supabase_private_bucket_and_authenticated_only_object_access(self):
        objects={};requests=[]
        def respond(request):
            requests.append(request)
            if '/bucket/' in request.url.path:return httpx.Response(200,json={'public':False})
            name=request.url.path.split('/')[-1]
            if request.method=='POST':objects[name]=request.content;return httpx.Response(200,json={})
            if request.method=='GET':return httpx.Response(200,content=objects[name])
            return httpx.Response(200,json={})
        store=SupabasePhotos('https://fixture.supabase.co','server-secret',client=httpx.Client(transport=httpx.MockTransport(respond)))
        name=uuid4().hex+'.jpg';store.put(name,image_bytes());self.assertEqual(store.get(name),image_bytes())
        self.assertTrue(any('/object/authenticated/' in str(r.url) for r in requests))
        self.assertFalse(any('/object/public/' in str(r.url) for r in requests))
        self.assertEqual(requests[1].headers['content-type'],'image/jpeg')
        with self.assertRaises(DomainError):store.get('../secret')
        with self.assertRaises(ValueError):
            SupabasePhotos('https://fixture.supabase.co','secret',client=httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,json={'public':True}))))

    def test_groq_uses_reduced_image_and_strictly_checks_output_without_revealing_error(self):
        requests=[];report_id=uuid4().hex
        def respond(request):
            requests.append(request)
            return httpx.Response(200,json={'choices':[{'message':{'content':json.dumps({'report_id':report_id,
                'object_type':'botella','colors':['azul'],'distinctive_features':[],'unknowns':[]})}}]})
        model=GroqModel('private-key',client=httpx.Client(transport=httpx.MockTransport(respond)))
        self.assertEqual(model.chat('instrucciones',{'report_id':report_id},Attributes,['YWJj']).report_id,report_id)
        content=json.loads(requests[0].content)['messages'][1]['content']
        self.assertEqual(content[1]['image_url']['url'],'data:image/jpeg;base64,YWJj')
        model.client=httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(429,json={'error':'private-key'})))
        with patch('campus_recupera.cloud_ai.time.sleep'),self.assertRaisesRegex(ModelFailure,'cuota temporal'):model.chat('',{},Attributes)
        model.client=httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,json={'choices':[{'message':{'content':'{"approve":true}'}}]})))
        with self.assertRaises(ModelFailure):model.chat('',{},Attributes)

    def test_cloud_images_require_uploader_consent_and_no_consent_uses_text_only(self):
        with tempfile.TemporaryDirectory() as folder:
            service=Service(Path(folder)/'db');auth=AuthStore(service)
            user=auth.register({'name':'Cloud','email':'cloud@example.test','password':'Prueba segura 2026!'})
            report=service.create_report(user,dict(kind='lost',title='Botella',description='Azul',category='Botellas',location='Campus',event_date='2026-01-01'))
            media=MediaStore(service,Path(folder)/'photos');photo=media.upload(user,report['id'],image_bytes(),'image/jpeg')
            model=Mock(model='fixture');matcher=MatchingService(service,media,cloud_model=model)
            try:
                self.assertFalse(photo['ai_consent']);self.assertEqual(matcher._image(user,report),[])
                media.upload(user,report['id'],image_bytes(),'image/jpeg',ai_consent=True)
                self.assertEqual(len(matcher._image(user,report)),1)
            finally:matcher.close()

    def test_brevo_uses_https_and_keeps_failed_email_durably_for_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            service=Service(Path(folder)/'db');requests=[]
            def fail(request):requests.append(request);return httpx.Response(503,json={})
            mail=Mailer('brevo',mailbox_dir=Path(folder)/'mail',brevo_api_key='private-key',service=service,
                        sender='DóndeQuedó <test@example.test>',http_client=httpx.Client(transport=httpx.MockTransport(fail)))
            mail.send_match_found('recipient@example.test','Ana',uuid4().hex)
            self.assertFalse(mail.flush());mail.close()
            with service.connection() as db:self.assertEqual(db.execute('SELECT count(*) FROM mail_outbox').fetchone()[0],1)
            self.assertEqual(str(requests[0].url),'https://api.brevo.com/v3/smtp/email')
            mail=Mailer('brevo',mailbox_dir=Path(folder)/'other-mail',brevo_api_key='private-key',service=service,
                        http_client=httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(201,json={'messageId':'fake'}))))
            self.assertTrue(mail.flush());mail.close()
            with service.connection() as db:self.assertEqual(db.execute('SELECT count(*) FROM mail_outbox').fetchone()[0],0)


@unittest.skipUnless(os.environ.get('DQ_TEST_POSTGRES_URL'),'isolated PostgreSQL test URL not configured')
class PostgresIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.url=os.environ['DQ_TEST_POSTGRES_URL']
        parsed=urlsplit(self.url)
        if parsed.hostname not in ('127.0.0.1','localhost') or not parsed.path.endswith('dondequedo_test'):
            raise RuntimeError('Integration tests only run against the dedicated localhost test database')
        import psycopg
        with psycopg.connect(self.url) as db:db.execute('DROP SCHEMA IF EXISTS dondequedo CASCADE')
        self.tmp=tempfile.TemporaryDirectory();self.s=Service(self.url);self.auth=AuthStore(self.s)
        self.owner=self.auth.register({'name':'Ana','email':'ana@example.test','password':'Prueba segura 2026!'})
        self.finder=self.auth.register({'name':'Luis','email':'luis@example.test','password':'Prueba segura 2026!'})
        self.staff=self.auth.create_custodian('Personal','staff@example.test','Prueba segura 2026!')
        data=dict(title='Botella',description='Azul',category='Botellas',location='Campus',event_date='2026-01-01')
        self.lost=self.s.create_report(self.owner,dict(data,kind='lost'))
        self.found=self.s.create_report(self.finder,dict(data,kind='found'))
        self.media=MediaStore(self.s,Path(self.tmp.name)/'photos')
    def tearDown(self):self.tmp.cleanup()

    def test_accounts_claim_link_return_metrics_atomic_and_restart(self):
        session=self.auth.login(self.owner['email'],'Prueba segura 2026!')
        self.assertEqual(session['user']['id'],self.owner['id'])
        claim=self.s.create_claim(self.owner,self.found['id'],{'evidence':'Marca privada'})
        with self.assertRaises(DomainError):self.s.create_claim(self.owner,self.found['id'],{'evidence':'Repetida'})
        self.s.review_claim(self.staff,claim['id'],'approved')
        self.s.link_reports(self.staff,self.lost['id'],self.found['id'])
        self.s.return_object(self.staff,claim['id'])
        reloaded=Service(self.url)
        self.assertEqual(reloaded.get_report(self.lost['id'])['status'],'returned')
        self.assertEqual(reloaded.metrics(self.staff)['paired_returns'],1)
        with reloaded.connection() as db:self.assertGreater(db.execute('SELECT max(id) FROM audit').fetchone()[0],0)

    def test_postgres_pages_search_and_private_notices_beyond_100(self):
        from tests.test_pagination import exercise_report_pages, exercise_notice_pages
        exercise_report_pages(self,self.s,self.owner,self.finder)
        exercise_notice_pages(self,self.s,self.owner,self.finder)

    def test_postgres_photo_limit_allows_five_and_rejects_six(self):
        for _ in range(5):self.media.upload(self.owner,self.lost['id'],image_bytes(),'image/jpeg')
        with self.assertRaises(DomainError) as error:
            self.media.upload(self.owner,self.lost['id'],image_bytes(),'image/jpeg')
        self.assertEqual(error.exception.status,409)
        self.assertEqual(len(self.media.list_for_report(self.owner,self.lost['id'])),5)

    def test_postgres_notification_dismiss_restore_and_legacy_schema(self):
        from campus_recupera.notifications import NotificationStore
        with self.s.connection() as db:
            db.execute('ALTER TABLE notifications DROP COLUMN dismissed_at')
        store=NotificationStore(self.s)
        with self.s.connection() as db:
            notice=store.insert_into(db,self.owner['id'],event_key='pg-dismiss',type='test',title='Prueba',message='Aviso ficticio.',target_path='/app')
        store.set_dismissed(self.owner,notice,dismissed=True)
        self.assertEqual(store.list(self.owner)['unread_count'],0)
        with self.assertRaises(DomainError):store.set_dismissed(self.staff,notice,dismissed=False)
        store.set_dismissed(self.owner,notice,dismissed=False)
        self.assertIn(notice,[item['id'] for item in store.list(self.owner)['items']])

    def test_real_postgres_mcp_stdio_and_readonly_permission(self):
        context=ReadOnlyContext(self.url,self.owner['id'],self.lost['id'])
        self.assertEqual(context.search()['candidates'][0]['id'],self.found['id'])
        with context.connection() as db:
            self.assertEqual(db.execute('SHOW transaction_read_only').fetchone()[0],'on')
            self.assertEqual(db.execute('SHOW statement_timeout').fetchone()[0],'15s')
        with self.assertRaises(ValueError),context.connection() as db:db.execute("UPDATE reports SET status='returned'")
        matcher=MatchingService(self.s,self.media)
        try:
            source,candidates=asyncio.run(matcher._mcp_context(self.owner,self.lost['id']))
            self.assertEqual(source['id'],self.lost['id']);self.assertEqual(candidates[0]['id'],self.found['id'])
        finally:matcher.close()

    def test_photo_metadata_persists_and_private_object_survives_new_server(self):
        store=Mock();store.get.return_value=image_bytes()
        media=MediaStore(self.s,Path(self.tmp.name)/'a',object_store=store)
        photo=media.upload(self.owner,self.lost['id'],image_bytes(),'image/jpeg',ai_consent=True)
        fresh=MediaStore(Service(self.url),Path(self.tmp.name)/'b',object_store=store)
        self.assertTrue(fresh.list_for_report(self.owner,self.lost['id'])[0]['ai_consent'])
        self.assertEqual(fresh.read(self.owner,photo['id'])[0],image_bytes())
        with self.assertRaises(DomainError):fresh.read(None,photo['id'])

    def test_sqlite_migration_preserves_original_and_does_not_merge_existing_cloud_data(self):
        from campus_recupera.cloud_migrate import migrate
        import hashlib,psycopg
        source_path=Path(self.tmp.name)/'source.sqlite3';source=Service(source_path);auth=AuthStore(source)
        member=auth.register({'name':'Migración','email':'migrate@example.test','password':'Prueba segura 2026!'})
        report=source.create_report(member,dict(kind='lost',title='Cuaderno',description='Rojo',category='Libros y útiles',location='Campus',event_date='2026-01-01'))
        media=MediaStore(source,Path(self.tmp.name)/'source-photos')
        photo=media.upload(member,report['id'],image_bytes(),'image/jpeg')
        before=hashlib.sha256(source_path.read_bytes()).hexdigest()
        counts=migrate(source_path,media.storage_dir)
        self.assertEqual(counts['users'],1)
        with self.assertRaises(ValueError):migrate(source_path,media.storage_dir,self.url,Mock(),apply=True)
        self.assertEqual(self.s.get_report(self.found['id'])['status'],'open')
        with psycopg.connect(self.url) as db:db.execute('DROP SCHEMA dondequedo CASCADE')
        store=Mock()
        migrate(source_path,media.storage_dir,self.url,store,apply=True)
        imported=Service(self.url)
        self.assertEqual(imported.get_report(report['id'])['title'],'Cuaderno')
        self.assertEqual(AuthStore(imported).login(member['email'],'Prueba segura 2026!')['user']['id'],member['id'])
        self.assertEqual(hashlib.sha256(source_path.read_bytes()).hexdigest(),before)
        with imported.connection() as db:
            self.assertEqual(db.execute('SELECT ai_consent FROM photos WHERE id=?',(photo['id'],)).fetchone()[0],0)
        store.put.assert_called_once()

    def test_render_entrypoint_uses_database_storage_cloud_ai_and_secure_sessions(self):
        from campus_recupera.deployment import create_application
        store=Mock();store.get.return_value=image_bytes()
        model=Mock(model='fixture-cloud');model.status.return_value={'available':False,'vision':True,'provider':'groq','model':'fixture-cloud'}
        settings={'RENDER':'true','RENDER_EXTERNAL_URL':'https://cloud.example','DQ_DATA_DIR':self.tmp.name,
            'DQ_DATABASE_URL':self.url,'DQ_STORAGE_BACKEND':'supabase','DQ_SUPABASE_URL':'https://fixture.supabase.co',
            'DQ_SUPABASE_SERVICE_ROLE_KEY':'private-fixture','DQ_AI_PROVIDER':'groq','DQ_GROQ_API_KEY':'private-fixture',
            'DQ_MAIL_TRANSPORT':'local'}
        with patch.dict(os.environ,settings,clear=True),patch('campus_recupera.cloud_storage.SupabasePhotos',return_value=store),patch('campus_recupera.cloud_ai.GroqModel',return_value=model):
            app=create_application()
            async def exercise():
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='https://cloud.example') as client:
                    login=await client.post('/api/auth/login',json={'email':self.owner['email'],'password':'Prueba segura 2026!'},headers={'Origin':'https://cloud.example'})
                    self.assertEqual(login.status_code,200);self.assertIn('Secure',login.headers['set-cookie'])
                    headers={'Origin':'https://cloud.example','X-CSRF-Token':login.json()['csrf_token']}
                    upload=await client.post('/api/reports/'+self.lost['id']+'/photos',content=image_bytes(),headers={**headers,'Content-Type':'image/jpeg','X-DQ-AI-Consent':'true'})
                    self.assertEqual(upload.status_code,201);photo=upload.json()
                    self.assertTrue(photo['ai_consent'])
                    self.assertEqual((await client.get('/api/photos/'+photo['id'])).content,image_bytes())
                    blocked=await client.post('/api/reports/'+self.lost['id']+'/match-runs',json={},headers=headers)
                    self.assertEqual(blocked.status_code,400)
                    unavailable=await client.post('/api/reports/'+self.lost['id']+'/match-runs',json={'cloud_ai_consent':True},headers=headers)
                    self.assertEqual(unavailable.status_code,503)
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='https://cloud.example') as outsider:
                    self.assertEqual((await outsider.get('/api/photos/'+photo['id'])).status_code,401)
            try:asyncio.run(exercise())
            finally:app.close()
