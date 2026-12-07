"""Prepare isolated, fictional presentation data; never starts a server or sends mail."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import multiprocessing
import os
from pathlib import Path
import secrets
import shutil
import time
from zoneinfo import ZoneInfo

from .auth import AuthStore
from .media import MediaStore
from .service import Service, timestamp

ROOT = Path(__file__).resolve().parents[1]


def _password():
    return 'DemoA9-' + secrets.token_urlsafe(24)


def prepare(database='var/presentation.sqlite3', photos='var/presentation-photos', access_file=None):
    """Return public IDs/paths. Credentials are written exclusively to a private file."""
    database, photos = Path(database).resolve(), Path(photos).resolve()
    access_file = Path(access_file).resolve() if access_file else database.with_name(database.stem + '-access.txt')
    if len({database, photos, access_file}) != 3:
        raise ValueError('Los destinos deben ser distintos.')
    for destination in [database, photos, access_file]:
        if destination.exists() or destination.is_symlink():
            raise FileExistsError('La demo requiere destinos nuevos; no se modifica ningún destino existente.')
    fixture = ROOT / 'fixtures/evaluation/photos/book_red.png'
    raw = fixture.read_bytes()
    created, access_fd = [], None
    try:
        database.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        photos.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        access_file.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(database, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        created.append(database)
        photos.mkdir(mode=0o700)
        created.append(photos)
        access_fd = os.open(access_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        created.append(access_file)
        service = Service(database)
        auth, media = AuthStore(service), MediaStore(service, photos)
        users, credentials = {}, []
        for key, name, email, profile in [
            ('student', 'Ana Demo', 'ana@presentation.example.test', 'student'),
            ('finder', 'Luis Demo', 'luis@presentation.example.test', 'finder'),
            ('custodian', 'Personal Demo', 'personal@presentation.example.test', 'finder'),
        ]:
            password = _password()
            user = auth.create_custodian(name, email, password) if key == 'custodian' else auth.register(
                {'name': name, 'email': email, 'password': password, 'profile': profile})
            users[key] = user
            credentials.append(f'{name} ({key})\nCorreo: {email}\nContraseña: {password}\n')
        today = datetime.now(ZoneInfo('America/Panama')).date().isoformat()
        common = {'category': 'Libros y útiles', 'location': 'Biblioteca central', 'event_date': today,
                  'description': 'Cuaderno rojo de tapa dura con una etiqueta blanca L9 en la portada.'}
        lost = service.create_report(users['student'], common | {'kind': 'lost', 'title': 'Perdí mi cuaderno rojo L9'})
        found = service.create_report(users['finder'], common | {'kind': 'found', 'title': 'Encontré un cuaderno rojo L9'})
        for user, report in [(users['student'], lost), (users['finder'], found)]:
            media.upload(user, report['id'], raw, 'image/png')
        claim = service.create_claim(users['student'], found['id'], {
            'evidence': 'Ejemplo ficticio: en la primera página escribí «Las ideas vuelven a casa» con tinta verde.'})
        result = {'database': str(database), 'photos': str(photos), 'access_file': str(access_file),
                  'users': {key: user['id'] for key, user in users.items()},
                  'lost_report_id': lost['id'], 'found_report_id': found['id'], 'claim_id': claim['id']}
        with os.fdopen(access_fd, 'w', encoding='utf-8') as stream:
            access_fd = None
            stream.write('DÓNDEQUEDÓ — DEMO FICTICIA LOCAL\nNo compartir este archivo ni mostrarlo en capturas.\n\n')
            stream.write('\n'.join(credentials))
            stream.write('\nReclamación pendiente: ' + claim['id'] + '\n')
        return result
    except BaseException:
        if access_fd is not None:
            os.close(access_fd)
        for destination in reversed(created):
            if destination.is_dir():
                shutil.rmtree(destination)
            else:
                destination.unlink(missing_ok=True)
        # SQLite auxiliary files can only belong to the newly reserved database.
        if database in created:
            for suffix in ['-wal', '-shm', '-journal']:
                Path(str(database) + suffix).unlink(missing_ok=True)
        raise


def _prepare_ai_worker(database, photos, user_id, source_id):
    from .matching import MatchingService
    service = Service(database)
    matching = MatchingService(service, MediaStore(service, photos))
    try:
        actor = {'id': user_id, 'role': 'member'}
        run = matching.start(actor, source_id)
        while matching.get_run(actor, run['id'])['status'] in ('queued', 'running'):
            time.sleep(0.25)
    except Exception:
        # Model unavailable/errors never become invented matches or leaked tracebacks.
        return
    finally:
        matching.close()


def prepare_ai(result, timeout=300):
    """Real local inference, bounded by a separate process; no canned matches."""
    process = multiprocessing.get_context('spawn').Process(target=_prepare_ai_worker, args=(
        result['database'], result['photos'], result['users']['student'], result['lost_report_id']))
    process.start()
    process.join(timeout)
    timed_out = process.is_alive()
    if timed_out:
        process.terminate()
        process.join(5)
        if process.is_alive():
            process.kill()
            process.join()
    service = Service(result['database'])
    with service.connection() as db:
        exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='match_runs'").fetchone()
        if timed_out and exists:
            db.execute("UPDATE match_runs SET status='failed',error=?,updated_at=? WHERE status IN ('queued','running')",
                       ('La preparación de la demo alcanzó el límite de tiempo. Puedes reintentar desde la aplicación.', timestamp()))
        row = db.execute('SELECT id,status FROM match_runs ORDER BY created_at DESC LIMIT 1').fetchone() if exists else None
    return {'status': 'timed_out' if timed_out else row['status'] if row else 'unavailable',
            'run_id': row['id'] if row else None}


def main(argv=None):
    parser = argparse.ArgumentParser(description='Prepara una demo ficticia aislada sin sobrescribir datos.')
    parser.add_argument('--database', default='var/presentation.sqlite3')
    parser.add_argument('--photos', default='var/presentation-photos')
    parser.add_argument('--access-file', default=None)
    parser.add_argument('--prepare-ai', action='store_true', help='Ejecuta IA local real (límite 300 s); opcional.')
    args = parser.parse_args(argv)
    try:
        result = prepare(args.database, args.photos, args.access_file)
    except (FileExistsError, ValueError) as error:
        parser.error(str(error))
    if args.prepare_ai:
        result['ai'] = prepare_ai(result)
    else:
        result['ai'] = {'status': 'not_requested'}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
