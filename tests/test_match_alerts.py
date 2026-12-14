"""Recipient, privacy, persistence and failure boundaries for match alerts (no live SMTP)."""
import email
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from uuid import uuid4

from campus_recupera.auth import AuthStore
from campus_recupera.mailer import Mailer, MailDeliveryError
from campus_recupera.matching import MatchingService, timestamp
from campus_recupera.notifications import NotificationStore
from campus_recupera.service import Service


class MatchAlertTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.service = Service(Path(self.temp.name)/'db')
        auth = AuthStore(self.service)
        self.owner = auth.register({'name':'Ana','email':'ana@example.test','password':'Prueba segura 2026!'})
        self.finder = auth.register({'name':'Luis','email':'luis@example.test','password':'Prueba segura 2026!'})
        self.staff = auth.create_custodian('Personal', 'personal@example.test', 'Prueba segura 2026!')
        data = dict(title='Cuaderno', description='Detalle público', category='Libros y útiles',
                    location='Biblioteca', event_date='2026-01-01')
        self.lost = self.service.create_report(self.owner, dict(data, kind='lost'))
        self.found = self.service.create_report(self.finder, dict(data, kind='found'))
        self.mailer = Mailer(mailbox_dir=Path(self.temp.name)/'mail')
        self.matcher = MatchingService(self.service, Mock(), mailer=self.mailer)

    def tearDown(self):
        self.matcher.close()
        self.mailer.close()
        self.temp.cleanup()

    def complete(self, source, candidate, actor):
        run = uuid4().hex
        with self.service.connection() as db:
            db.execute("INSERT INTO match_runs(id,owner_id,source_report_id,status,model,created_at,updated_at) VALUES(?,?,?,'running','fake',?,?)",
                       (run,actor['id'],source['id'],timestamp(),timestamp()))
        self.matcher._complete(run, [], [{'candidate_report_id':candidate['id'], 'level':'high',
            'reason':'Salida simulada', 'differences':[], 'report':{}}])
        return run

    def test_found_search_notifies_registered_lost_owner_without_exposing_contact(self):
        self.complete(self.found, self.lost, self.finder)
        notice = NotificationStore(self.service).list(self.owner)['items'][0]
        self.assertEqual(notice['type'], 'match.found')
        self.assertEqual(notice['target_path'], '/app?object='+self.found['id'])
        self.assertNotIn(self.finder['email'], str(notice))
        self.assertEqual(NotificationStore(self.service).list(self.staff)['items'], [])
        mail = email.message_from_bytes(next(self.mailer.mailbox_dir.glob('*.eml')).read_bytes())
        self.assertEqual(mail['To'], self.owner['email'])
        body = mail.get_payload(decode=True).decode('utf-8')
        self.assertIn('/app?object='+self.found['id'], body)
        self.assertNotIn(self.finder['email'], body)
        self.assertNotIn('Salida simulada', body)

    def test_pair_deduplicates_across_directions_runs_and_restart(self):
        self.complete(self.lost, self.found, self.owner)
        self.complete(self.found, self.lost, self.finder)
        self.complete(self.lost, self.found, self.owner)
        self.matcher.close()
        self.matcher = MatchingService(self.service, Mock(), mailer=self.mailer)
        notices = NotificationStore(self.service).list(self.owner)['items']
        self.assertEqual(sum(n['type']=='match.found' for n in notices), 1)
        self.assertEqual(len(list(self.mailer.mailbox_dir.glob('*.eml'))), 1)

    def test_mail_preparation_failure_does_not_rollback_matches_and_can_retry(self):
        self.matcher.mailer = Mock()
        self.matcher.mailer.send_match_found.side_effect = MailDeliveryError('fallo simulado')
        run = self.complete(self.found, self.lost, self.finder)
        self.assertEqual(self.matcher.get_run(self.finder,run)['status'], 'completed')
        self.assertTrue(NotificationStore(self.service).list(self.owner)['items'])
        with self.service.connection() as db:
            self.assertEqual(db.execute('SELECT mail_queued FROM match_alerts').fetchone()[0], 0)
        self.matcher.mailer = self.mailer
        self.matcher.dispatch_match_mail()
        self.assertEqual(len(list(self.mailer.mailbox_dir.glob('*.eml'))), 1)

    def test_invalid_or_closed_pairs_do_not_alert(self):
        self.complete(self.lost, self.lost, self.owner)
        with self.service.connection() as db:
            db.execute("UPDATE reports SET status='returned' WHERE id=?", (self.found['id'],))
        self.complete(self.lost,self.found,self.owner)
        self.assertEqual(list(self.mailer.mailbox_dir.glob('*.eml')), [])
        notices = NotificationStore(self.service).list(self.owner)['items']
        self.assertFalse(any(n['type']=='match.found' for n in notices))

    def test_no_match_does_not_alert_lost_owner(self):
        with self.service.connection() as db:
            self.matcher._notify_lost_owners(db,self.found['id'],[])
        self.matcher.dispatch_match_mail()
        self.assertEqual(NotificationStore(self.service).list(self.owner)['items'], [])
        self.assertEqual(list(self.mailer.mailbox_dir.glob('*.eml')), [])
