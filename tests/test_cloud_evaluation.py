"""Transport mocked: contract tests, not evidence of real Gemini inference."""
import queue
import tempfile
import unittest
from unittest.mock import patch
from campus_recupera.cloud_evaluation import validate_catalog, _cloud_case_worker
from campus_recupera.cloud_ai import GeminiDemoModel
from campus_recupera.demo_catalog import catalog, allowed_report, allowed_image
from campus_recupera.matching import Attributes, Comparisons

class CloudEvaluationTests(unittest.TestCase):
    def test_catalog_maps_frozen_cases_and_does_not_admit_real_or_mutated_text(self):
        manifest,sha,mapping=validate_catalog()
        self.assertEqual(len(mapping),6);self.assertEqual(len(sha),64)
        for case in manifest['cases']:
            for side in ('source','candidate'):
                report=catalog()[mapping[case['id']][side]]['report']
                self.assertTrue(allowed_report(report))
                self.assertFalse(allowed_report({**report,'location':'Una ubicación real añadida'}))
                self.assertFalse(allowed_image(report['id'],b'private photo'))
        self.assertEqual(sum(item.get('purpose')!='evaluation' for item in catalog().values()),2)
    def test_worker_uses_isolated_db_real_mcp_and_text_or_synthetic_photos(self):
        manifest,_,_=validate_catalog()
        def fake_chat(self,instructions,payload,schema_type,images=None):
            if schema_type is Attributes:return Attributes(report_id=payload['report_id'],object_type='objeto',colors=[],distinctive_features=[],unknowns=[])
            return Comparisons(matches=[])
        for case in [manifest['cases'][0],manifest['cases'][3]]:
            output=queue.Queue()
            with self.subTest(case=case['id']),tempfile.TemporaryDirectory() as folder:
                with patch.object(GeminiDemoModel,'status',return_value={'available':True,'vision':True}),patch.object(GeminiDemoModel,'chat',new=fake_chat):
                    _cloud_case_worker(output,case,manifest['assets'],'unused',folder,'gemini-fixture','unused',20)
                result=output.get_nowait()
                self.assertEqual(result['status'],'completed',result)
                self.assertTrue(all(result['invariants'].values()))
                self.assertEqual(len(result['provider_requests']),3)
                self.assertEqual(result['provider_requests'][0]['image_count'],1 if case['source']['photo'] else 0)
