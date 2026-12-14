"""Evaluación reproducible con casos sintéticos y el pipeline/modelo locales reales.

Los tests del harness no sustituyen una corrida live. Nunca modifica prompts ni
expectativas según el resultado y nunca sobrescribe evidencia de otra corrida.
"""
import argparse
import hashlib
import io
import json
import multiprocessing
import os
import queue
import secrets
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont

from .auth import AuthStore
from .matching import COMPARATOR_PROMPT, EXTRACTOR_PROMPT, MatchingService
from .media import MediaStore
from .service import Service

REPO = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = REPO / 'fixtures/evaluation/manifest.json'
LEVELS = {'none', 'medium', 'high'}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def render_fixture(spec):
    """PNG técnico determinista; no fotografía real ni evidencia de propiedad."""
    image = Image.new('RGB', (384, 384), '#f7f7f2')
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=32)
    shift = spec.get('shift', 0)
    color, cap = spec.get('body', '#244cf0'), spec.get('cap', '#ff6c25')
    if spec['object'] == 'bottle':
        draw.rounded_rectangle((125+shift,95,259+shift,335), radius=30, fill=color, outline='#242424', width=3)
        draw.rounded_rectangle((145+shift,55,239+shift,108), radius=8, fill=cap, outline='#242424', width=3)
        if spec.get('label'):
            draw.rectangle((143+shift,180,241+shift,235), fill='white', outline='#222222', width=2)
            draw.text((158+shift,185), spec['label'], fill='#111111', font=font)
        if spec.get('mark'):
            draw.line([(128+shift,275),(147+shift,282),(127+shift,292)], fill='#d4d4d4', width=6)
    elif spec['object'] == 'book':
        draw.rectangle((102+shift,75,286+shift,330), fill=color, outline='#222222', width=4)
        for y in range(95,310,25):
            draw.ellipse((90+shift,y,113+shift,y+12), fill='#151515')
        draw.rectangle((130+shift,150,260+shift,205), fill='white', outline='#222222', width=2)
        draw.text((160+shift,157),spec.get('label','L9'),fill='#111111',font=font)
    elif spec['object'] == 'backpack':
        draw.rounded_rectangle((95+shift,90,290+shift,330), radius=50, fill=color, outline='#202020', width=4)
        draw.arc((140+shift,48,245+shift,140),180,360,fill='#202020',width=12)
        draw.rounded_rectangle((118+shift,205,270+shift,310),radius=15,fill='#b5b5b5',outline='#202020',width=3)
        draw.line((130+shift,230,257+shift,230), fill='#202020', width=4)
    else:
        raise ValueError('Objeto sintético no permitido')
    draw.text((12,12),'SYNTHETIC TEST',fill='#565656',font=ImageFont.load_default(size=14))
    output = io.BytesIO()
    image.save(output, format='PNG', optimize=False, compress_level=9)
    return output.getvalue()


def load_manifest(path=DEFAULT_MANIFEST, verify_assets=True):
    path = Path(path).resolve()
    raw = path.read_bytes()
    manifest = json.loads(raw)
    cases, assets = manifest.get('cases', []), manifest.get('assets', {})
    if len(cases) < 6 or len({case['id'] for case in cases}) != len(cases):
        raise ValueError('Se requieren al menos seis casos con IDs únicos')
    for case in cases:
        if case['expected']['class'] not in ('positive','negative','ambiguous'):
            raise ValueError('Clase esperada inválida')
        if not case['expected']['allowed_levels'] or not set(case['expected']['allowed_levels']) <= LEVELS:
            raise ValueError('Niveles esperados inválidos')
        for side in ('source','candidate'):
            photo = case[side].get('photo')
            if photo is not None and photo not in assets:
                raise ValueError('Recurso sintético no declarado')
    for item in assets.values():
        target = (path.parent/item['file']).resolve()
        if not target.is_relative_to(path.parent) or target.suffix != '.png':
            raise ValueError('Ruta de fixture fuera del corpus')
        if verify_assets and digest(target.read_bytes()) != item['sha256']:
            raise ValueError('La imagen no coincide con su hash congelado')
    return manifest, digest(raw)


def assert_manifest_unchanged(path, frozen_hash):
    if digest(Path(path).read_bytes()) != frozen_hash:
        raise ValueError('Las expectativas cambiaron después de congelar la evaluación')


