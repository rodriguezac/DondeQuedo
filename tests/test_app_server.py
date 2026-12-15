import io
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request,urlopen
from PIL import Image
from campus_recupera.app_server import make_app_handler
from campus_recupera.auth import AuthStore
from campus_recupera.media import MediaStore
from campus_recupera.service import Service

class FakeMatching:
    def status(self): return {'available':False,'vision':False,'model':'test-double'}
    def start(self,actor,source): return {'id':'a'*32,'status':'queued'}

class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.service=Service(Path(cls.tmp.name)/'app.db')
        cls.auth=AuthStore(cls.service)
        cls.media=MediaStore(cls.service,Path(cls.tmp.name)/'private')
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),make_app_handler(cls.service,cls.auth,cls.media,FakeMatching()))
        cls.url=f'http://127.0.0.1:{cls.server.server_port}'
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(); cls.tmp.cleanup()
    def request(self,path,data=None,cookie='',csrf='',origin=True,headers=None):
        h={'Cookie':cookie,'X-CSRF-Token':csrf}
        if origin: h['Origin']=self.url
        if isinstance(data,dict):
            data=json.dumps(data).encode();h['Content-Type']='application/json'
        h.update(headers or {})
        try:
            response=urlopen(Request(self.url+path,data=data,headers=h),timeout=10)
        except HTTPError as error: response=error
        with response:
            raw=response.read()
            body=json.loads(raw) if 'application/json' in response.headers.get('Content-Type','') else raw
            return response.status,body,response.headers
    def account(self,suffix):
        status,session,h=self.request('/api/auth/register',{'name':'Prueba','email':suffix+'@example.test','password':'Prueba privada 123!','password_confirmation':'Prueba privada 123!','profile':'student'})
        self.assertEqual(status,201)
        self.assertNotIn('token',session)
        self.assertIn('HttpOnly',h['Set-Cookie']);self.assertIn('SameSite=Strict',h['Set-Cookie'])
        return h['Set-Cookie'].split(';')[0],session['csrf_token'],session['user']
    def test_authentication_csrf_and_no_role_escalation(self):
        self.assertEqual(self.request('/api/reports',headers={'X-Demo-Role':'custodian'})[0],401)
        cookie,csrf,user=self.account('auth')
        self.assertEqual(user['role'],'member')
        self.assertEqual(self.request('/api/auth/profile',{'profile':'finder'},cookie)[0],403)
        self.assertEqual(self.request('/api/auth/profile',{'profile':'finder'},cookie,'é')[0],403)
        self.assertEqual(self.request('/api/auth/profile',{'profile':'custodian'},cookie,csrf)[0],400)
        self.assertEqual(self.request('/api/auth/profile',{'profile':'finder'},cookie,csrf,origin=False)[0],403)
        self.assertEqual(self.request('/api/auth/logout',{},cookie,csrf)[0],200)
        self.assertEqual(self.request('/api/auth/me',cookie=cookie)[0],401)
    def test_private_photo_and_report_ownership(self):
        cookie,csrf,user=self.account('owner')
        other,other_csrf,_=self.account('other')
        payload={'kind':'found','title':'Botella','description':'Botella azul','category':'Botellas','location':'Biblioteca','event_date':'2026-01-01'}
        status,report,_=self.request('/api/reports',payload,cookie,csrf)
        self.assertEqual(status,201);self.assertTrue(report['can_manage'])
        self.assertFalse(self.request('/api/reports/'+report['id'],cookie=other)[1]['can_manage'])
        output=io.BytesIO();Image.new('RGB',(80,80),'blue').save(output,'PNG')
        path='/api/reports/'+report['id']+'/photos'
        self.assertEqual(self.request(path,output.getvalue(),other,other_csrf,headers={'Content-Type':'image/png'})[0],403)
        status,photo,_=self.request(path,output.getvalue(),cookie,csrf,headers={'Content-Type':'image/png'})
        self.assertEqual(status,201)
        self.assertEqual(self.request(photo['url'])[0],401)
        status,raw,h=self.request(photo['url'],cookie=other)
        self.assertEqual(status,200);self.assertEqual(h['Content-Type'],'image/jpeg')
        self.assertEqual(h['Cache-Control'],'no-store');self.assertTrue(raw.startswith(b'\xff\xd8'))
        self.assertEqual(self.request('/api/me/reports',cookie=cookie)[1]['items'][0]['photos'][0]['id'],photo['id'])
    def test_five_photos_allowed_and_sixth_rejected_by_http(self):
        cookie,csrf,_=self.account('five-photos')
        _,report,_=self.request('/api/reports',{'kind':'found','title':'Objeto ficticio','description':'Cinco vistas',
            'category':'Otros','location':'Parque Pitágoras','event_date':'2026-01-01'},cookie,csrf)
        output=io.BytesIO();Image.new('RGB',(40,40),'green').save(output,'PNG')
        route='/api/reports/'+report['id']+'/photos'
        for _ in range(5):
            self.assertEqual(self.request(route,output.getvalue(),cookie,csrf,headers={'Content-Type':'image/png'})[0],201)
        status,result,_=self.request(route,output.getvalue(),cookie,csrf,headers={'Content-Type':'image/png'})
        self.assertEqual(status,409);self.assertIn('cinco',result['error'])
        self.assertEqual(len(self.request('/api/reports/'+report['id'],cookie=cookie)[1]['photos']),5)

    def test_register_cannot_create_staff_and_untrusted_hosts_denied(self):
        status,body,_=self.request('/api/auth/register',{'name':'X','email':'staff@example.test','password':'Long password123!','password_confirmation':'Long password123!','profile':'student','role':'custodian'})
        self.assertEqual(status,201)
        self.assertEqual(body['user']['role'],'member')
        self.assertEqual(self.request('/health',headers={'Host':'evil.example'})[0],403)

    def test_staff_actions_require_server_role_and_private_evidence_is_scoped(self):
        owner,owner_csrf,_=self.account('reporter')
        claimant,claimant_csrf,_=self.account('claimant')
        payload={'kind':'found','title':'Llave','description':'Llave metálica','category':'Llaves','location':'Aula','event_date':'2026-01-01'}
        _,report,_=self.request('/api/reports',payload,owner,owner_csrf)
        status,claim,_=self.request('/api/reports/'+report['id']+'/claims',{'evidence':'Marca privada ficticia'},claimant,claimant_csrf)
        self.assertEqual(status,201)
        self.assertEqual(self.request('/api/claims/'+claim['id'],cookie=owner)[0],403)
        review='/api/claims/'+claim['id']+'/review'
        self.assertEqual(self.request(review,{'decision':'approved'},owner,owner_csrf,headers={'X-Demo-Role':'custodian'})[0],403)
        self.auth.create_custodian('Responsable de prueba','custodian@example.test','Contraseña de prueba 123!')
        _,session,h=self.request('/api/auth/login',{'email':'custodian@example.test','password':'Contraseña de prueba 123!'})
        staff=h['Set-Cookie'].split(';')[0]
        self.assertEqual(session['user']['role'],'custodian')
        self.assertEqual(self.request(review,{'decision':'approved','pickup_instructions':'Oficina 102, 9:00 a 16:00'},staff,session['csrf_token'])[0],200)
        staff_claims=self.request('/api/claims',cookie=staff)[1]['items']
        self.assertEqual(staff_claims[0]['pickup_instructions'],'Oficina 102, 9:00 a 16:00')
        self.assertEqual(staff_claims[0]['claimant_email'],'claimant@example.test')
        self.assertIsInstance(staff_claims[0]['report_photos'],list)
        member_claims=self.request('/api/claims',cookie=claimant)[1]['items']
        self.assertEqual(member_claims[0]['pickup_instructions'],'Oficina 102, 9:00 a 16:00')
        self.assertNotIn('claimant_email',member_claims[0])
        self.assertEqual(self.request('/api/claims/'+claim['id']+'/return',{},staff,session['csrf_token'])[0],200)
        self.assertEqual(self.request('/api/reports/'+report['id'],cookie=claimant)[1]['status'],'returned')

    def test_edit_report_http_requires_owner_or_staff_and_csrf(self):
        owner,owner_csrf,_=self.account('editor')
        other,other_csrf,_=self.account('stranger')
        payload={'kind':'lost','title':'Botella negra','description':'Con stickers','category':'Botellas','location':'Edificio No. 1','event_date':'2026-01-01'}
        _,report,_=self.request('/api/reports',payload,owner,owner_csrf)
        route='/api/reports/'+report['id']+'/edit'
        self.assertEqual(self.request(route,{'title':'Sin CSRF'},owner)[0],403)
        self.assertEqual(self.request(route,{'title':'Otro usuario'},other,other_csrf)[0],403)
        status,updated,_=self.request(route,{
            'kind':'found','title':'Botella Bubba negra','description':'Con calcomanías y asa verde',
            'category':'Botellas','location':'Edificio de Facilidades Estudiantiles','event_date':'2026-01-02'
        },owner,owner_csrf)
        self.assertEqual(status,200)
        self.assertEqual(updated['kind'],'found')
        self.assertEqual(updated['title'],'Botella Bubba negra')
        self.assertEqual(updated['location'],'Edificio de Facilidades Estudiantiles')
        self.assertTrue(updated['can_manage'])
        self.assertEqual(self.request('/api/reports/'+report['id'],cookie=other)[1]['title'],'Botella Bubba negra')
        output=io.BytesIO();Image.new('RGB',(40,40),'green').save(output,'PNG')
        status,photo,_=self.request('/api/reports/'+report['id']+'/photos',output.getvalue(),owner,owner_csrf,headers={'Content-Type':'image/png'})
        self.assertEqual(status,201)
        del_route='/api/reports/'+report['id']+'/photos/'+photo['id']+'/delete'
        self.assertEqual(self.request(del_route,{},owner)[0],403)
        self.assertEqual(self.request(del_route,{},other,other_csrf)[0],403)
        self.assertEqual(self.request(del_route,{},owner,owner_csrf)[0],200)
        self.assertEqual(self.request(photo['url'],cookie=owner)[0],404)
        self.assertEqual(self.request('/api/reports/'+report['id'],cookie=owner)[1]['photos'],[])
