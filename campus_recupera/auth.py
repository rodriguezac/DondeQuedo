"""Cuentas y sesiones locales reales; no implementa verificación de correo."""
import hashlib
import re
import secrets
import sqlite3
import time
from uuid import uuid4

from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError

from .service import DomainError, required, timestamp

SESSION_TTL_SECONDS = 12 * 60 * 60
LOGIN_WINDOW_SECONDS = 15 * 60
EMAIL_ATTEMPTS = 5
CLIENT_ATTEMPTS = 30


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


class AuthStore:
    def __init__(self, service):
        self.service = service
        self.hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2,
                                     hash_len=32, salt_len=16, type=Type.ID)
        self._dummy_hash = self.hasher.hash(secrets.token_urlsafe(32))
        with service.connection() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('member','custodian')),
                    profile TEXT NOT NULL CHECK(profile IN ('student','finder')),
                    email_verified INTEGER NOT NULL DEFAULT 0 CHECK(email_verified IN (0,1)),
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sessions (
                    token_hash TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    csrf_token TEXT NOT NULL, created_at REAL NOT NULL, expires_at REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);
                CREATE TABLE IF NOT EXISTS login_limits (
                    key_hash TEXT PRIMARY KEY, attempts INTEGER NOT NULL,
                    window_start REAL NOT NULL
                );
            ''')

    @staticmethod
    def _public(row):
        return {key: (bool(row[key]) if key == 'email_verified' else row[key])
                for key in ('id', 'name', 'email', 'role', 'profile', 'email_verified')}

    @staticmethod
    def _email(value):
        if not isinstance(value, str):
            raise DomainError('Correo electrónico inválido')
        email = value.strip().casefold()
        if len(email) > 254 or not email.isascii() or not re.fullmatch(r'[^@\s]{1,64}@[^@\s]+\.[^@\s]+', email):
            raise DomainError('Correo electrónico inválido')
        if any(ord(char) < 33 or ord(char) == 127 for char in email):
            raise DomainError('Correo electrónico inválido')
        return email

    @staticmethod
    def _password(value):
        if not isinstance(value, str) or not 12 <= len(value) <= 128 or not value.strip():
            raise DomainError('La contraseña debe tener entre 12 y 128 caracteres')
        try:
            value.encode('utf-8')
        except UnicodeError:
            raise DomainError('La contraseña contiene caracteres inválidos')
        return value

    @staticmethod
    def _profile(value):
        if value not in ('student', 'finder'):
            raise DomainError('El perfil debe ser student o finder')
        return value

    def _create_user(self, data, role):
        name = required(data, 'name', 80)
        if any(ord(char) < 32 or ord(char) == 127 for char in name):
            raise DomainError('Nombre inválido')
        email = self._email(data.get('email'))
        password = self._password(data.get('password'))
        profile = self._profile(data.get('profile', 'student'))
        password_hash = self.hasher.hash(password)
        user_id = uuid4().hex
        with self.service.connection() as db:
            try:
                db.execute('''INSERT INTO users
                    (id,name,email,password_hash,role,profile,email_verified,created_at)
                    VALUES(?,?,?,?,?,?,0,?)''',
                    (user_id, name, email, password_hash, role, profile, timestamp()))
            except sqlite3.IntegrityError:
                raise DomainError('No se pudo completar el registro con ese correo', 409)
            row = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
        return self._public(row)

    def register(self, data):
        if not isinstance(data, dict):
            raise DomainError('Se requieren los datos de registro')
        # Ningún rol, ID o email_verified enviado por el cliente se copia a la cuenta.
        return self._create_user(data, 'member')

    def create_custodian(self, name, email, password):
        """Provisión administrativa; exponer únicamente mediante la CLI local."""
        return self._create_user({'name': name, 'email': email, 'password': password,
                                  'profile': 'finder'}, 'custodian')

    def _consume_login_attempt(self, email, client_id):
        now = time.time()
        client = client_id if isinstance(client_id, str) else ''
        keys = [(digest('email:'+email), EMAIL_ATTEMPTS),
                (digest('client:'+client[:256]), CLIENT_ATTEMPTS)]
        denied = False
        with self.service.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('DELETE FROM login_limits WHERE window_start<=?',
                       (now - LOGIN_WINDOW_SECONDS,))
            for key, limit in keys:
                row = db.execute('SELECT attempts FROM login_limits WHERE key_hash=?', (key,)).fetchone()
                if row and row['attempts'] >= limit:
                    denied = True
            if not denied:
                for key, _ in keys:
                    db.execute('''INSERT INTO login_limits(key_hash,attempts,window_start)
                        VALUES(?,1,?) ON CONFLICT(key_hash) DO UPDATE SET attempts=attempts+1''',
                        (key, now))
        if denied:
            raise DomainError('Demasiados intentos. Intenta de nuevo más tarde', 429)

    def login(self, email, password, client_id=''):
        raw_email = email.strip().casefold() if isinstance(email, str) else ''
        # También limita cuentas inexistentes y correos malformados sin enumerarlas.
        self._consume_login_attempt(raw_email[:254], client_id)
        try:
            normalized = self._email(email)
        except DomainError:
            normalized = ''
        with self.service.connection() as db:
            row = db.execute('SELECT * FROM users WHERE email=?', (normalized,)).fetchone()
        candidate = password if isinstance(password, str) and len(password) <= 128 else ''
        try:
            valid = self.hasher.verify(row['password_hash'] if row else self._dummy_hash, candidate)
        except (VerificationError, InvalidHashError, UnicodeError):
            valid = False
        if not row or not valid:
            raise DomainError('Correo o contraseña incorrectos', 401)
        now = time.time()
        token, csrf_token = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        with self.service.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('DELETE FROM sessions WHERE expires_at<=?', (now,))
            if self.hasher.check_needs_rehash(row['password_hash']):
                db.execute('UPDATE users SET password_hash=? WHERE id=?',
                           (self.hasher.hash(candidate), row['id']))
            db.execute('INSERT INTO sessions(token_hash,user_id,csrf_token,created_at,expires_at) VALUES(?,?,?,?,?)',
                       (digest(token), row['id'], csrf_token, now, now + SESSION_TTL_SECONDS))
            # El presupuesto por cliente no se reinicia al autenticar otra cuenta.
            db.execute('DELETE FROM login_limits WHERE key_hash=?', (digest('email:'+normalized),))
        return {'user': self._public(row), 'token': token, 'csrf_token': csrf_token}

    def resolve(self, token):
        if not isinstance(token, str) or not token or len(token) > 256:
            raise DomainError('Inicia sesión para continuar', 401)
        now = time.time()
        with self.service.connection() as db:
            row = db.execute('''SELECT u.*,s.csrf_token,s.expires_at FROM sessions s
                JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>?''',
                (digest(token), now)).fetchone()
        if row is None:
            raise DomainError('Inicia sesión para continuar', 401)
        return {'user': self._public(row), 'csrf_token': row['csrf_token']}

    def logout(self, token):
        if not isinstance(token, str) or not token or len(token) > 256:
            return
        with self.service.connection() as db:
            db.execute('DELETE FROM sessions WHERE token_hash=?', (digest(token),))

    def update_profile(self, user_id, profile):
        profile = self._profile(profile)
        with self.service.connection() as db:
            db.execute('UPDATE users SET profile=? WHERE id=?', (profile, user_id))
            row = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
        if row is None:
            raise DomainError('Usuario no encontrado', 404)
        return self._public(row)
