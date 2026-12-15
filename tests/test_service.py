import json
import sqlite3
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
    def test_report_date_requires_canonical_calendar_format_without_writes(self):
        with self.service.connection() as db:
            audit_before = db.execute('SELECT count(*) FROM audit').fetchone()[0]
        reports_before = self.service.list_reports()
        for event_date in ['20260101', '2026-W01-1', '2026-1-01',
                           '２０２６-01-01', '2026-02-30']:
            with self.subTest(event_date=event_date), self.assertRaises(DomainError) as error:
                self.service.create_report(STUDENT, self.payload() | {'event_date': event_date})
            self.assertEqual(error.exception.status, 400)
        self.assertEqual(self.service.list_reports(), reports_before)
        with self.service.connection() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM audit').fetchone()[0], audit_before)
        report = self.service.create_report(STUDENT, self.payload() | {'event_date': '2024-02-29'})
        self.assertEqual(report['event_date'], '2024-02-29')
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

    def test_return_audits_only_automatic_rejections_without_private_evidence(self):
        chosen = self.claim()
        pending = [self.claim(OTHER), self.claim({'id': 'third', 'role': 'member'})]
        rejected = self.claim({'id': 'rejected', 'role': 'member'})
        self.service.review_claim(STAFF, rejected['id'], 'rejected')
        unrelated_report = self.service.create_report(FINDER, self.payload())
        unrelated = self.service.create_claim(OTHER, unrelated_report['id'],
                                              {'evidence': 'PRIVATE-UNRELATED-EVIDENCE'})
        self.service.review_claim(STAFF, chosen['id'], 'approved')
        self.service.return_object(STAFF, chosen['id'])

        with self.service.connection() as db:
            events = [dict(row) for row in db.execute(
                "SELECT * FROM audit WHERE action='claim.rejected_on_return' ORDER BY entity_id")]
            audit_after_return = [tuple(row) for row in db.execute('SELECT * FROM audit ORDER BY id')]
        self.assertEqual({event['entity_id'] for event in events}, {claim['id'] for claim in pending})
        self.assertEqual(len(events), 2)
        self.assertTrue(all(event['actor_id'] == STAFF['id'] for event in events))
        self.assertTrue(all(event['created_at'] for event in events))
        self.assertNotIn('Iniciales AR bajo la base', json.dumps(events))
        self.assertNotIn('PRIVATE-UNRELATED-EVIDENCE', json.dumps(events))
        for claim in pending:
            result = self.service.get_claim(STAFF, claim['id'])
            self.assertEqual(result['status'], 'rejected')
            self.assertEqual(result['reviewed_by'], STAFF['id'])
        self.assertEqual(self.service.get_claim(STAFF, unrelated['id'])['status'], 'pending')
        self.assertEqual(self.service.get_claim(STAFF, rejected['id'])['status'], 'rejected')
        self.assertEqual(self.service.get_claim(STAFF, chosen['id'])['status'], 'returned')
        with self.assertRaises(DomainError):
            self.service.return_object(STAFF, chosen['id'])
        with self.service.connection() as db:
            self.assertEqual([tuple(row) for row in db.execute('SELECT * FROM audit ORDER BY id')],
                             audit_after_return)

    def test_return_rolls_back_states_and_audit_if_automatic_rejection_audit_fails(self):
        chosen = self.claim()
        self.claim(OTHER)
        self.claim({'id': 'third', 'role': 'member'})
        self.service.review_claim(STAFF, chosen['id'], 'approved')
        with self.service.connection() as db:
            db.executescript("""
                CREATE TRIGGER fail_second_automatic_rejection_audit
                BEFORE INSERT ON audit
                WHEN NEW.action='claim.rejected_on_return' AND EXISTS (
                    SELECT 1 FROM audit WHERE action='claim.rejected_on_return'
                )
                BEGIN
                    SELECT RAISE(ABORT, 'simulated audit storage failure');
                END;
            """)
            before = {table: [tuple(row) for row in db.execute(f'SELECT * FROM {table} ORDER BY id')]
                      for table in ['reports', 'claims', 'audit']}
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'simulated audit storage failure'):
            self.service.return_object(STAFF, chosen['id'])
        with self.service.connection() as db:
            after = {table: [tuple(row) for row in db.execute(f'SELECT * FROM {table} ORDER BY id')]
                     for table in ['reports', 'claims', 'audit']}
        self.assertEqual(after, before)

    def test_update_report_allows_owner_and_custodian_and_audits(self):
        updated = self.service.update_report(FINDER, self.report['id'], {
            'kind': 'lost',
            'title': 'Botella Bubba negra',
            'description': 'Botella negra con calcomanías y asa verde.',
            'category': 'Botellas',
            'location': 'Edificio de Facilidades Estudiantiles',
            'event_date': '2026-01-02',
        })
        self.assertEqual(updated['kind'], 'lost')
        self.assertEqual(updated['title'], 'Botella Bubba negra')
        self.assertEqual(updated['location'], 'Edificio de Facilidades Estudiantiles')
        self.assertEqual(updated['event_date'], '2026-01-02')
        staff_updated = self.service.update_report(STAFF, self.report['id'], {
            'location': 'Edificio No. 1',
        })
        self.assertEqual(staff_updated['location'], 'Edificio No. 1')
        self.assertEqual(staff_updated['title'], 'Botella Bubba negra')
        with self.service.connection() as db:
            actions = [row['action'] for row in db.execute(
                'SELECT action FROM audit WHERE entity_id=? ORDER BY id', (self.report['id'],))]
        self.assertEqual(actions, ['report.created', 'report.updated', 'report.updated'])

    def test_update_report_enforces_ownership_open_status_and_kind_invariants(self):
        with self.assertRaises(DomainError) as err:
            self.service.update_report(OTHER, self.report['id'], {'title': 'Intruso'})
        self.assertEqual(err.exception.status, 403)
        with self.assertRaises(DomainError) as err:
            self.service.update_report(FINDER, self.report['id'], {'event_date': '2099-01-01'})
        self.assertEqual(err.exception.status, 400)
        claim = self.claim()
        with self.assertRaises(DomainError) as err:
            self.service.update_report(FINDER, self.report['id'], {'kind': 'lost'})
        self.assertEqual(err.exception.status, 409)
        still_found = self.service.update_report(FINDER, self.report['id'], {'title': 'Botella azul actualizada'})
        self.assertEqual(still_found['title'], 'Botella azul actualizada')
        self.service.review_claim(STAFF, claim['id'], 'approved')
        self.service.return_object(STAFF, claim['id'])
        with self.assertRaises(DomainError) as err:
            self.service.update_report(FINDER, self.report['id'], {'title': 'Cerrado'})
        self.assertEqual(err.exception.status, 409)
        with self.assertRaises(DomainError) as err:
            self.service.update_report(STAFF, self.report['id'], {'title': 'Cerrado por staff'})
        self.assertEqual(err.exception.status, 409)
