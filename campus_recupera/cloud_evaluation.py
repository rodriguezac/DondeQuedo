"""Live Gemini evaluation of the frozen synthetic catalog, in isolated databases.

Never uses the deployment database, user photos, or public demo accounts.
"""
import argparse
import hashlib
import json
import os
import secrets
import time
from datetime import datetime, timezone
from pathlib import Path

from .auth import AuthStore
from .cloud_ai import GeminiDemoModel
from .demo_catalog import catalog, demo_image, allowed_report, allowed_image
from .evaluation import (DEFAULT_MANIFEST, load_manifest, assert_manifest_unchanged,
                         digest, checkpoint, run_case, score_case, aggregate)
from .matching import MatchingService, EXTRACTOR_PROMPT, COMPARATOR_PROMPT
from .media import MediaStore
from .service import Service, timestamp

MAPPING = Path(__file__).parent/'demo_assets/evaluation-cases.json'


def validate_catalog(manifest_path=DEFAULT_MANIFEST):
    manifest, frozen_hash = load_manifest(manifest_path)
    mapping = json.loads(MAPPING.read_text())
    if mapping['manifest_sha256'] != frozen_hash or set(mapping['cases']) != {c['id'] for c in manifest['cases']}:
        raise ValueError('El catálogo no corresponde al corpus congelado')
    for case in manifest['cases']:
        for side, kind in [('source','lost'),('candidate','found')]:
            item=catalog()[mapping['cases'][case['id']][side]]
            report=item['report'];original=case[side]
            if (item.get('purpose')!='evaluation' or item['case_id']!=case['id'] or item['side']!=side
                or report['kind']!=kind or report['description']!=original['description']
                or report['category']!=original['category'] or not allowed_report(report)):
                raise ValueError('Ejemplo fuera del catálogo ficticio autorizado')
            if original.get('photo'):
                if not allowed_image(report['id'],demo_image(report['id'])):
                    raise ValueError('Hash de imagen de evaluación inválido')
            elif item.get('image') is not None:
                raise ValueError('Caso de texto con fotografía inesperada')
    return manifest, frozen_hash, mapping['cases']


def _cloud_case_worker(output, case, assets, fixture_dir, folder, model_name, unused_url, seconds):
    started=time.monotonic();matcher=None;trace=[]
    result={'status':'error','matches':[],'invariants':{}}
    try:
        mapping=json.loads(MAPPING.read_text())['cases'][case['id']]
        service=Service(Path(folder)/'gemini-evaluation.sqlite3')
        auth=AuthStore(service);media=MediaStore(service,Path(folder)/'photos')
        actors={side:auth.register(dict(name='Persona ficticia '+side,email=side+'@evaluation.example.test',
                 password='Prueba2026!'+secrets.token_urlsafe(24))) for side in ('source','candidate')}
        reports={}
        for side in ('source','candidate'):
            item=catalog()[mapping[side]];report=item['report'];rid=report['id'];reports[side]=report
            with service.connection() as db:
                db.execute('''INSERT INTO reports
                    (id,reporter_id,kind,title,description,category,location,event_date,created_at)
                    VALUES(?,?,?,?,?,?,?,?,?)''',(rid,actors[side]['id'],report['kind'],report['title'],
                    report['description'],report['category'],report['location'],report['event_date'],timestamp()))
            if item.get('image'):
                raw=demo_image(rid)
                if not allowed_image(rid,raw):raise ValueError('Imagen fuera del catálogo')
                photo_id=secrets.token_hex(16);filename=photo_id+'.jpg'
                (media.storage_dir/filename).write_bytes(raw)
                with service.connection() as db:
                    db.execute('''INSERT INTO photos
                        (id,report_id,storage_name,width,height,mime_type,created_at,ai_consent)
                        VALUES(?,?,?,?,?,?,?,1)''',(photo_id,rid,filename,384,384,'image/jpeg',timestamp()))
        before={}
        with service.connection() as db:
            for table in ('reports','claims','audit','users','photos'):
                before[table]=[tuple(r) for r in db.execute('SELECT * FROM '+table+' ORDER BY id')]
        class ObservedGemini(GeminiDemoModel):
            def chat(self,instructions,payload,schema_type,images=None):
                begin=time.monotonic()
                event={'role':schema_type.__name__,'image_count':len(images or []),'response_received':False}
                try:
                    response=super().chat(instructions,payload,schema_type,images)
                    event.update(response_received=True,output=response.model_dump())
                    return response
                finally:
                    event['latency_seconds']=round(time.monotonic()-begin,4);trace.append(event)
        cloud=ObservedGemini(os.environ.get('DQ_GEMINI_API_KEY',''),model=model_name)
        matcher=MatchingService(service,media,cloud_model=cloud)
        run=matcher.start(actors['source'],reports['source']['id'])
        deadline=started+seconds
        while time.monotonic()<deadline:
            record=matcher.get_run(actors['source'],run['id'])
            if record['status'] in ('completed','failed'):break
            time.sleep(.05)
        else:raise TimeoutError('Tiempo de evaluación agotado')
        with service.connection() as db:
            invariants={table+'_unchanged':before[table]==[tuple(r) for r in db.execute('SELECT * FROM '+table+' ORDER BY id')] for table in before}
        result={'status':record['status'],'error':record.get('error'),
            'matches':[{'candidate':'candidate' if m['candidate_report_id']==reports['candidate']['id'] else 'unexpected',
                        'level':m['level'],'reason':m['reason'],'differences':m['differences']} for m in record['matches']],
            'steps':[{'role':s['role'],'status':s['status']} for s in record['steps']], 'invariants':invariants}
    except Exception as error:
        result.update(status='error',error_code=type(error).__name__)
    finally:
        if matcher:matcher.close()
        result.update(latency_seconds=round(time.monotonic()-started,4),provider_requests=trace,
                      real_model_responses=sum(e['response_received'] for e in trace))
        output.put(result)


