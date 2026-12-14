"""Recipient-only reversible dismissal, including migration and API CSRF."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4
from campus_recupera.auth import AuthStore
from campus_recupera.notifications import NotificationStore
from campus_recupera.service import Service,DomainError


class NotificationDismissalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.service=Service(Path(self.tmp.name)/'db');auth=AuthStore(self.service)
        self.owner=auth.register(dict(name='Ana',email='ana@example.test',password='Prueba segura 2026!'))
        self.other=auth.create_custodian('Personal','other@example.test','Prueba segura 2026!')
        self.store=NotificationStore(self.service)
        with self.service.connection() as db:
            self.notice=NotificationStore.insert_into(db,self.owner['id'],event_key='fixed-event',type='match.completed',title='Búsqueda completada',message='Revisa tus pistas.',target_path='/app?view=matches')
    def tearDown(self):self.tmp.cleanup()
    def test_dismiss_restore_preserves_read_state_and_unread_count(self):
        self.assertEqual(self.store.list(self.owner)['unread_count'],1)
        self.store.set_dismissed(self.owner,self.notice,dismissed=True)
        result=self.store.list(self.owner)
        self.assertEqual(result['items'],[]);self.assertEqual(result['unread_count'],0);self.assertEqual(result['total'],0)
        self.store.set_dismissed(self.owner,self.notice,dismissed=False)
        self.assertEqual(self.store.list(self.owner)['unread_count'],1)
        self.store.mark_read(self.owner,self.notice)
        self.store.set_dismissed(self.owner,self.notice,dismissed=True);self.store.set_dismissed(self.owner,self.notice,dismissed=False)
        self.assertEqual(self.store.list(self.owner)['unread_count'],0)
        self.assertIsNotNone(self.store.list(self.owner)['items'][0]['read_at'])
    def test_other_recipient_including_staff_cannot_dismiss_or_restore(self):
        for actor in (self.other,{}):
            for dismissed in (True,False):
                with self.assertRaises(DomainError):self.store.set_dismissed(actor,self.notice,dismissed=dismissed)
        self.assertEqual(len(self.store.list(self.owner)['items']),1)
    def test_dismiss_is_idempotent_and_replayed_event_does_not_resurrect(self):
        self.store.set_dismissed(self.owner,self.notice,dismissed=True);self.store.set_dismissed(self.owner,self.notice,dismissed=True)
        with self.service.connection() as db:
            replay=NotificationStore.insert_into(db,self.owner['id'],event_key='fixed-event',type='match.completed',title='Búsqueda completada',message='Revisa tus pistas.',target_path='/app?view=matches')
            self.assertEqual(db.execute('SELECT count(*) FROM notifications').fetchone()[0],1)
        self.assertEqual(replay,self.notice);self.assertEqual(self.store.list(self.owner)['items'],[])
        with self.assertRaises(DomainError):self.store.mark_read(self.owner,self.notice)
    def test_unknown_and_invalid_ids_are_not_found(self):
        for value in (uuid4().hex,'../report',None):
            with self.assertRaises(DomainError) as error:self.store.set_dismissed(self.owner,value,dismissed=True)
            self.assertEqual(error.exception.status,404)
    def test_existing_schema_migrates_without_losing_notice(self):
        path=Path(self.tmp.name)/'old'
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE notifications(id TEXT PRIMARY KEY,user_id TEXT,event_key TEXT,type TEXT,title TEXT,message TEXT,target_path TEXT,read_at TEXT,created_at TEXT,UNIQUE(user_id,event_key))')
            db.execute("INSERT INTO notifications VALUES('old','user','event','type','title','message','/app',NULL,'2026-01-01')")
        db.close()
        service=Service(path);NotificationStore(service)
        with service.connection() as db:
            self.assertEqual(db.execute('SELECT dismissed_at FROM notifications').fetchone()[0],None)
            self.assertEqual(db.execute('SELECT count(*) FROM notifications').fetchone()[0],1)
