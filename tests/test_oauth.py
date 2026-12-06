import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
from urllib.parse import parse_qs,urlsplit
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from campus_recupera.auth import AuthStore
from campus_recupera.oauth import OAuthStore
from campus_recupera.service import Service,DomainError

class OAuthTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.s=Service(Path(self.tmp.name)/'db');self.auth=AuthStore(self.s)
        self.oauth=OAuthStore(self.auth,providers={'google':{'client_id':'client','client_secret':'secret'},'microsoft':{'client_id':'msclient','client_secret':'mssecret','tenant':'common'}})
        self.key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    def tearDown(self):self.tmp.cleanup()
    def context(self,provider='google',**kw):
        begun=self.oauth.begin(provider,**kw);state=parse_qs(urlsplit(begun['url']).query)['state'][0]
        with self.s.connection() as db:row=db.execute('SELECT * FROM oauth_states').fetchone()
        return begun,state,dict(row)
    def complete(self,begun,state,row,provider='google',**claims):
        payload={'iss':'https://accounts.google.com','aud':'client','sub':'external-sub','nonce':row['nonce'],'iat':int(time.time()),'exp':int(time.time())+300,'email':'social@example.test','email_verified':True,'name':'Persona externa'};payload.update(claims)
        token=jwt.encode(payload,self.key,algorithm='RS256',headers={'kid':'test'})
        with patch.object(self.oauth,'_exchange',return_value={'id_token':token}),patch('campus_recupera.oauth.PyJWKClient') as jwks:
            jwks.return_value.get_signing_key_from_jwt.return_value=Mock(key=self.key.public_key())
            return self.oauth.complete(provider,state,begun['browser_token'],'authorization-code')
    def test_authorize_has_state_nonce_and_pkce_and_no_secret(self):
        begun,state,row=self.context();query=parse_qs(urlsplit(begun['url']).query)
        self.assertEqual(query['code_challenge_method'],['S256']);self.assertIn('nonce',query);self.assertNotIn('client_secret',query)
        self.assertNotEqual(row['state_hash'],state);self.assertNotEqual(row['browser_hash'],begun['browser_token'])
    def test_signed_identity_creates_member_session_and_no_auto_staff(self):
        begun,state,row=self.context();result=self.complete(begun,state,row,role='custodian')
        self.assertEqual(result['user']['role'],'member');self.assertTrue(result['user']['email_verified']);self.assertEqual(self.auth.resolve(result['token'])['user']['id'],result['user']['id'])
    def test_browser_binding_expiry_and_replay(self):
        begun,state,row=self.context()
        with self.assertRaises(DomainError):self.oauth.complete('google',state,'b'*43,'code')
        self.complete(begun,state,row)
        with self.assertRaises(DomainError):self.complete(begun,state,row)
    def test_nonce_audience_issuer_expiry_and_signature_rejected(self):
        for changes in [{'nonce':'wrong'},{'aud':'another-client'},{'iss':'https://evil.example'},{'exp':int(time.time())-60},{'azp':'evil'},{'aud':['client','other']},{'email_verified':False}]:
            with self.subTest(changes=changes):
                begun,state,row=self.context()
                with self.assertRaises(DomainError):self.complete(begun,state,row,**changes)
    def test_existing_email_does_not_link_automatically(self):
        self.auth.register({'name':'Local','email':'social@example.test','password':'Cuenta local 2026!'})
        begun,state,row=self.context()
        with self.assertRaises(DomainError) as error:self.complete(begun,state,row)
        self.assertEqual(error.exception.status,409)
        with self.s.connection() as db:self.assertEqual(db.execute('SELECT count(*) FROM oauth_identities').fetchone()[0],0)
    def test_explicit_link_requires_original_session_still_valid(self):
        user=self.auth.register({'name':'Local','email':'local@example.test','password':'Cuenta local 2026!'})
        session=self.auth.login(user['email'],'Cuenta local 2026!')
        begun,state,row=self.context(link_user_id=user['id'],link_session_token=session['token'])
        result=self.complete(begun,state,row);self.assertEqual(result['user']['id'],user['id'])
        begun,state,row=self.context(link_user_id=user['id'],link_session_token=session['token'])
        self.auth.logout(session['token'])
        with self.assertRaises(DomainError):self.complete(begun,state,row)
    def test_disabled_provider_is_unavailable(self):
        self.oauth.providers['google']={}
        self.assertFalse(self.oauth.status()['google'])
        with self.assertRaises(DomainError) as error:self.oauth.begin('google')
        self.assertEqual(error.exception.status,503)
    def test_microsoft_issuer_and_tenant_are_validated(self):
        tenant='12345678-1234-1234-1234-123456789012'
        begun,state,row=self.context('microsoft')
        result=self.complete(begun,state,row,'microsoft',aud='msclient',tid=tenant,iss='https://login.microsoftonline.com/'+tenant+'/v2.0',email_verified=False)
        self.assertFalse(result['user']['email_verified'])
        self.oauth.providers['microsoft']['tenant']='organizations'
        begun,state,row=self.context('microsoft')
        personal='9188040d-6c67-4c5b-b112-36a304b66dad'
        with self.assertRaises(DomainError):self.complete(begun,state,row,'microsoft',aud='msclient',tid=personal,iss='https://login.microsoftonline.com/'+personal+'/v2.0')

    def test_wrong_signing_key_is_rejected(self):
        begun,state,row=self.context()
        forged_key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        token=jwt.encode({'iss':'https://accounts.google.com','aud':'client','sub':'forged','nonce':row['nonce'],'iat':int(time.time()),'exp':int(time.time())+300,'email':'forged@example.test','email_verified':True},forged_key,algorithm='RS256')
        with patch.object(self.oauth,'_exchange',return_value={'id_token':token}),patch('campus_recupera.oauth.PyJWKClient') as jwks:
            jwks.return_value.get_signing_key_from_jwt.return_value=Mock(key=self.key.public_key())
            with self.assertRaises(DomainError):self.oauth.complete('google',state,begun['browser_token'],'code')