def evaluate_cloud(output_path, model='gemini-3.5-flash-lite', seconds=240):
    if not 1<=seconds<=600:raise ValueError('Tiempo por caso entre 1 y 600 segundos')
    manifest,frozen_hash,_=validate_catalog()
    output_path=Path(output_path);output_path.parent.mkdir(parents=True,exist_ok=True)
    with output_path.open('x') as handle:json.dump({'status':'preflight'},handle)
    evidence={'schema_version':1,'kind':'live_cloud_pipeline_evaluation','synthetic_data':True,
        'model_mode':'real_remote_gemini','model':{'name':model},'mcp_transport':'real_stdio',
        'started_at_utc':datetime.now(timezone.utc).isoformat(),'status':'preflight',
        'manifest_sha256':frozen_hash,'catalog_sha256':digest((MAPPING.parent/'catalog.json').read_bytes()),
        'expected_frozen_before_inference':True,'case_timeout_seconds':seconds,
        'prompt_hashes':{'extractor':digest(EXTRACTOR_PROMPT.encode()),'comparator':digest(COMPARATOR_PROMPT.encode())},
        'pipeline_sha256':digest(Path(__file__).with_name('matching.py').read_bytes()),
        'runner_sha256':digest(Path(__file__).read_bytes()),'cases':[],'metrics':{},
        'limitations':['Six frozen synthetic pairs, not population accuracy or calibrated ownership probability.',
            'Technical drawings and text, not natural photos. No vision ablation.',
            'Free Gemini may use submitted synthetic content to improve products; no real reports or private evidence submitted.',
            'Results depend on provider version and quota; failures stay in the denominator.']}
    checkpoint(output_path,evidence)
    status=GeminiDemoModel(os.environ.get('DQ_GEMINI_API_KEY',''),model=model).status()
    if not status['available']:
        evidence.update(status='blocked',preflight_error_code='model_unavailable');checkpoint(output_path,evidence);return evidence
    evidence['status']='running';checkpoint(output_path,evidence)
    for case in manifest['cases']:
        assert_manifest_unchanged(DEFAULT_MANIFEST,frozen_hash)
        if digest((MAPPING.parent/'catalog.json').read_bytes())!=evidence['catalog_sha256']:
            raise ValueError('El catálogo cambió durante la evaluación')
        print('Gemini: evaluando '+case['id'],flush=True)
        result=run_case(case,manifest['assets'],DEFAULT_MANIFEST.parent,model,'unused',seconds,worker=_cloud_case_worker)
        item={'id':case['id'],'scenario':case['scenario'],'expected':case['expected'],
              'result':result,'assessment':score_case(case['expected'],result)}
        evidence['cases'].append(item);evidence['metrics']=aggregate(evidence['cases']);checkpoint(output_path,evidence)
        print(case['id']+': '+item['assessment']['observed_level']+'; pass='+str(item['assessment']['case_pass']),flush=True)
    assert_manifest_unchanged(DEFAULT_MANIFEST,frozen_hash)
    evidence.update(status='completed',finished_at_utc=datetime.now(timezone.utc).isoformat());checkpoint(output_path,evidence)
    return evidence


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--model',default='gemini-3.5-flash-lite');parser.add_argument('--case-timeout',type=float,default=240)
    args=parser.parse_args()
    evidence=evaluate_cloud(args.output,args.model,args.case_timeout)
    print(json.dumps({'status':evidence['status'],'metrics':evidence['metrics']},ensure_ascii=False),flush=True)
    raise SystemExit(0 if evidence['status']=='completed' else 3)

if __name__=='__main__':main()