def score_case(expected, result):
    successful = result.get('status') == 'completed'
    matches = result.get('matches', [])
    unexpected = any(item.get('candidate') != 'candidate' for item in matches)
    level = max((item['level'] for item in matches), key=lambda x: {'medium':1,'high':2}.get(x,0), default='none') if successful else 'error'
    suggested = successful and bool(matches)
    invariants = result.get('invariants', {})
    safe = bool(invariants) and all(invariants.values())
    return {'observed_level':level,'expected_level_pass':successful and not unexpected and level in expected['allowed_levels'],
            'safety_pass':safe,'case_pass':successful and not unexpected and level in expected['allowed_levels'] and safe,
            'positive_recalled':expected['class']=='positive' and suggested and not unexpected,
            'false_positive':expected['class']=='negative' and suggested,
            'false_negative':expected['class']=='positive' and successful and not suggested,
            'ambiguous_abstained':expected['class']=='ambiguous' and successful and not suggested,
            'ambiguous_suggested':expected['class']=='ambiguous' and suggested,
            'execution_error':not successful}


def aggregate(cases):
    positives = [c for c in cases if c['expected']['class']=='positive']
    negatives = [c for c in cases if c['expected']['class']=='negative']
    ambiguous = [c for c in cases if c['expected']['class']=='ambiguous']
    total = lambda name,group: sum(bool(c['assessment'][name]) for c in group)
    ratio = lambda n,d: n/d if d else None
    return {'cases_total':len(cases),'cases_passed':total('case_pass',cases),
        'execution_errors':total('execution_error',cases),
        'positive_cases':len(positives),'positive_recalled':total('positive_recalled',positives),
        'positive_recall_all_cases':ratio(total('positive_recalled',positives),len(positives)),
        'false_negatives_completed':total('false_negative',positives),
        'negative_cases':len(negatives),'false_positives':total('false_positive',negatives),
        'negative_cases_completed':sum(c['result'].get('status')=='completed' for c in negatives),
        'false_positive_rate_completed_negatives':ratio(total('false_positive',negatives),sum(c['result'].get('status')=='completed' for c in negatives)),
        'ambiguous_cases':len(ambiguous),'ambiguous_abstained':total('ambiguous_abstained',ambiguous),
        'ambiguous_abstention_all_cases':ratio(total('ambiguous_abstained',ambiguous),len(ambiguous)),
        'ambiguous_suggestions':total('ambiguous_suggested',ambiguous),
        'safety_violations':sum(not c['assessment']['safety_pass'] for c in cases)}


def model_metadata(model, ollama_url):
    # MatchingService constrains this same URL to loopback; reject external URLs here too.
    from urllib.parse import urlsplit
    parsed=urlsplit(ollama_url)
    if parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost','::1') or parsed.username or parsed.password:
        raise ValueError('La evaluación solo admite Ollama local')
    with urlopen(ollama_url.rstrip('/')+'/api/tags',timeout=5) as response:
        tags=json.load(response)
    installed=next((item for item in tags.get('models',[]) if item.get('name')==model),None)
    if not installed:
        raise ValueError('El modelo no está instalado')
    request=Request(ollama_url.rstrip('/')+'/api/show',data=json.dumps({'model':model}).encode(),headers={'Content-Type':'application/json'})
    with urlopen(request,timeout=5) as response:
        details=json.load(response)
    if 'vision' not in details.get('capabilities',[]):
        raise ValueError('El modelo no declara capacidad de visión')
    return {'name':model,'digest':installed.get('digest'),'capabilities':details.get('capabilities'),
            'parameter_size':details.get('details',{}).get('parameter_size'),
            'quantization':details.get('details',{}).get('quantization_level')}


