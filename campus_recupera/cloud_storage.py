"""Private Supabase Storage adapter; only the server holds the service key."""
import re
import httpx
from .service import DomainError


class SupabasePhotos:
    def __init__(self, url, key, bucket='dondequedo-photos', *, client=None):
        if not re.fullmatch(r'https://[a-z0-9-]+\.supabase\.co', url or ''):
            raise ValueError('Configura la URL HTTPS del proyecto Supabase')
        if not key or not re.fullmatch(r'[a-z0-9-]{3,63}', bucket):
            raise ValueError('Configura clave privada y bucket de Supabase')
        self.base = url+'/storage/v1'
        self.bucket = bucket
        self.headers = {'apikey': key}
        if not key.startswith('sb_secret_'):
            self.headers['Authorization'] = 'Bearer '+key
        self.client = client or httpx.Client(timeout=20, follow_redirects=False, trust_env=False)
        self.ensure_private_bucket()

    def _request(self, method, path, **kwargs):
        try:
            response = self.client.request(method,self.base+path,headers={**self.headers,**kwargs.pop('headers',{})},**kwargs)
            if response.status_code >= 300:
                raise ValueError()
            return response
        except (httpx.HTTPError, ValueError):
            raise DomainError('No se pudo acceder al almacenamiento privado. Intenta de nuevo.',503) from None

    def ensure_private_bucket(self):
        try:
            response = self.client.get(self.base+'/bucket/'+self.bucket, headers=self.headers)
            # Storage returns HTTP 400 with an embedded 404 for absent buckets.
            missing = response.status_code == 404 or (response.status_code == 400
                and str(response.json().get('statusCode')) == '404'
                and response.json().get('error') == 'Bucket not found')
            if missing:
                response = self._request('POST','/bucket',json={'id':self.bucket,'name':self.bucket,
                    'public':False,'file_size_limit':6*1024*1024,'allowed_mime_types':['image/jpeg']})
                return
            if response.status_code != 200 or response.json().get('public') is not False:
                raise ValueError()
        except (httpx.HTTPError, ValueError):
            raise ValueError('El bucket debe existir y ser privado; verifica Supabase') from None

    @staticmethod
    def _name(name):
        if not re.fullmatch(r'[0-9a-f]{32}\.jpg',name or ''):
            raise DomainError('Fotografía no encontrada',404)
        return name

    def put(self, name, content):
        self._request('POST','/object/'+self.bucket+'/'+self._name(name),
                      content=content,headers={'Content-Type':'image/jpeg','x-upsert':'false'})

    def get(self, name):
        response = self._request('GET','/object/authenticated/'+self.bucket+'/'+self._name(name))
        if len(response.content)>6*1024*1024:
            raise DomainError('Fotografía no disponible',503)
        return response.content

    def delete(self, name):
        self._request('DELETE','/object/'+self.bucket,json={'prefixes':[self._name(name)]})
