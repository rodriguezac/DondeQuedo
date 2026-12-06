import io
import sqlite3
import tempfile
import time
import unittest
from contextlib import chdir, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from argon2 import extract_parameters, Type

from campus_recupera.auth import AuthStore, digest, SESSION_TTL_SECONDS, LOGIN_WINDOW_SECONDS
from campus_recupera.service import DomainError, Service

PASSWORD = 'Una frase de prueba 2026!'


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.service = Service(Path(self.tmp.name) / 'auth.sqlite3')
        self.auth = AuthStore(self.service)
        self.data = {'name': 'Ana Prueba', 'email': 'ana@example.test', 'password': PASSWORD}

    def tearDown(self):
        self.tmp.cleanup()

    def register(self, **updates):
        return self.auth.register(self.data | updates)

    def assert_status(self, status, operation):
        with self.assertRaises(DomainError) as error:
            operation()
        self.assertEqual(error.exception.status, status)
        return str(error.exception)

    def test_registration_normalizes_email_and_uses_argon2id_without_granting_privileges(self):
        user = self.register(email=' ANA@EXAMPLE.TEST ', role='custodian', id='finder-demo', email_verified=True)
        self.assertEqual(user['email'], 'ana@example.test')
        self.assertEqual(user['role'], 'member')
        self.assertEqual(user['profile'], 'student')
        self.assertIs(user['email_verified'], False)
        self.assertNotEqual(user['id'], 'finder-demo')
        self.assertNotIn('password', user)
        self.assertNotIn('password_hash', user)
        with self.service.connection() as db:
            row = db.execute('SELECT * FROM users WHERE id=?', (user['id'],)).fetchone()
        params = extract_parameters(row['password_hash'])
        self.assertEqual(params.type, Type.ID)
        self.assertGreaterEqual(params.memory_cost, 19456)
        self.assertGreaterEqual(params.time_cost, 2)
        self.assertTrue(self.auth.hasher.verify(row['password_hash'], PASSWORD))

    def test_registration_validates_name_email_profile_and_password(self):
        for update in [{'name':''}, {'name':'A'*81}, {'name':'Ana\nPrueba'}, {'email':'wrong'},
                       {'email':'a@b.test\x00'}, {'profile':'custodian'}, {'password':'short'},
                       {'password':'x'*129}, {'password':' '*12}, {'password':'x'*12+'\ud800'}]:
            with self.subTest(update=update):
                self.assert_status(400, lambda: self.auth.register(self.data | update))
        user = self.register(profile='finder')
        self.assertEqual(user['profile'], 'finder')
        self.assert_status(409, lambda: self.register(email='ANA@EXAMPLE.TEST'))

    def test_login_session_hash_csrf_ttl_logout_and_opaque_random_tokens(self):
        user = self.register()
        before = time.time()
        session = self.auth.login('ANA@EXAMPLE.TEST', PASSWORD, '127.0.0.1')
        other = self.auth.login('ana@example.test', PASSWORD, '127.0.0.1')
        self.assertNotEqual(session['token'], other['token'])
        self.assertNotEqual(session['csrf_token'], other['csrf_token'])
        self.assertGreaterEqual(len(session['token']), 40)
        self.assertEqual(self.auth.resolve(session['token']),
                         {'user': user, 'csrf_token': session['csrf_token']})
        with self.service.connection() as db:
            stored = dict(db.execute('SELECT * FROM sessions WHERE token_hash=?',
                                     (digest(session['token']),)).fetchone())
            dumped = str([dict(row) for row in db.execute('SELECT * FROM sessions')])
        self.assertNotIn(session['token'], dumped)
        self.assertEqual(stored['expires_at'] - stored['created_at'], SESSION_TTL_SECONDS)
        self.assertGreaterEqual(stored['created_at'], before)
        self.auth.logout(session['token'])
        self.auth.logout(session['token'])
        self.assert_status(401, lambda: self.auth.resolve(session['token']))
        self.assertEqual(self.auth.resolve(other['token'])['user']['id'], user['id'])

    def test_expired_or_unknown_sessions_are_rejected(self):
        self.register()
        session = self.auth.login(self.data['email'], PASSWORD, '127.0.0.1')
        with self.service.connection() as db:
            db.execute('UPDATE sessions SET expires_at=?', (time.time()-1,))
        for token in [session['token'], 'unknown-token', '', None, 'x'*257]:
            with self.subTest(token=token):
                self.assert_status(401, lambda: self.auth.resolve(token))

    def test_login_failure_is_generic_for_wrong_password_unknown_and_malformed_email(self):
        self.register()
        errors = []
        for email, password in [('ana@example.test','incorrecta'), ('nobody@example.test',PASSWORD),
                                ('not-an-email',PASSWORD), (None, None), ('unicode@example.test','x'*12+'\ud800')]:
            errors.append(self.assert_status(401, lambda: self.auth.login(email,password,'127.0.0.1')))
        self.assertEqual(len(set(errors)), 1)

    def test_rate_limit_persists_per_email_across_instances_and_different_clients(self):
        self.register()
        for number in range(5):
            self.assert_status(401, lambda: self.auth.login(self.data['email'],'bad',f'client-{number}'))
        reopened = AuthStore(self.service)
        self.assert_status(429, lambda: reopened.login(self.data['email'],PASSWORD,'new-client'))
        with self.service.connection() as db:
            db.execute('UPDATE login_limits SET window_start=?', (time.time()-LOGIN_WINDOW_SECONDS-1,))
        self.assertEqual(reopened.login(self.data['email'],PASSWORD,'new-client')['user']['email'], self.data['email'])

    def test_rate_limit_by_client_cannot_be_reset_with_different_emails_or_success(self):
        self.register()
        with self.service.connection() as db:
            db.execute('INSERT INTO login_limits VALUES(?,?,?)', (digest('client:shared-ip'),29,time.time()))
        self.auth.login(self.data['email'],PASSWORD,'shared-ip')
        self.assert_status(429, lambda: self.auth.login('other@example.test','bad','shared-ip'))
        self.assert_status(401, lambda: self.auth.login('other@example.test','bad','new-ip'))

    def test_profile_change_never_changes_role_or_claims_legacy_reports(self):
        legacy = {'id':'finder-demo','role':'member'}
        report = self.service.create_report(legacy, {'kind':'found','title':'Libro','description':'Libro rojo',
            'category':'Libros','location':'Biblioteca','event_date':'2026-01-01'})
        user = self.register(id='finder-demo')
        changed = self.auth.update_profile(user['id'], 'finder')
        self.assertEqual(changed['role'], 'member')
        self.assertEqual(changed['profile'], 'finder')
        self.assert_status(400, lambda: self.auth.update_profile(user['id'], 'custodian'))
        self.assert_status(404, lambda: self.auth.update_profile('missing', 'student'))
        with self.service.connection() as db:
            self.assertEqual(db.execute('SELECT reporter_id FROM reports WHERE id=?',(report['id'],)).fetchone()[0], 'finder-demo')

    def test_custodian_can_only_be_created_by_explicit_provisioning_method(self):
        user = self.auth.create_custodian('Responsable', 'staff@example.test', PASSWORD)
        self.assertEqual(user['role'], 'custodian')
        self.assertIs(user['email_verified'], False)
        changed = self.auth.update_profile(user['id'], 'student')
        self.assertEqual(changed['role'], 'custodian')

    def test_cli_uses_getpass_and_never_prints_password(self):
        from campus_recupera import manage
        output = io.StringIO()
        database = str(Path(self.tmp.name)/'cli.sqlite3')
        with patch('sys.argv', ['manage','create-custodian','--name','Responsable',
                               '--email','staff@example.test','--database',database]), \
             patch.object(manage, 'getpass', side_effect=[PASSWORD,PASSWORD]), redirect_stdout(output):
            manage.main()
        self.assertNotIn(PASSWORD, output.getvalue())
        self.assertIn('Cuenta de personal responsable creada',output.getvalue())
        store = AuthStore(Service(database))
        self.assertEqual(store.login('staff@example.test',PASSWORD,'cli-test')['user']['role'],'custodian')

    def test_cli_default_database_is_separate_from_demo(self):
        from campus_recupera import manage
        with chdir(self.tmp.name), \
             patch('sys.argv',['manage','create-custodian','--name','Responsable','--email','staff@example.test']), \
             patch.object(manage,'getpass',side_effect=[PASSWORD,PASSWORD]), redirect_stdout(io.StringIO()):
            manage.main()
            self.assertTrue(Path('var/app.sqlite3').is_file())
            self.assertFalse(Path('var/demo-web.sqlite3').exists())
