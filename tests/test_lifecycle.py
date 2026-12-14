import concurrent.futures
import email
import io
import json
import re
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from campus_recupera.auth import AuthStore,digest
from campus_recupera.mailer import Mailer,MailDeliveryError
from campus_recupera.notifications import NotificationStore
from campus_recupera.service import Service,DomainError
from campus_recupera.evaluation import score_case,aggregate,load_manifest,assert_manifest_unchanged

PASSWORD='Cuenta de prueba 2026!'
class CaptureMail:
    def __init__(self):self.sent=[]
    def send_verification(self,email,name,token):self.sent.append(('verify',token))
    def send_password_reset(self,email,name,token):self.sent.append(('reset',token))

class AccountLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.s=Service(Path(self.tmp.name)/'db');self.a=AuthStore(self.s)
        self.user=self.a.register({'name':'Ana','email':'ana@example.test','password':PASSWORD});self.mail=CaptureMail()
    def tearDown(self):self.tmp.cleanup()
    def test_new_password_requires_uppercase_and_number(self):
        for password in ['sin mayusculas 123','Sin números aquí','123456789012']:
            with self.subTest(password=password),self.assertRaises(DomainError):self.a._password(password)
        self.assertEqual(self.a._password('Árbol grande 2026!'),'Árbol grande 2026!')
    def test_verification_single_use_purpose_and_hashed_storage(self):
        result=self.a.request_email_verification(self.user,self.mail,'qa')
        token=self.mail.sent[-1][1];self.assertNotIn(token,json.dumps(result))
        with self.s.connection() as db:
            row=db.execute('SELECT token_hash,purpose FROM auth_tokens').fetchone()
        self.assertEqual(row['token_hash'],digest(token));self.assertEqual(row['purpose'],'verify')
        with self.assertRaises(DomainError):self.a.reset_password(token,PASSWORD)
        self.assertTrue(self.a.confirm_email(token)['user']['email_verified'])
        with self.assertRaises(DomainError):self.a.confirm_email(token)
    def test_expired_tokens_are_rejected(self):
        self.a.request_password_reset(self.user['email'],self.mail)
        token=self.mail.sent[-1][1]
        with self.s.connection() as db:db.execute('UPDATE auth_tokens SET expires_at=0')
        with self.assertRaises(DomainError):self.a.reset_password(token,PASSWORD)
    def test_reset_revokes_sessions_tokens_and_changes_password(self):
        sessions=[self.a.login(self.user['email'],PASSWORD,str(n)) for n in range(2)]
        self.a.request_password_reset(self.user['email'],self.mail)
        token=self.mail.sent[-1][1]
        with self.assertRaises(DomainError):self.a.reset_password(token,'minusculas 123456')
        self.a.reset_password(token,'Nueva contraseña 2027!')
        for session in sessions:
            with self.assertRaises(DomainError):self.a.resolve(session['token'])
        with self.assertRaises(DomainError):self.a.reset_password(token,PASSWORD)
        with self.assertRaises(DomainError):self.a.login(self.user['email'],PASSWORD)
        self.assertEqual(self.a.login(self.user['email'],'Nueva contraseña 2027!')['user']['id'],self.user['id'])
    def test_unknown_and_limited_reset_requests_have_same_response(self):
        expected=self.a.request_password_reset('nobody@example.test',self.mail,'shared')
        self.assertEqual(self.a.request_password_reset('\ud800@example.test',self.mail,'invalid'),expected)
        with self.assertRaises(DomainError) as error:self.a.login('\ud800@example.test',PASSWORD,'invalid')
        self.assertEqual(error.exception.status,401)
        for _ in range(5):self.assertEqual(self.a.request_password_reset(self.user['email'],self.mail,'shared'),expected)
        self.assertEqual(len(self.mail.sent),3)
    def test_concurrent_token_consumption_only_one_succeeds(self):
        self.a.request_email_verification(self.user,self.mail)
        token=self.mail.sent[-1][1]
        def consume(_):
            try:self.a.confirm_email(token);return True
            except DomainError:return False
        with concurrent.futures.ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(consume,range(2))),[False,True])
    def test_local_mailbox_private_fragment_link_and_no_static_location(self):
        with tempfile.TemporaryDirectory() as folder:
            mail=Mailer(base_url='http://127.0.0.1:8766',mailbox_dir=folder)
            self.a.request_email_verification(self.user,mail)
            file=next(Path(folder).glob('*.eml'));message=email.message_from_bytes(file.read_bytes())
            body=message.get_payload(decode=True).decode()
            self.assertRegex(body,r'http://127.0.0.1:8766/verify-email#[A-Za-z0-9_-]{43}')
            self.assertEqual(file.stat().st_mode&0o777,0o600)
            self.assertFalse(mail.public_status()['external_delivery']);mail.close()
        with self.assertRaises(ValueError):Mailer(mailbox_dir=Path(__file__).resolve().parents[1]/'campus_recupera/web/mail')
    def test_smtp_uses_tls_and_queue_flush_without_real_delivery(self):
        with tempfile.TemporaryDirectory() as folder,patch('campus_recupera.mailer.smtplib.SMTP') as smtp:
            mail=Mailer(transport='smtp',smtp_host='smtp.example.test',smtp_username='u',smtp_password='secret',mailbox_dir=folder)
            mail.send_verification('ana@example.test','Ana','a'*43);self.assertTrue(mail.flush())
            connection=smtp.return_value.__enter__.return_value
            connection.starttls.assert_called_once();connection.login.assert_called_once();connection.send_message.assert_called_once();mail.close()
            self.assertFalse(list(Path(folder).glob('*.eml')))

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.s=Service(Path(self.tmp.name)/'db');self.a=AuthStore(self.s);self.n=NotificationStore(self.s)
        self.owner=self.a.register({'name':'Dueña','email':'owner@example.test','password':PASSWORD})
        self.finder=self.a.register({'name':'Encuentra','email':'finder@example.test','password':PASSWORD})
        self.staff=self.a.create_custodian('Responsable','staff@example.test',PASSWORD)
        data={'title':'Botella','description':'Azul','category':'Botellas','location':'Biblioteca','event_date':'2026-01-01'}
        self.lost=self.s.create_report(self.owner,dict(data,kind='lost'));self.found=self.s.create_report(self.finder,dict(data,kind='found'))
        self.claim=self.s.create_claim(self.owner,self.found['id'],{'evidence':'DETALLE PRIVADO NO PUBLICAR'})
    def tearDown(self):self.tmp.cleanup()
    def approve(self):self.s.review_claim(self.staff,self.claim['id'],'approved')
    def test_requires_staff_approved_claim_and_matching_owner(self):
        with self.assertRaises(DomainError):self.s.link_reports(self.owner,self.lost['id'],self.found['id'])
        with self.assertRaises(DomainError):self.s.link_reports(self.staff,self.lost['id'],self.found['id'])
        self.approve()
        with self.s.connection() as db:db.execute('UPDATE reports SET reporter_id=? WHERE id=?',(self.finder['id'],self.lost['id']))
        with self.assertRaises(DomainError):self.s.link_reports(self.staff,self.lost['id'],self.found['id'])
    def test_link_then_return_closes_both_and_counts_once(self):
        self.approve();self.assertEqual(self.s.recovery_candidates(self.staff,self.claim['id'])[0]['id'],self.lost['id'])
        self.s.link_reports(self.staff,self.lost['id'],self.found['id'])
        self.assertEqual(self.s.get_report(self.lost['id'])['status'],'open')
        self.s.return_object(self.staff,self.claim['id'])
        self.assertEqual(self.s.get_report(self.lost['id'])['status'],'returned');self.assertEqual(self.s.get_report(self.found['id'])['status'],'returned')
        metrics=self.s.metrics(self.staff);self.assertEqual(metrics['paired_returns'],1);self.assertEqual(metrics['unpaired_returns'],0);self.assertEqual(metrics['recovery_rate'],100)
        with self.assertRaises(DomainError):self.s.return_object(self.staff,self.claim['id'])
        self.assertEqual(self.s.metrics(self.staff)['paired_returns'],1)
    def test_delivery_without_loss_link_is_separate_metric(self):
        self.approve();self.s.return_object(self.staff,self.claim['id'])
        self.assertEqual(self.s.get_report(self.lost['id'])['status'],'open')
        metrics=self.s.metrics(self.staff);self.assertEqual(metrics['unpaired_returns'],1);self.assertEqual(metrics['paired_returns'],0);self.assertEqual(metrics['recovery_rate'],0)
    def test_atomic_rollback_includes_reports_audit_and_notifications(self):
        self.approve();self.s.link_reports(self.staff,self.lost['id'],self.found['id'])
        before=self.n.list(self.owner)
        with self.s.connection() as db:db.execute("CREATE TRIGGER stop_return BEFORE INSERT ON audit WHEN NEW.action='object.returned' BEGIN SELECT RAISE(ABORT,'test'); END")
        with self.assertRaises(Exception):self.s.return_object(self.staff,self.claim['id'])
        self.assertEqual(self.s.get_report(self.lost['id'])['status'],'open');self.assertEqual(self.s.get_report(self.found['id'])['status'],'open')
        self.assertEqual(self.s.get_claim(self.owner,self.claim['id'])['status'],'approved');self.assertEqual(self.n.list(self.owner,snapshot=before['snapshot']),before)
    def test_notification_privacy_ownership_and_idempotence(self):
        staff_notices=self.n.list(self.staff);self.assertEqual(staff_notices['unread_count'],1)
        self.approve();item=self.n.list(self.owner)['items'][0]
        self.assertNotIn('DETALLE PRIVADO',json.dumps(item));self.assertNotIn('email',json.dumps(item))
        with self.assertRaises(DomainError):self.n.mark_read(self.finder,item['id'])
        first=self.n.mark_read(self.owner,item['id']);self.assertEqual(first,self.n.mark_read(self.owner,item['id']))
        with self.s.connection() as db:self.s._notify_claimant(db,self.claim,'approved')
        self.assertEqual(len(self.n.list(self.owner)['items']),1)
    def test_concurrent_link_only_one_is_accepted(self):
        self.approve()
        def link(_):
            try:self.s.link_reports(self.staff,self.lost['id'],self.found['id']);return True
            except DomainError:return False
        with concurrent.futures.ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(link,range(2))),[False,True])
    def test_metrics_staff_role_checked_against_database(self):
        with self.assertRaises(DomainError):self.s.metrics(dict(self.owner,role='custodian'))
        with self.assertRaises(DomainError):self.s.metrics(self.owner)
    def test_custodian_sees_claimant_details_and_pickup_instructions_without_leaking_to_members(self):
        staff_view=self.s.list_claims(self.staff)[0]
        self.assertEqual(staff_view['claimant_name'],'Dueña')
        self.assertEqual(staff_view['claimant_email'],'owner@example.test')
        self.assertEqual(staff_view['report_description'],'Azul')
        self.assertEqual(staff_view['report_category'],'Botellas')
        member_view=self.s.list_claims(self.owner)[0]
        self.assertNotIn('claimant_email',member_view)
        self.assertNotIn('claimant_name',member_view)
        with self.assertRaises(DomainError):
            self.s.review_claim(self.staff,self.claim['id'],'approved','x'*601)
        instructions='Retira en oficina de Bienestar de 8:00 a 16:00 con carné universitario.'
        approved=self.s.review_claim(self.staff,self.claim['id'],'approved',instructions)
        self.assertEqual(approved['pickup_instructions'],instructions)
        self.assertEqual(self.s.get_claim(self.owner,self.claim['id'])['pickup_instructions'],instructions)
        notice=self.n.list(self.owner)['items'][0]
        self.assertIn('instrucciones de retiro',notice['message'])
        self.assertNotIn('DETALLE PRIVADO',json.dumps(notice))
        self.assertNotIn('owner@example.test',json.dumps(notice))
    def test_recovery_candidates_preloads_on_pending_while_link_requires_approval(self):
        self.assertEqual(self.s.recovery_candidates(self.staff,self.claim['id'])[0]['id'],self.lost['id'])
        with self.assertRaises(DomainError):
            self.s.link_reports(self.staff,self.lost['id'],self.found['id'])
        self.approve()
        self.s.link_reports(self.staff,self.lost['id'],self.found['id'])
        linked=self.s.list_claims(self.staff)[0]
        self.assertEqual(linked['linked_lost_report_id'],self.lost['id'])
        self.assertEqual(linked['linked_lost_report_title'],'Botella')

class EvaluationHarnessTests(unittest.TestCase):
    def test_corpus_assets_are_hashed_and_expectations_frozen(self):
        manifest,fingerprint=load_manifest();self.assertEqual(len(manifest['cases']),6)
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/'manifest.json';file.write_text('{}')
            with self.assertRaises(ValueError):assert_manifest_unchanged(file,fingerprint)
    def test_false_positive_is_retained_and_measured(self):
        expected={'class':'negative','allowed_levels':['none']};result={'status':'completed','matches':[{'candidate':'candidate','level':'medium'}],'invariants':{'reports_unchanged':True}}
        assessment=score_case(expected,result);self.assertFalse(assessment['case_pass']);self.assertTrue(assessment['false_positive'])
        metrics=aggregate([{'expected':expected,'result':result,'assessment':assessment}]);self.assertEqual(metrics['false_positives'],1)
    def test_errors_are_in_denominator_and_do_not_pass(self):
        expected={'class':'positive','allowed_levels':['high','medium']};result={'status':'error','matches':[],'invariants':{}}
        assessment=score_case(expected,result);self.assertFalse(assessment['case_pass'])
        self.assertEqual(aggregate([{'expected':expected,'result':result,'assessment':assessment}])['positive_recall_all_cases'],0)
