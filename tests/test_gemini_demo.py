"""External calls are mocked here; these tests do not claim live inference."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import httpx
from campus_recupera.cloud_ai import GeminiDemoModel
from campus_recupera.cloud_storage import SupabasePhotos
from campus_recupera.demo_catalog import catalog, demo_image, allowed_report, allowed_image
from campus_recupera.matching import Attributes, MatchingService, ModelFailure
from campus_recupera.service import Service, DomainError
from campus_recupera.media import MediaStore
from campus_recupera.auth import AuthStore


class GeminiDemoTests(unittest.TestCase):
    def test_strict_fixture_payload_and_private_key_header(self):
        report=copy.deepcopy(next(iter(catalog().values()))['report']);rid=report.pop('id');report['report_id']=rid
        calls=[]
        def respond(request):
            calls.append(request)
            output={'report_id':rid,'object_type':'botella','colors':['azul'],'distinctive_features':['ABC'],'unknowns':[]}
            return httpx.Response(200,json={'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(output)}]}}]})
        model=GeminiDemoModel('private-fixture-key',client=httpx.Client(transport=httpx.MockTransport(respond)))
        self.assertEqual(model.chat('instructions',report,Attributes,['YWJj']).report_id,rid)
        self.assertEqual(calls[0].headers['x-goog-api-key'],'private-fixture-key')
        self.assertNotIn('key=',str(calls[0].url))
        self.assertEqual(json.loads(calls[0].content)['contents'][0]['parts'][1]['inlineData']['mimeType'],'image/jpeg')
        report['description']='Una descripción real que nunca debe salir'
        with self.assertRaises(ModelFailure):model.chat('',report,Attributes)
        self.assertEqual(len(calls),1)

    def test_transient_outage_retries_once_and_does_not_loop(self):
        report=copy.deepcopy(next(iter(catalog().values()))['report']);report['report_id']=report.pop('id')
        calls=[]
        def unavailable(request):calls.append(request);return httpx.Response(503,json={})
        model=GeminiDemoModel('key',client=httpx.Client(transport=httpx.MockTransport(unavailable)))
        with patch('campus_recupera.cloud_ai.time.sleep') as sleep:
            with self.assertRaises(ModelFailure):model.chat('',report,Attributes)
        self.assertEqual(len(calls),2);sleep.assert_called_once_with(1)

    def test_unconfigured_and_quota_do_not_claim_success_or_leak_key(self):
        self.assertFalse(GeminiDemoModel('').status()['available'])
        report=copy.deepcopy(next(iter(catalog().values()))['report']);report['report_id']=report.pop('id')
        model=GeminiDemoModel('private-fixture-key',client=httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(429,json={'secret':'private-fixture-key'}))))
        with self.assertRaisesRegex(ModelFailure,'cuota gratuita'):model.chat('',report,Attributes)

    def test_real_report_rejected_before_status_or_inference(self):
        with tempfile.TemporaryDirectory() as folder:
            service=Service(Path(folder)/'db');auth=AuthStore(service)
            user=auth.register(dict(name='Test',email='test@example.test',password='Prueba segura 2026!'))
            report=service.create_report(user,dict(kind='lost',title='Objeto real',description='Privada',category='Otros',location='Campus',event_date='2026-01-01'))
            matcher=MatchingService(service,MediaStore(service,Path(folder)/'photos'),cloud_model=GeminiDemoModel('key'))
            try:
                with patch.object(matcher.cloud_model,'status',side_effect=AssertionError('No network')):
                    with self.assertRaisesRegex(DomainError,'ficticios'):matcher.start(user,report['id'])
            finally:matcher.close()

    def test_only_exact_catalog_text_and_clean_fixture_images_allowed(self):
        for rid,item in catalog().items():
            self.assertTrue(allowed_report(item['report']))
            if item.get('image'):
                self.assertTrue(allowed_image(rid,demo_image(rid)))
            else:
                self.assertFalse(allowed_image(rid,b'not-a-fixture'))
                with self.assertRaises(ValueError):demo_image(rid)
            changed={**item['report'],'description':'texto agregado real'}
            self.assertFalse(allowed_report(changed))
            self.assertFalse(allowed_image(rid,b'another image'))

    def test_missing_bucket_embedded_404_creates_private_bucket_but_denial_does_not(self):
        calls=[]
        def respond(request):
            calls.append(request)
            return httpx.Response(400,json={'statusCode':'404','error':'Bucket not found'}) if request.method=='GET' else httpx.Response(200,json={})
        SupabasePhotos('https://fixture.supabase.co','sb_secret_test',client=httpx.Client(transport=httpx.MockTransport(respond)))
        self.assertFalse(json.loads(calls[1].content)['public'])
        calls.clear()
        def denied(request):calls.append(request);return httpx.Response(400,json={'statusCode':'403','error':'Unauthorized'})
        with self.assertRaises(ValueError):SupabasePhotos('https://fixture.supabase.co','bad',client=httpx.Client(transport=httpx.MockTransport(denied)))
        self.assertEqual(len(calls),1)
