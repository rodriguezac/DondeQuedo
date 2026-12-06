"""OIDC Google/Microsoft: código, PKCE, nonce y state ligado al navegador."""
import base64
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
from urllib.parse import urlsplit
from uuid import uuid4

import jwt
from jwt import PyJWKClient
from requests_oauthlib import OAuth2Session
from .auth import digest, SESSION_TTL_SECONDS
from .service import DomainError, timestamp


class OAuthStore:
    def __init__(self, auth, base_url='http://127.0.0.1:8765', providers=None):
        self.auth=auth;self.service=auth.service
        parsed=urlsplit(base_url)
        if (parsed.scheme not in ('http','https') or not parsed.hostname or parsed.path not in ('','/')
            or parsed.query or parsed.fragment or parsed.username or parsed.password
            or (parsed.scheme=='http' and parsed.hostname not in ('127.0.0.1','localhost','::1'))):
            raise ValueError('Origen OAuth inválido')
        self.base_url=base_url.rstrip('/')
        tenant=os.environ.get('DQ_MICROSOFT_TENANT','common')
        if tenant not in ('common','organizations','consumers') and not re.fullmatch(r'[a-fA-F0-9-]{36}',tenant):
            raise ValueError('Tenant Microsoft inválido')
        self.providers=providers if providers is not None else {
            'google':{'client_id':os.environ.get('DQ_GOOGLE_CLIENT_ID',''),'client_secret':os.environ.get('DQ_GOOGLE_CLIENT_SECRET','')},
            'microsoft':{'client_id':os.environ.get('DQ_MICROSOFT_CLIENT_ID',''),'client_secret':os.environ.get('DQ_MICROSOFT_CLIENT_SECRET',''),'tenant':tenant}}
        with self.service.connection() as db:
            db.executescript('''CREATE TABLE IF NOT EXISTS oauth_states (
                state_hash TEXT PRIMARY KEY, browser_hash TEXT NOT NULL, provider TEXT NOT NULL,
                nonce TEXT NOT NULL, verifier TEXT NOT NULL, link_user_id TEXT, link_session_hash TEXT,
                expires_at REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS oauth_identities (
                provider TEXT NOT NULL, issuer TEXT NOT NULL, subject TEXT NOT NULL,
                user_id TEXT NOT NULL REFERENCES users(id), created_at TEXT NOT NULL,
                PRIMARY KEY(provider,issuer,subject));''')

    def status(self):
        return {p:bool(self.providers.get(p,{}).get('client_id') and self.providers.get(p,{}).get('client_secret')) for p in ('google','microsoft')}

    def _config(self, provider):
        if provider not in ('google','microsoft') or not self.status()[provider]:
            raise DomainError('Este proveedor requiere configurar sus credenciales de acceso',503)
        return self.providers[provider]

    def endpoints(self, provider):
        config=self._config(provider)
        if provider=='google':
            return ('https://accounts.google.com/o/oauth2/v2/auth','https://oauth2.googleapis.com/token','https://www.googleapis.com/oauth2/v3/certs')
        tenant=config.get('tenant','common')
        return (f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize',f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token',f'https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys')

    def begin(self, provider, link_user_id=None, link_session_token=None):
        config=self._config(provider)
        if link_user_id and self.auth.resolve(link_session_token)['user']['id']!=link_user_id:
            raise DomainError('Inicia sesión para vincular una cuenta',401)
        state,browser,nonce,verifier=[secrets.token_urlsafe(32) for _ in range(4)]
        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
        with self.service.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            if link_user_id and db.execute('SELECT 1 FROM users WHERE id=?',(link_user_id,)).fetchone() is None:
                raise DomainError('Inicia sesión para vincular una cuenta',401)
            db.execute('DELETE FROM oauth_states WHERE expires_at<=?',(time.time(),))
            db.execute('INSERT INTO oauth_states VALUES(?,?,?,?,?,?,?,?)',(digest(state),digest(browser),provider,nonce,verifier,link_user_id,digest(link_session_token) if link_user_id else None,time.time()+600))
        client=OAuth2Session(config['client_id'],redirect_uri=self.base_url+'/api/auth/oauth/'+provider+'/callback',scope=['openid','email','profile'],state=state)
        url,_=client.authorization_url(self.endpoints(provider)[0],nonce=nonce,code_challenge=challenge,code_challenge_method='S256',prompt='select_account')
        return {'url':url,'browser_token':browser}

    def _take_state(self, provider, state, browser):
        if any(not isinstance(v,str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}',v) for v in (state,browser)):
            raise DomainError('El acceso externo caducó o no pertenece a este navegador',400)
        with self.service.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT * FROM oauth_states WHERE state_hash=? AND provider=? AND expires_at>?',(digest(state),provider,time.time())).fetchone()
            if not row or not hmac.compare_digest(row['browser_hash'],digest(browser)):
                raise DomainError('El acceso externo caducó o no pertenece a este navegador',400)
            db.execute('DELETE FROM oauth_states WHERE state_hash=?',(digest(state),))
        return dict(row)

    def _exchange(self, provider, code, context):
        config=self._config(provider)
        client=OAuth2Session(config['client_id'],redirect_uri=self.base_url+'/api/auth/oauth/'+provider+'/callback',scope=['openid','email','profile'])
        return client.fetch_token(self.endpoints(provider)[1],code=code,client_secret=config['client_secret'],include_client_id=True,code_verifier=context['verifier'],timeout=10)

    def _decode(self, provider, raw):
        config=self._config(provider)
        key=PyJWKClient(self.endpoints(provider)[2],timeout=10).get_signing_key_from_jwt(raw).key
        # Unverified claims are used only to select a syntactically constrained issuer;
        # all accepted values are then signature/issuer/audience validated below.
        preview=jwt.decode(raw,options={'verify_signature':False})
        if provider=='google':
            issuers=['https://accounts.google.com','accounts.google.com']
        else:
            tid=preview.get('tid','')
            if not isinstance(tid,str) or not re.fullmatch(r'[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}',tid):
                raise ValueError('Tenant inválido')
            allowed=config.get('tenant','common')
            personal='9188040d-6c67-4c5b-b112-36a304b66dad'
            if (allowed=='organizations' and tid==personal) or (allowed=='consumers' and tid!=personal) or (allowed not in ('common','organizations','consumers') and tid.casefold()!=allowed.casefold()):
                raise ValueError('Tenant no permitido')
            issuers=[f'https://login.microsoftonline.com/{tid}/v2.0']
        claims=jwt.decode(raw,key,algorithms=['RS256'],audience=config['client_id'],issuer=issuers,
            options={'require':['exp','iat','iss','aud','sub','nonce']},leeway=30)
        if (isinstance(claims.get('aud'),list) and len(claims['aud'])>1 and claims.get('azp')!=config['client_id']) or claims.get('azp',config['client_id'])!=config['client_id']:
            raise ValueError('Destinatario autorizado inválido')
        return claims

    def complete(self, provider, state, browser, code, actor=None):
        context=self._take_state(provider,state,browser)
        if not isinstance(code,str) or not 1<=len(code)<=4096:
            raise DomainError('Código de acceso externo inválido')
        if context['link_user_id']:
            with self.service.connection() as db:
                valid=db.execute('SELECT 1 FROM sessions WHERE token_hash=? AND user_id=? AND expires_at>?',(context['link_session_hash'],context['link_user_id'],time.time())).fetchone()
            if not valid or (actor and actor.get('id')!=context['link_user_id']):
                raise DomainError('Inicia sesión otra vez antes de vincular esta cuenta',401)
        try:
            token=self._exchange(provider,code,context)
            claims=self._decode(provider,token['id_token'])
            if not isinstance(claims.get('nonce'),str) or not hmac.compare_digest(claims['nonce'].encode(),context['nonce'].encode()):
                raise ValueError('Nonce inválido')
            if not isinstance(claims.get('sub'),str) or not 1<=len(claims['sub'])<=255:
                raise ValueError('Identidad inválida')
        except Exception:
            raise DomainError('No se pudo validar el acceso con el proveedor',401) from None
        user_id=self._identity_user(provider,claims,context['link_user_id'])
        return self._session(user_id)

    def _identity_user(self, provider, claims, link_user_id):
        issuer,subject=claims['iss'],claims['sub']
        with self.service.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            identity=db.execute('SELECT user_id FROM oauth_identities WHERE provider=? AND issuer=? AND subject=?',(provider,issuer,subject)).fetchone()
            if identity:
                if link_user_id and identity['user_id']!=link_user_id:
                    raise DomainError('Esa identidad ya pertenece a otra cuenta de DóndeQuedó',409)
                return identity['user_id']
            user_id=link_user_id
            if user_id is None:
                email=self.auth._email(claims.get('email'))
                if db.execute('SELECT 1 FROM users WHERE email=?',(email,)).fetchone():
                    raise DomainError('Ya existe una cuenta con ese correo. Entra con tu contraseña y vincula el proveedor desde tu cuenta.',409)
                if provider=='google' and claims.get('email_verified') is not True:
                    raise DomainError('Google no confirmó la verificación del correo',401)
                name=claims.get('name','Miembro de la comunidad')
                if not isinstance(name,str):name='Miembro de la comunidad'
                name=''.join(c for c in name if ord(c)>=32 and ord(c)!=127)[:80].strip() or 'Miembro de la comunidad'
                user_id=uuid4().hex
                password_hash=self.auth.hasher.hash('OAuth2026!'+secrets.token_urlsafe(40))
                verified=int(provider=='google' and claims.get('email_verified') is True)
                try:
                    db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?,?)',(user_id,name,email,password_hash,'member','student',verified,timestamp()))
                except sqlite3.IntegrityError:
                    raise DomainError('La cuenta ya existe; inicia sesión para vincularla',409)
            db.execute('INSERT INTO oauth_identities VALUES(?,?,?,?,?)',(provider,issuer,subject,user_id,timestamp()))
            self.service.audit(db,{'id':user_id},'oauth.linked',user_id)
        return user_id

    def _session(self, user_id):
        token,csrf=secrets.token_urlsafe(32),secrets.token_urlsafe(32)
        now=time.time()
        with self.service.connection() as db:
            user=db.execute('SELECT * FROM users WHERE id=?',(user_id,)).fetchone()
            if user is None:raise DomainError('Cuenta no encontrada',401)
            db.execute('INSERT INTO sessions VALUES(?,?,?,?,?)',(digest(token),user_id,csrf,now,now+SESSION_TTL_SECONDS))
        return {'user':self.auth._public(user),'token':token,'csrf_token':csrf}
