"""Bandeja interna de avisos: permisos por destinatario y eventos idempotentes.

No envía correo ni publica en servicios externos. El helper de inserción permite
que cambios de dominio, auditoría y avisos se confirmen en la misma transacción.
"""
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit
from uuid import uuid4
from .database import table_exists, PostgresConnection


class NotificationStore:
    def __init__(self, service):
        self.service = service
        with service.connection() as db:
            self.initialize(db)

    @staticmethod
    def initialize(db):
        # Sin FK a users para conservar la inicialización histórica Service antes
        # de AuthStore. insert_into solo admite destinatarios registrados reales.
        db.executescript('''
            CREATE TABLE IF NOT EXISTS notifications (
                id TEXT PRIMARY KEY, user_id TEXT NOT NULL, event_key TEXT NOT NULL,
                type TEXT NOT NULL, title TEXT NOT NULL, message TEXT NOT NULL,
                target_path TEXT NOT NULL, read_at TEXT, created_at TEXT NOT NULL,
                UNIQUE(user_id,event_key)
            );
            CREATE INDEX IF NOT EXISTS notifications_user_created
                ON notifications(user_id,created_at);
        ''')
        if isinstance(db, PostgresConnection):
            db.execute('ALTER TABLE notifications ADD COLUMN IF NOT EXISTS dismissed_at TEXT')
        elif 'dismissed_at' not in [row['name'] for row in db.execute('PRAGMA table_info(notifications)')]:
            db.execute('ALTER TABLE notifications ADD COLUMN dismissed_at TEXT')

        db.execute('CREATE INDEX IF NOT EXISTS notifications_recipient_page ON notifications(user_id,created_at DESC,id DESC) WHERE dismissed_at IS NULL')

    @staticmethod
    def _has_users(db):
        return table_exists(db, 'users')

    @staticmethod
    def insert_into(db, user_id, *, event_key, type, title, message, target_path):
        """Inserta dentro de la transacción del llamador; devuelve ID o None sin usuario.

        Los textos deben ser mensajes del backend, no evidencia privada ni salida
        libre del modelo. Repetir el mismo evento/usuario no crea avisos duplicados.
        """
        from .service import DomainError
        values = {'event_key': (event_key, 200), 'type': (type, 80), 'title': (title, 160),
                  'message': (message, 800), 'target_path': (target_path, 500)}
        for key, (value, limit) in values.items():
            if not isinstance(value, str) or not value.strip() or len(value) > limit:
                raise DomainError('Aviso interno inválido: '+key)
        url = urlsplit(target_path)
        if url.scheme or url.netloc or url.path != '/app' or any(ord(c) < 32 for c in target_path):
            raise DomainError('Destino de aviso no permitido')
        if not isinstance(user_id, str) or not user_id or not NotificationStore._has_users(db):
            return None
        if db.execute('SELECT 1 FROM users WHERE id=?', (user_id,)).fetchone() is None:
            return None
        notification_id = uuid4().hex
        created = datetime.now(timezone.utc).isoformat()
        db.execute('''INSERT INTO notifications
            (id,user_id,event_key,type,title,message,target_path,created_at)
            VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(user_id,event_key) DO NOTHING''',
            (notification_id, user_id, event_key, type, title, message, target_path, created))
        return db.execute('SELECT id FROM notifications WHERE user_id=? AND event_key=?',
                          (user_id,event_key)).fetchone()['id']

    @staticmethod
    def _user(db, actor):
        from .service import DomainError
        if (not isinstance(actor, dict) or not isinstance(actor.get('id'), str)
                or not actor['id'] or not NotificationStore._has_users(db)
                or db.execute('SELECT 1 FROM users WHERE id=?', (actor['id'],)).fetchone() is None):
            raise DomainError('Inicia sesión para consultar avisos', 401)
        return actor['id']

    @staticmethod
    def _public(row):
        return {key: row[key] for key in ('id','type','title','message','target_path','read_at','created_at')}

    def list(self, actor, *, page=1, page_size=100, snapshot=None):
        from .pagination import page_options, page_metadata
        page, page_size, snapshot = page_options(page, page_size, snapshot)
        with self.service.connection() as db:
            user_id = self._user(db, actor)
            condition = 'user_id=? AND dismissed_at IS NULL AND created_at<=?'
            total = db.execute('SELECT count(*) FROM notifications WHERE '+condition,
                               (user_id, snapshot)).fetchone()[0]
            result = page_metadata(page, page_size, total, snapshot)
            rows = db.execute('SELECT * FROM notifications WHERE '+condition+
                ' ORDER BY created_at DESC,id DESC LIMIT ? OFFSET ?',
                (user_id, snapshot, page_size, (result['page']-1)*page_size)).fetchall()
            unread = db.execute('SELECT count(*) FROM notifications WHERE user_id=? AND read_at IS NULL AND dismissed_at IS NULL',
                                (user_id,)).fetchone()[0]
        return {**result, 'items': [self._public(row) for row in rows], 'unread_count': unread}

    def mark_read(self, actor, notification_id):
        from .service import DomainError
        if not isinstance(notification_id, str) or not re.fullmatch(r'[0-9a-f]{32}', notification_id):
            raise DomainError('Aviso no encontrado', 404)
        with self.service.connection() as db:
            user_id = self._user(db, actor)
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT * FROM notifications WHERE id=? AND user_id=? AND dismissed_at IS NULL',
                             (notification_id,user_id)).fetchone()
            if row is None:
                raise DomainError('Aviso no encontrado', 404)
            if row['read_at'] is None:
                db.execute('UPDATE notifications SET read_at=? WHERE id=? AND user_id=?',
                           (datetime.now(timezone.utc).isoformat(),notification_id,user_id))
                row = db.execute('SELECT * FROM notifications WHERE id=? AND user_id=?',
                                 (notification_id,user_id)).fetchone()
        return self._public(row)

    def set_dismissed(self, actor, notification_id, *, dismissed):
        """Hide/restore only the recipient's notice, preserving event idempotency."""
        from .service import DomainError
        if not isinstance(notification_id, str) or not re.fullmatch(r'[0-9a-f]{32}', notification_id):
            raise DomainError('Aviso no encontrado', 404)
        with self.service.connection() as db:
            user_id = self._user(db, actor)
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT * FROM notifications WHERE id=? AND user_id=?',
                             (notification_id,user_id)).fetchone()
            if row is None:
                raise DomainError('Aviso no encontrado', 404)
            value = (row['dismissed_at'] or datetime.now(timezone.utc).isoformat()) if dismissed else None
            db.execute('UPDATE notifications SET dismissed_at=? WHERE id=? AND user_id=?',
                       (value,notification_id,user_id))
        return {'ok': True}
