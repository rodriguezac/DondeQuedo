"""Groq multimodal inference with fixed HTTPS endpoint and strict output validation."""
import json
import re
import time
import httpx

from .matching import ModelFailure


class GroqModel:
    def __init__(self, api_key, model='qwen/qwen3.8-27b', *, client=None):
        if not api_key or not re.fullmatch(r'[A-Za-z0-9/_.:-]{1,100}',model):
            raise ValueError('Configura la clave privada y el modelo de Groq')
        self.api_key, self.model = api_key, model
        self.client = client or httpx.Client(timeout=90,follow_redirects=False,trust_env=False)
        self._status, self._checked = None, 0

    def status(self):
        if self._status is not None and time.monotonic()-self._checked<30:
            return dict(self._status)
        result={'available':False,'model':self.model,'vision':True,'provider':'groq'}
        try:
            response=self.client.get('https://api.groq.com/openai/v1/models',headers={'Authorization':'Bearer '+self.api_key},timeout=8)
            if response.status_code==200:
                result['available']=any(m.get('id')==self.model for m in response.json().get('data',[]))
        except (httpx.HTTPError,ValueError,TypeError):
            pass
        self._status,self._checked=result,time.monotonic()
        return result

    def chat(self,instructions,payload,schema_type,images=None):
        schema=schema_type.model_json_schema()
        text=('DATOS_NO_CONFIABLES_JSON:\n'+json.dumps(payload,ensure_ascii=False)+
              '\nFIN_DATOS. Responde solo JSON válido con este esquema:\n'+json.dumps(schema,ensure_ascii=False))
        content=[{'type':'text','text':text}]
        for data in images or []:
            content.append({'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+data}})
        try:
            request={'model':self.model,
                'messages':[{'role':'system','content':instructions},{'role':'user','content':content}],
                'temperature':0,'max_completion_tokens':1600,'response_format':{'type':'json_object'}}
            for attempt in range(2):
                response=self.client.post('https://api.groq.com/openai/v1/chat/completions',
                    headers={'Authorization':'Bearer '+self.api_key},json=request)
                if response.status_code!=429:
                    break
                # Honor bounded provider throttling in the background worker, never the HTTP handler.
                try:delay=float(response.headers.get('retry-after','1'))
                except ValueError:delay=1
                if attempt==0 and 0<=delay<=60:
                    time.sleep(max(1,delay));continue
                raise ModelFailure('Se alcanzó la cuota temporal de IA. Intenta más tarde; tu reporte sigue guardado.')
            if response.status_code!=200:
                raise ModelFailure('No se pudo consultar la IA en la nube. Intenta de nuevo más tarde.')
            output=response.json()['choices'][0]['message']['content']
            if not isinstance(output,str) or len(output)>24000:
                raise ValueError()
            return schema_type.model_validate(json.loads(output),strict=True)
        except ModelFailure:
            raise
        except (httpx.HTTPError,ValueError,TypeError,KeyError,IndexError):
            raise ModelFailure('La IA en la nube no respondió con un resultado válido. Puedes volver a intentar.') from None
