import tempfile
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from campus_recupera.service import DomainError, Service

STUDENT = {'id': 'student', 'role': 'member'}
FINDER = {'id': 'finder', 'role': 'member'}
STAFF = {'id': 'staff', 'role': 'custodian'}
OTHER = {'id': 'other', 'role': 'member'}

class DomainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.service = Service(Path(self.tmp.name) / 'test.sqlite3')
        self.report = self.service.create_report(FINDER, self.payload())
    def tearDown(self):
        self.tmp.cleanup()
    def payload(self):
        return dict(kind='found', title='Botella azul', description='Botella metálica con tapa negra',
                    category='Botellas', location='Biblioteca', event_date='2026-01-01')
    def claim(self, actor=STUDENT):
        return self.service.create_claim(actor, self.report['id'], {'evidence': 'Iniciales AR bajo la base'})
    def test_report_filters_and_private_identity(self):
        self.assertEqual(len(self.service.list_reports(kind='found', category='Botellas')), 1)
        self.assertEqual(self.service.list_reports(kind='lost'), [])
        self.assertNotIn('reporter_id', self.service.get_report(self.report['id']))
    def test_invalid_report_rejected(self):
        for change in [{'event_date': '2099-01-01'}, {'event_date': 'invalida'},
                       {'kind': 'other'}, {'description': ' '}, {'title': 123}]:
            with self.subTest(change=change), self.assertRaises(DomainError):
                self.service.create_report(STUDENT, self.payload() | change)
    def test_evidence_visible_only_to_claimant_and_staff(self):
        claim = self.claim()
        self.assertEqual(self.service.get_claim(STAFF, claim['id'])['evidence'], claim['evidence'])
        for actor in [FINDER, OTHER]:
            with self.subTest(actor=actor), self.assertRaises(DomainError) as error:
                self.service.get_claim(actor, claim['id'])
            self.assertEqual(error.exception.status, 403)
    def test_duplicate_and_finder_claim_blocked(self):
        self.claim()
        for actor in [STUDENT, FINDER]:
            with self.subTest(actor=actor), self.assertRaises(DomainError):
                self.claim(actor)
    def test_lost_report_cannot_be_claimed(self):
        lost = self.service.create_report(STUDENT, self.payload() | {'kind': 'lost'})
        with self.assertRaises(DomainError):
            self.service.create_claim(OTHER, lost['id'], {'evidence': 'prueba'})
    def test_member_cannot_review_or_return(self):
        claim = self.claim()
        for call in [lambda: self.service.review_claim(STUDENT, claim['id'], 'approved'),
                     lambda: self.service.return_object(STUDENT, claim['id'])]:
            with self.assertRaises(DomainError) as error:
                call()
            self.assertEqual(error.exception.status, 403)
    def test_staff_cannot_review_own_claim(self):
        claim = self.claim(STAFF)
        with self.assertRaises(DomainError) as error:
            self.service.review_claim(STAFF, claim['id'], 'approved')
        self.assertEqual(error.exception.status, 403)
    def test_pending_claim_cannot_be_returned(self):
        with self.assertRaises(DomainError):
            self.service.return_object(STAFF, self.claim()['id'])
    def test_two_simultaneous_approvals_only_one_succeeds(self):
        claims = [self.claim(), self.claim(OTHER)]
        def approve(claim):
            try:
                self.service.review_claim(STAFF, claim['id'], 'approved')
                return 'approved'
            except DomainError as error:
                return error.status
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(approve, claims))
        self.assertEqual(results.count('approved'), 1)
        self.assertEqual(results.count(409), 1)
    def test_return_closes_report_rejects_pending_and_audits(self):
        chosen, other = self.claim(), self.claim(OTHER)
        self.service.review_claim(STAFF, chosen['id'], 'approved')
        self.service.return_object(STAFF, chosen['id'])
        self.assertEqual(self.service.get_report(self.report['id'])['status'], 'returned')
        self.assertEqual(self.service.get_claim(OTHER, other['id'])['status'], 'rejected')
        with self.assertRaises(DomainError):
            self.service.return_object(STAFF, chosen['id'])
        with self.assertRaises(DomainError):
            self.service.create_claim({'id': 'new', 'role': 'member'}, self.report['id'], {'evidence': 'prueba'})
        with self.service.connection() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM audit WHERE action='object.returned'").fetchone()[0], 1)
    def test_rejected_claim_cannot_be_approved(self):
        claim = self.claim()
        self.service.review_claim(STAFF, claim['id'], 'rejected')
        with self.assertRaises(DomainError):
            self.service.review_claim(STAFF, claim['id'], 'approved')
