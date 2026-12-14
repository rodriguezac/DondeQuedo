import email
import re
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from campus_recupera.app_server import make_app_handler
from campus_recupera.auth import AuthStore
from campus_recupera.mailer import Mailer
from campus_recupera.media import MediaStore
from campus_recupera.oauth import OAuthStore
from campus_recupera.notifications import NotificationStore
from campus_recupera.service import Service
import tests.test_app_server as base_http

class HTTPLifecycleTests(unittest.TestCase):
    request=base_http.AppTests.request
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();base=Path(cls.tmp.name)
        cls.service=Service(base/'db');cls.auth=AuthStore(cls.service);cls.media=MediaStore(cls.service,base/'photos')
        cls.mail=Mailer(mailbox_dir=base/'mail');cls.oauth=OAuthStore(cls.auth,providers={})
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),make_app_handler(cls.service,cls.auth,cls.media,base_http.FakeMatching(),cls.mail,cls.oauth))
        cls.url=f'http://127.0.0.1:{cls.server.server_port}';cls.mail.base_url=cls.url
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.mail.close();cls.tmp.cleanup()
    def register(self,email):
        return self.request('/api/auth/register',{'name':'Prueba HTTP','email':email,'password':'Cuenta prueba 2026!','password_confirmation':'Cuenta prueba 2026!'})
    def token(self,recipient,kind):
        messages=[]
        for path in self.mail.mailbox_dir.glob('*.eml'):
            message=email.message_from_bytes(path.read_bytes())
            if message['To']==recipient:
                body=message.get_payload(decode=True).decode();match=re.search('/'+kind+'#([A-Za-z0-9_-]{43})',body)
                if match:messages.append((path.stat().st_mtime_ns,match[1]))
        return sorted(messages)[-1][1]
    def test_page_parameters_and_mine_scope_cannot_be_overridden(self):
        _,owner,headers=self.register('page-owner@example.test')
        _,other,_=self.register('page-other@example.test')
        cookie=headers['Set-Cookie'].split(';')[0]
        for actor,title in [(owner['user'],'Cámara privada'),(other['user'],'Otro objeto')]:
            self.service.create_report(actor,dict(kind='found',title=title,description='Prueba',category='Page HTTP',location='Edificio 1',event_date='2026-01-01'))
        self.assertEqual(self.request('/api/reports?page=2')[0],401)
        status,result,_=self.request('/api/me/reports?page_size=1&reporter_id='+other['user']['id'],cookie=cookie)
        self.assertEqual(status,200);self.assertEqual(result['total'],1)
        self.assertEqual(result['items'][0]['title'],'Cámara privada')
        result=self.request('/api/reports?q=camara&location=edificio%20no.%201&page_size=9',cookie=cookie)[1]
        self.assertEqual(result['total'],1);self.assertEqual(result['total_pages'],1)
        for path in ['/api/reports?page_size=101','/api/me/reports?page=0','/api/notifications?page_size=101']:
            self.assertEqual(self.request(path,cookie=cookie)[0],400)
        result=self.request('/api/notifications?page=1&page_size=6',cookie=cookie)[1]
        self.assertIn('total',result);self.assertEqual(result['page_size'],6)

    def test_notice_dismiss_restore_require_session_csrf_and_owner(self):
        _,session,headers=self.register('notice-owner@example.test')
        cookie=headers['Set-Cookie'].split(';')[0];csrf=session['csrf_token']
        _,other,other_headers=self.register('notice-other@example.test')
        with self.service.connection() as db:
            notice=NotificationStore.insert_into(db,session['user']['id'],event_key='http-notice',type='match.completed',title='Prueba',message='Aviso de prueba.',target_path='/app')
        route='/api/notifications/'+notice
        self.assertEqual(self.request(route+'/dismiss',{})[0],401)
        self.assertEqual(self.request(route+'/dismiss',{},cookie=cookie)[0],403)
        self.assertEqual(self.request(route+'/dismiss',{},cookie=other_headers['Set-Cookie'].split(';')[0],csrf=other['csrf_token'])[0],404)
        self.assertEqual(self.request(route+'/dismiss',{},cookie=cookie,csrf=csrf)[0],200)
        status,result,_=self.request('/api/notifications',cookie=cookie);self.assertEqual(status,200);self.assertNotIn(notice,[item['id'] for item in result['items']])
        self.assertEqual(self.request(route+'/restore',{},cookie=cookie,csrf=csrf)[0],200)
        self.assertIn(notice,[item['id'] for item in self.request('/api/notifications',cookie=cookie)[1]['items']])

    def test_registration_requires_confirmation_and_policy_server_side(self):
        body={'name':'Prueba','email':'bad@example.test','password':'sin mayusculas123','password_confirmation':'sin mayusculas123'}
        self.assertEqual(self.request('/api/auth/register',body)[0],400)
        body.update(password='Cuenta prueba 2026!',password_confirmation='otra')
        self.assertEqual(self.request('/api/auth/register',body)[0],400)
        del body['password_confirmation'];self.assertEqual(self.request('/api/auth/register',body)[0],400)
    def test_verify_get_does_not_consume_and_post_single_use(self):
        status,session,headers=self.register('verify-http@example.test');self.assertEqual(status,201)
        token=self.token('verify-http@example.test','verify-email')
        self.assertEqual(self.request('/verify-email')[0],200)
        self.assertEqual(self.request('/api/auth/verify-email',{'token':token})[0],200)
        cookie=headers['Set-Cookie'].split(';')[0]
        self.assertTrue(self.request('/api/auth/me',cookie=cookie)[1]['user']['email_verified'])
        self.assertEqual(self.request('/api/auth/verify-email',{'token':token})[0],400)
    def test_recovery_post_rejects_mismatch_and_revokes_session(self):
        _,session,headers=self.register('reset-http@example.test');cookie=headers['Set-Cookie'].split(';')[0]
        known=self.request('/api/auth/forgot-password',{'email':'reset-http@example.test'})
        unknown=self.request('/api/auth/forgot-password',{'email':'unknown-http@example.test'})
        self.assertEqual(known[:2],unknown[:2]);self.assertEqual(unknown[:2],self.request('/api/auth/forgot-password',{'email':'\ud800@example.test'})[:2]);token=self.token('reset-http@example.test','reset-password')
        body={'token':token,'password':'Nueva prueba 2027!','password_confirmation':'mismatch'}
        self.assertEqual(self.request('/api/auth/reset-password',body)[0],400)
        body['password_confirmation']=body['password'];self.assertEqual(self.request('/api/auth/reset-password',body)[0],200)
        self.assertEqual(self.request('/api/auth/me',cookie=cookie)[0],401)
    def test_config_does_not_claim_active_oauth_or_external_email(self):
        status,config,_=self.request('/api/auth/config');self.assertEqual(status,200)
        self.assertEqual(config['providers'],{'google':False,'microsoft':False});self.assertFalse(config['mail']['external_delivery'])
        self.assertEqual(self.request('/api/auth/oauth/google/start')[0],503)
        self.assertEqual(self.request('/var/private-mailbox/')[0],401)
    def test_notifications_metrics_are_protected_and_scoped(self):
        self.assertEqual(self.request('/api/notifications')[0],401)
        _,session,h=self.register('notices-http@example.test');cookie=h['Set-Cookie'].split(';')[0]
        self.assertEqual(self.request('/api/notifications',cookie=cookie)[0],200)
        self.assertEqual(self.request('/api/metrics',cookie=cookie)[0],403)
        self.assertEqual(self.request('/api/notifications/'+'a'*32+'/read',{},cookie,session['csrf_token'])[0],404)
    def test_approval_and_return_prepare_coordination_and_reunion_thanks_emails_without_evidence(self):
        _,finder_s,finder_h=self.register('finder-mail@example.test')
        _,owner_s,owner_h=self.register('owner-mail@example.test')
        finder_cookie=finder_h['Set-Cookie'].split(';')[0]
        owner_cookie=owner_h['Set-Cookie'].split(';')[0]
        self.auth.create_custodian('Responsable Correo','staff-mail@example.test','Cuenta prueba 2026!')
        _,staff_s,staff_h=self.request('/api/auth/login',{'email':'staff-mail@example.test','password':'Cuenta prueba 2026!'})
        staff_cookie=staff_h['Set-Cookie'].split(';')[0]
        _,report,_=self.request('/api/reports',{'kind':'found','title':'Celular rosado','description':'Teléfono plegable','category':'Tecnología','location':'Edificio 1','event_date':'2026-12-10'},finder_cookie,finder_s['csrf_token'])
        _,claim,_=self.request('/api/reports/'+report['id']+'/claims',{'evidence':'EVIDENCIA-PRIVADA-SECRETA'},owner_cookie,owner_s['csrf_token'])
        before=set(self.mail.mailbox_dir.glob('*.eml'))
        self.assertEqual(self.request('/api/claims/'+claim['id']+'/review',{'decision':'approved','pickup_instructions':'Retira en Bienestar Estudiantil de 8 a 4.'},staff_cookie,staff_s['csrf_token'])[0],200)
        after_approve=set(self.mail.mailbox_dir.glob('*.eml'))-before
        self.assertEqual(len(after_approve),1)
        approve_msg=email.message_from_bytes(next(iter(after_approve)).read_bytes())
        approve_body=approve_msg.get_payload(decode=True).decode('utf-8')
        self.assertEqual(approve_msg['To'],'owner-mail@example.test')
        self.assertIn('Celular rosado',approve_body)
        self.assertIn('Retira en Bienestar Estudiantil de 8 a 4.',approve_body)
        self.assertIn('#'+claim['id'][:8].upper(),approve_body)
        self.assertNotIn('EVIDENCIA-PRIVADA-SECRETA',approve_body)
        before_return=set(self.mail.mailbox_dir.glob('*.eml'))
        self.assertEqual(self.request('/api/claims/'+claim['id']+'/return',{},staff_cookie,staff_s['csrf_token'])[0],200)
        after_return=set(self.mail.mailbox_dir.glob('*.eml'))-before_return
        self.assertEqual(len(after_return),1)
        thanks_msg=email.message_from_bytes(next(iter(after_return)).read_bytes())
        thanks_body=thanks_msg.get_payload(decode=True).decode('utf-8')
        self.assertEqual(thanks_msg['To'],'owner-mail@example.test')
        self.assertIn('Celular rosado',thanks_body)
        self.assertIn('Gracias por usar DóndeQuedó',thanks_body)
        self.assertIn('reencontrar',thanks_body)
        self.assertNotIn('EVIDENCIA-PRIVADA-SECRETA',thanks_body)
