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


class GeminiDemoModel:
    """Free Gemini for the fixed synthetic catalog; never general user reports."""
    demo_only = True

    def __init__(self, api_key, model='gemini-3.5-flash-lite', *, client=None):
        if not re.fullmatch(r'gemini-[a-z0-9.-]{1,80}',model):
            raise ValueError('Modelo de Gemini inválido')
        self.api_key, self.model = api_key, model
        self.client = client or httpx.Client(timeout=90,follow_redirects=False,trust_env=False)
        self._status, self._checked = None, 0

    def status(self):
        from .demo_catalog import catalog
        if self._status is not None and time.monotonic()-self._checked<30:
            return dict(self._status)
        result={'available':False,'model':self.model,'vision':True,'provider':'gemini',
                'demo_only':True,'demo_report_ids':list(catalog())}
        if self.api_key:
            try:
                response=self.client.get('https://generativelanguage.googleapis.com/v1beta/models/'+self.model,
                    headers={'x-goog-api-key':self.api_key},timeout=8)
                result['available']=response.status_code==200
            except httpx.HTTPError:
                pass
        self._status,self._checked=result,time.monotonic()
        return dict(result)

    def chat(self,instructions,payload,schema_type,images=None):
        from .demo_catalog import allowed_report
        # Guard both attribute extraction and comparison before any external request.
        reports=([payload] if 'report_id' in payload else
                 [item.get('report',{}) for item in [payload.get('source',{})]+payload.get('candidates',[])])
        if not reports or not all(allowed_report({**r,'id':r.get('report_id')}) for r in reports):
            raise ModelFailure('Gemini gratuito solo admite los objetos ficticios de la demo.')
        if not self.api_key:
            raise ModelFailure('Falta configurar la clave privada de Gemini.')
        text=('DATOS_NO_CONFIABLES_JSON:\n'+json.dumps(payload,ensure_ascii=False)+
              '\nFIN_DATOS. Responde solo JSON válido con este esquema:\n'+json.dumps(schema_type.model_json_schema(),ensure_ascii=False))
        parts=[{'text':text}]+[{'inlineData':{'mimeType':'image/jpeg','data':data}} for data in images or []]
        request={'systemInstruction':{'parts':[{'text':instructions}]},
                 'contents':[{'role':'user','parts':parts}],
                 'generationConfig':{'temperature':0,'maxOutputTokens':2048,'responseMimeType':'application/json'}}
        try:
            for attempt in range(2):
                response=self.client.post('https://generativelanguage.googleapis.com/v1beta/models/'+self.model+':generateContent',
                                          headers={'x-goog-api-key':self.api_key},json=request)
                if response.status_code not in (502,503,504) or attempt:
                    break
                # A single bounded retry for a transient provider outage, inside the worker.
                time.sleep(1)
            if response.status_code==429:
                raise ModelFailure('Se alcanzó la cuota gratuita de Gemini. Espera y vuelve a intentar.')
            if response.status_code!=200:
                raise ModelFailure('Gemini no está disponible en este momento. Puedes volver a intentar.')
            candidate=response.json()['candidates'][0]
            if candidate.get('finishReason')!='STOP':
                raise ValueError()
            output=''.join(part.get('text','') for part in candidate['content']['parts'] if not part.get('thought'))
            if not output or len(output)>24000:
                raise ValueError()
            return schema_type.model_validate(json.loads(output),strict=True)
        except ModelFailure:
            raise
        except (httpx.HTTPError,ValueError,TypeError,KeyError,IndexError):
            raise ModelFailure('Gemini no devolvió un resultado válido. Puedes volver a intentar.') from None