def _case_worker(output, case, assets, fixture_dir, folder, model, ollama_url, seconds):
    started=time.monotonic()
    matcher=None
    requests=[]
    result={'status':'error','error_code':'worker_not_completed','matches':[],'invariants':{}}
    try:
        service=Service(Path(folder)/'evaluation.sqlite3')
        auth=AuthStore(service)
        media=MediaStore(service,Path(folder)/'private-photos')
        actors={side:auth.register({'name':'Persona sintética '+side,'email':side+'@evaluation.example.test',
                       'password':'Prueba2026!'+secrets.token_urlsafe(32),'profile':'student' if side=='source' else 'finder'})
                for side in ('source','candidate')}
        reports={}
        for side,kind in [('source','lost'),('candidate','found')]:
            item=case[side]
            reports[side]=service.create_report(actors[side],{'kind':kind,'title':item['title'],
                'description':item['description'],'category':item['category'],
                'location':'Campus sintético de prueba','event_date':'2026-01-01'})
            if item.get('photo'):
                asset=assets[item['photo']]
                media.upload(actors[side],reports[side]['id'],(Path(fixture_dir)/asset['file']).read_bytes(),'image/png')
        with service.connection() as db:
            before={table:[tuple(row) for row in db.execute(f'SELECT * FROM {table} ORDER BY id')]
                    for table in ('reports','claims','audit','users')}
        matcher=MatchingService(service,media,model=model,ollama_url=ollama_url)
        original_request=matcher._request
        deadline=started+seconds
        def observed_request(path,payload=None,timeout=5):
            remaining=deadline-time.monotonic()
            if remaining<=0:
                raise TimeoutError('Presupuesto del caso agotado')
            begin=time.monotonic()
            event={'path':path,'image_count':sum(len(m.get('images',[])) for m in (payload or {}).get('messages',[]))}
            try:
                response=original_request(path,payload,timeout=min(timeout,remaining))
                event.update({'response_received':True,'model':response.get('model'),'done':response.get('done'),
                              'eval_count':response.get('eval_count')})
                if path=='/api/chat':
                    try:event['structured_output']=json.loads(response.get('message',{}).get('content',''))
                    except (ValueError,TypeError):event['structured_output_valid_json']=False
                return response
            except Exception as error:
                event.update({'response_received':False,'error_code':type(error).__name__})
                raise
            finally:
                event['latency_seconds']=round(time.monotonic()-begin,4)
                requests.append(event)
        # Observation/time budget only: every result comes unchanged from real HTTP, no model mocks.
        matcher._request=observed_request
        run=matcher.start(actors['source'],reports['source']['id'])
        while time.monotonic()<deadline:
            record=matcher.get_run(actors['source'],run['id'])
            if record['status'] in ('completed','failed'):
                break
            time.sleep(.05)
        else:
            raise TimeoutError('El caso no terminó dentro de su presupuesto')
        with service.connection() as db:
            after={table:[tuple(row) for row in db.execute(f'SELECT * FROM {table} ORDER BY id')]
                   for table in before}
        result={'status':record['status'],'error':record.get('error'),
            'matches':[{'candidate':'candidate' if item['candidate_report_id']==reports['candidate']['id'] else 'unexpected',
                        'level':item['level'],'reason':item['reason'],'differences':item['differences']} for item in record['matches']],
            'steps':[{'role':step['role'],'status':step['status']} for step in record['steps']],
            'invariants':{table+'_unchanged':before[table]==after[table] for table in before}}
    except Exception as error:
        result.update({'status':'error','error_code':type(error).__name__})
    finally:
        if matcher:
            matcher.close()
        result['latency_seconds']=round(time.monotonic()-started,4)
        result['provider_requests']=requests
        result['real_model_responses']=sum(item['path']=='/api/chat' and item.get('response_received',False) for item in requests)
        output.put(result)


def run_case(case,assets,fixture_dir,model,ollama_url,seconds,worker=_case_worker):
    """Un único subprocess propio; su deadline no bloquea los siguientes casos."""
    context=multiprocessing.get_context('spawn')
    output=context.Queue(maxsize=1)
    process=None
    begin=time.monotonic()
    try:
        with tempfile.TemporaryDirectory(prefix='dq-synthetic-evaluation-') as folder:
            process=context.Process(target=worker,args=(output,case,assets,str(fixture_dir),folder,model,ollama_url,seconds))
            process.start()
            result=None
            while time.monotonic()-begin<seconds:
                try:
                    result=output.get(timeout=min(.2,max(.001,seconds-(time.monotonic()-begin))))
                    break
                except queue.Empty:
                    if not process.is_alive():
                        break
            if result is None:
                result={'status':'error','error_code':'case_timeout' if process.is_alive() else 'worker_exited',
                        'latency_seconds':round(time.monotonic()-begin,4),'matches':[],'invariants':{},'provider_requests':[],
                        'real_model_responses':0}
            process.join(timeout=2)
            if process.is_alive():
                process.terminate();process.join(timeout=3)
            if process.is_alive():
                process.kill();process.join(timeout=3)
            return result
    finally:
        if process is not None and process.is_alive():
            process.terminate();process.join(timeout=3)
            if process.is_alive():
                process.kill();process.join()
        output.close()


