"""Fotografías de reportes, privadas para la comunidad autenticada."""
import io
import os
import re
import warnings
from pathlib import Path
from uuid import uuid4

from PIL import Image, ImageOps, UnidentifiedImageError

from .service import DomainError, timestamp
from .database import ensure_photo_consent

MAX_UPLOAD_BYTES = 6 * 1024 * 1024
MAX_IMAGE_PIXELS = 16_000_000
MAX_REPORT_PHOTOS = 5
FORMATS = {'JPEG': 'image/jpeg', 'PNG': 'image/png', 'WEBP': 'image/webp'}


class MediaStore:
    def __init__(self, service, storage_dir, *, object_store=None):
        self.service = service
        self.object_store = object_store
        self.storage_dir = Path(storage_dir).resolve()
        web_dir = (Path(__file__).parent / 'web').resolve()
        if self.storage_dir.is_relative_to(web_dir):
            raise ValueError('El almacenamiento de fotografías debe estar fuera del directorio web')
        self.storage_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        with service.connection() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS photos (
                    id TEXT PRIMARY KEY, report_id TEXT NOT NULL REFERENCES reports(id),
                    storage_name TEXT NOT NULL UNIQUE, width INTEGER NOT NULL, height INTEGER NOT NULL,
                    mime_type TEXT NOT NULL CHECK(mime_type='image/jpeg'), created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS photos_report ON photos(report_id);
            ''')
            ensure_photo_consent(db)

    @staticmethod
    def _authenticated(actor):
        if (not isinstance(actor, dict) or not isinstance(actor.get('id'), str)
                or not actor['id'] or actor.get('role') not in ('member', 'custodian')):
            raise DomainError('Inicia sesión para consultar fotografías', 401)

    @staticmethod
    def _public(row):
        return {'id': row['id'], 'report_id': row['report_id'], 'url': '/api/photos/'+row['id'],
                'width': row['width'], 'height': row['height'], 'mime_type': row['mime_type'], 'ai_consent':bool(row['ai_consent'])}

    def _report_for_upload(self, db, actor, report_id):
        row = db.execute('SELECT * FROM reports WHERE id=?', (report_id,)).fetchone()
        if row is None:
            raise DomainError('Reporte no encontrado', 404)
        if actor['role'] != 'custodian' and row['reporter_id'] != actor['id']:
            raise DomainError('Solo quien reportó el objeto o el personal responsable puede subir fotografías', 403)
        if row['status'] != 'open':
            raise DomainError('Solo se pueden añadir fotografías a reportes abiertos', 409)
        return row

    @staticmethod
    def _encode(raw, declared_mime):
        if not isinstance(raw, bytes) or not raw:
            raise DomainError('Se requiere una fotografía válida')
        if len(raw) > MAX_UPLOAD_BYTES:
            raise DomainError('La fotografía no puede superar 6 MiB', 413)
        if declared_mime not in FORMATS.values():
            raise DomainError('Solo se permiten fotografías JPEG, PNG o WebP', 415)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('error', Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(raw), formats=list(FORMATS)) as image:
                    if FORMATS.get(image.format) != declared_mime:
                        raise DomainError('El contenido no corresponde al tipo de fotografía indicado', 415)
                    width, height = image.size
                    if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
                        raise DomainError('La fotografía no puede superar 16 megapíxeles', 413)
                    if getattr(image, 'n_frames', 1) != 1:
                        raise DomainError('La fotografía debe ser una imagen estática')
                    image.verify()
                with Image.open(io.BytesIO(raw), formats=list(FORMATS)) as image:
                    image.load()
                    oriented = ImageOps.exif_transpose(image)
                    # Copia solo píxeles a una imagen nueva: no EXIF, XMP, ICC o comentarios heredados.
                    if oriented.mode in ('RGBA', 'LA') or 'transparency' in oriented.info:
                        rgba = oriented.convert('RGBA')
                        clean = Image.new('RGB', rgba.size, 'white')
                        clean.paste(rgba, mask=rgba.getchannel('A'))
                    else:
                        clean = Image.new('RGB', oriented.size)
                        clean.paste(oriented.convert('RGB'))
                    encoded = io.BytesIO()
                    clean.save(encoded, format='JPEG', quality=88, optimize=True, exif=b'', icc_profile=None)
                    if encoded.tell()>MAX_UPLOAD_BYTES:
                        raise DomainError('La fotografía recodificada supera 6 MiB. Reduce sus dimensiones antes de subirla.',413)
                    return encoded.getvalue(), clean.width, clean.height
        except DomainError:
            raise
        except (Image.DecompressionBombError, Image.DecompressionBombWarning):
            raise DomainError('La fotografía supera el tamaño de imagen permitido', 413)
        except (UnidentifiedImageError, OSError, ValueError, SyntaxError, EOFError):
            raise DomainError('No se pudo leer la fotografía. Usa un archivo JPEG, PNG o WebP válido')

    def _path(self, storage_name):
        if not isinstance(storage_name, str) or not re.fullmatch(r'[0-9a-f]{32}\.jpg', storage_name):
            raise DomainError('Fotografía no disponible', 404)
        path = self.storage_dir / storage_name
        if path.is_symlink() or path.resolve().parent != self.storage_dir:
            raise DomainError('Fotografía no disponible', 404)
        return path

    def upload(self, actor, report_id, raw, declared_mime, *, ai_consent=False):
        self._authenticated(actor)
        if type(ai_consent) is not bool:
            raise DomainError('Consentimiento de fotografía inválido')
        with self.service.connection() as db:
            self._report_for_upload(db, actor, report_id)
        encoded, width, height = self._encode(raw, declared_mime)
        photo_id = uuid4().hex
        storage_name = photo_id+'.jpg'
        path = self._path(storage_name)
        created_file = False
        try:
            with self.service.connection() as db:
                db.execute('BEGIN IMMEDIATE')
                self._report_for_upload(db, actor, report_id)
                count = db.execute('SELECT count(*) FROM photos WHERE report_id=?', (report_id,)).fetchone()[0]
                if count >= MAX_REPORT_PHOTOS:
                    raise DomainError('Cada reporte admite como máximo cinco fotografías', 409)
                if self.object_store:
                    self.object_store.put(storage_name, encoded)
                    created_file = True
                else:
                    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                    created_file = True
                    with os.fdopen(fd, 'wb') as destination:
                        destination.write(encoded)
                db.execute('''INSERT INTO photos(id,report_id,storage_name,width,height,mime_type,created_at,ai_consent)
                    VALUES(?,?,?,?,?,'image/jpeg',?,?)''',
                    (photo_id, report_id, storage_name, width, height, timestamp(),int(ai_consent)))
                row = db.execute('SELECT * FROM photos WHERE id=?', (photo_id,)).fetchone()
        except Exception:
            if created_file:
                try:
                    if self.object_store:
                        self.object_store.delete(storage_name)
                    else:
                        path.unlink(missing_ok=True)
                except (DomainError, OSError):
                    pass  # Unreferenced private object can be cleaned by administration.
            raise
        return self._public(row)

    def list_for_report(self, actor, report_id):
        self._authenticated(actor)
        with self.service.connection() as db:
            if db.execute('SELECT 1 FROM reports WHERE id=?', (report_id,)).fetchone() is None:
                raise DomainError('Reporte no encontrado', 404)
            return [self._public(row) for row in db.execute(
                'SELECT * FROM photos WHERE report_id=? ORDER BY created_at,id', (report_id,))]

    def read(self, actor, photo_id):
        self._authenticated(actor)
        if not isinstance(photo_id, str) or not re.fullmatch(r'[0-9a-f]{32}', photo_id):
            raise DomainError('Fotografía no encontrada', 404)
        with self.service.connection() as db:
            row = db.execute('SELECT * FROM photos WHERE id=?', (photo_id,)).fetchone()
        if row is None:
            raise DomainError('Fotografía no encontrada', 404)
        try:
            return (self.object_store.get(row['storage_name']) if self.object_store else self._path(row['storage_name']).read_bytes()), 'image/jpeg'
        except FileNotFoundError:
            raise DomainError('Fotografía no disponible', 404)

    def delete(self, actor, report_id, photo_id):
        self._authenticated(actor)
        if not isinstance(photo_id, str) or not re.fullmatch(r'[0-9a-f]{32}', photo_id):
            raise DomainError('Fotografía no encontrada', 404)
        with self.service.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            report = db.execute('SELECT * FROM reports WHERE id=?', (report_id,)).fetchone()
            if report is None:
                raise DomainError('Reporte no encontrado', 404)
            if actor['role'] != 'custodian' and report['reporter_id'] != actor['id']:
                raise DomainError('Solo quien reportó el objeto o el personal responsable puede eliminar fotografías', 403)
            if report['status'] != 'open':
                raise DomainError('Solo se pueden eliminar fotografías de reportes abiertos', 409)
            row = db.execute('SELECT * FROM photos WHERE id=? AND report_id=?', (photo_id, report_id)).fetchone()
            if row is None:
                raise DomainError('Fotografía no encontrada', 404)
            storage_name = row['storage_name']
            db.execute('DELETE FROM photos WHERE id=? AND report_id=?', (photo_id, report_id))
            self.service.audit(db, actor, 'photo.deleted', photo_id)
        try:
            if self.object_store:
                self.object_store.delete(storage_name)
            else:
                self._path(storage_name).unlink(missing_ok=True)
        except (DomainError, OSError):
            pass  # Unreferenced private object can be cleaned by administration.
        return {'ok': True, 'id': photo_id, 'report_id': report_id}
