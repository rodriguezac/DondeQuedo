import contextlib
import io
import json
import stat
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from campus_recupera.auth import AuthStore
from campus_recupera.presentation_demo import main, prepare
from campus_recupera.service import Service
from campus_recupera.media import MediaStore


class PresentationDemoTests(unittest.TestCase):
    def test_cli_prepares_real_accounts_photos_and_pending_claim_without_inference_or_secret_output(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            output = io.StringIO()
            with patch('campus_recupera.presentation_demo.prepare_ai') as inference, contextlib.redirect_stdout(output):
                main(['--database', str(base/'demo.sqlite3'), '--photos', str(base/'photos')])
            inference.assert_not_called()
            result = json.loads(output.getvalue())
            access = Path(result['access_file'])
            self.assertEqual(stat.S_IMODE(access.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(Path(result['database']).stat().st_mode), 0o600)
            passwords = [line.removeprefix('Contraseña: ') for line in access.read_text().splitlines() if line.startswith('Contraseña: ')]
            self.assertEqual(len(set(passwords)), 3)
            self.assertTrue(all(len(value) >= 12 and value not in output.getvalue() for value in passwords))
            service = Service(result['database'])
            auth = AuthStore(service)
            student = auth.login('ana@presentation.example.test', passwords[0])['user']
            finder = auth.login('luis@presentation.example.test', passwords[1])['user']
            custodian = auth.login('personal@presentation.example.test', passwords[2])['user']
            self.assertEqual((student['profile'], finder['profile'], custodian['role']), ('student', 'finder', 'custodian'))
            media = MediaStore(service, result['photos'])
            self.assertEqual(len(service.list_reports()), 2)
            self.assertEqual(len(media.list_for_report(student, result['lost_report_id'])), 1)
            self.assertEqual(len(media.list_for_report(finder, result['found_report_id'])), 1)
            self.assertEqual(service.get_claim(student, result['claim_id'])['status'], 'pending')

    def test_existing_database_photos_or_access_are_never_modified(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for collision in ['database', 'photos', 'access']:
                with self.subTest(collision=collision):
                    root = base/collision
                    root.mkdir()
                    paths = {'database': root/'db.sqlite3', 'photos': root/'photos', 'access': root/'access.txt'}
                    target = paths[collision]
                    target.write_bytes(b'KEEP EXISTING BYTES')
                    with self.assertRaises(FileExistsError):
                        prepare(paths['database'], paths['photos'], paths['access'])
                    self.assertEqual(target.read_bytes(), b'KEEP EXISTING BYTES')
                    self.assertEqual(list(root.iterdir()), [target])