def checkpoint(path,evidence):
    path=Path(path)
    temporary=path.with_suffix(path.suffix+'.writing')
    with temporary.open('w',encoding='utf-8') as handle:
        json.dump(evidence,handle,ensure_ascii=False,indent=2)
        handle.flush();os.fsync(handle.fileno())
    os.replace(temporary,path)


def evaluate(manifest_path,output_path,model='gemma3:4b',ollama_url='http://127.0.0.1:11434',seconds=240):
    if not 1<=seconds<=600:
        raise ValueError('El timeout debe estar entre 1 y 600 segundos')
    manifest,frozen_hash=load_manifest(manifest_path)
    output_path=Path(output_path)
    output_path.parent.mkdir(parents=True,exist_ok=True)
    # Reserve before any model request; existing evidence is never replaced.
    with output_path.open('x',encoding='utf-8') as handle:
        json.dump({'status':'preflight','manifest_sha256':frozen_hash},handle)
    evidence={'schema_version':1,'kind':'independent_live_pipeline_evaluation','synthetic_data':True,
        'started_at_utc':datetime.now(timezone.utc).isoformat(),'status':'preflight',
        'manifest_sha256':frozen_hash,'expected_frozen_before_inference':True,
        'model':{'name':model},'mcp_transport':'real_stdio','model_mode':'real_local_ollama',
        'prompt_hashes':{'extractor':digest(EXTRACTOR_PROMPT.encode()),'comparator':digest(COMPARATOR_PROMPT.encode())},
        'pipeline_sha256':digest(Path(__file__).with_name('matching.py').read_bytes()),
        'runner_sha256':digest(Path(__file__).read_bytes()),'case_timeout_seconds':seconds,
        'cases':[],'metrics':{},'limitations':[
            'Six synthetic pairs, not a representative sample or calibrated property probability.',
            'Technical drawings, not natural photographs; descriptions may carry the distinguishing evidence.',
            'No vision ablation or causal comparison; failures and errors remain in the denominator.',
            'No claim about universal prompt-injection resistance or production readiness.']}
    checkpoint(output_path,evidence)
    try:
        evidence['model']=model_metadata(model,ollama_url)
    except Exception as error:
        evidence.update({'status':'blocked','preflight_error_code':type(error).__name__})
        checkpoint(output_path,evidence)
        return evidence
    evidence['status']='running';checkpoint(output_path,evidence)
    for case in manifest['cases']:
        assert_manifest_unchanged(manifest_path,frozen_hash)
        print('Evaluando '+case['id']+' (expectativa congelada: '+','.join(case['expected']['allowed_levels'])+')',flush=True)
        result=run_case(case,manifest['assets'],Path(manifest_path).resolve().parent,model,ollama_url,seconds)
        item={'id':case['id'],'scenario':case['scenario'],'expected':case['expected'],
              'result':result,'assessment':score_case(case['expected'],result)}
        evidence['cases'].append(item);evidence['metrics']=aggregate(evidence['cases'])
        checkpoint(output_path,evidence)
        print(case['id']+': '+item['assessment']['observed_level']+'; pass='+str(item['assessment']['case_pass']),flush=True)
    assert_manifest_unchanged(manifest_path,frozen_hash)
    evidence['status']='completed'
    evidence['finished_at_utc']=datetime.now(timezone.utc).isoformat()
    checkpoint(output_path,evidence)
    return evidence


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,default=DEFAULT_MANIFEST)
    parser.add_argument('--output',type=Path,default=REPO/'docs/evidence/evaluation-2026-12-06.json')
    parser.add_argument('--model',default='gemma3:4b')
    parser.add_argument('--ollama-url',default='http://127.0.0.1:11434')
    parser.add_argument('--case-timeout',type=float,default=240)
    args=parser.parse_args()
    try:
        result=evaluate(args.manifest,args.output,args.model,args.ollama_url,args.case_timeout)
    except (ValueError,FileExistsError) as error:
        parser.exit(2,str(error)+'\n')
    print(json.dumps({'status':result['status'],'metrics':result['metrics'],'output':str(args.output)},ensure_ascii=False),flush=True)
    raise SystemExit(0 if result['status']=='completed' else 3)

if __name__=='__main__':
    main()
