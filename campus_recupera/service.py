import re
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo


class DomainError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def required(data, key, limit=2000):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise DomainError(f'{key}: texto obligatorio de hasta {limit} caracteres')
    return value.strip()


class Service:
    def __init__(self, database):
        self.database = str(database)
        with self.connection() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS reports (
                    id TEXT PRIMARY KEY, reporter_id TEXT NOT NULL,
                    kind TEXT NOT NULL CHECK(kind IN ('lost','found')),
                    title TEXT NOT NULL, description TEXT NOT NULL,
                    category TEXT NOT NULL, location TEXT NOT NULL,
                    event_date TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open','returned')),
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS claims (
                    id TEXT PRIMARY KEY, report_id TEXT NOT NULL REFERENCES reports(id),
                    claimant_id TEXT NOT NULL, evidence TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending'
                        CHECK(status IN ('pending','approved','rejected','returned')),
                    reviewed_by TEXT, created_at TEXT NOT NULL
                );
                CREATE UNIQUE INDEX IF NOT EXISTS one_accepted_claim
                    ON claims(report_id) WHERE status IN ('approved','returned');
                CREATE UNIQUE INDEX IF NOT EXISTS one_active_claim_per_person
                    ON claims(report_id,claimant_id) WHERE status IN ('pending','approved','returned');
                CREATE TABLE IF NOT EXISTS audit (
                    id INTEGER PRIMARY KEY, actor_id TEXT NOT NULL,
                    action TEXT NOT NULL, entity_id TEXT NOT NULL, created_at TEXT NOT NULL
                );
            ''')

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.database, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    @staticmethod
    def audit(db, actor, action, entity_id):
        db.execute('INSERT INTO audit(actor_id,action,entity_id,created_at) VALUES(?,?,?,?)',
                   (actor['id'], action, entity_id, timestamp()))

    @staticmethod
    def custodian(actor):
        if actor.get('role') != 'custodian':
            raise DomainError('Solo el personal responsable puede realizar esta acción', 403)

    def create_report(self, actor, data):
        kind = required(data, 'kind', 5)
        if kind not in ('lost', 'found'):
            raise DomainError('kind debe ser lost o found')
        fields = {key: required(data, key, limit) for key, limit in
                  [('title', 120), ('description', 2000), ('category', 80),
                   ('location', 200), ('event_date', 10)]}
        if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', fields['event_date']):
            raise DomainError('event_date debe tener formato YYYY-MM-DD')
        try:
            event_date = date.fromisoformat(fields['event_date'])
        except ValueError:
            raise DomainError('event_date debe tener formato YYYY-MM-DD')
        if event_date > datetime.now(ZoneInfo("America/Panama")).date():
            raise DomainError('La fecha del objeto no puede estar en el futuro')
        fields['event_date'] = event_date.isoformat()
        report_id = uuid4().hex
        with self.connection() as db:
            db.execute('''INSERT INTO reports
                (id,reporter_id,kind,title,description,category,location,event_date,created_at)
                VALUES(?,?,?,?,?,?,?,?,?)''',
                (report_id, actor['id'], kind, fields['title'], fields['description'],
                 fields['category'], fields['location'], fields['event_date'], timestamp()))
            self.audit(db, actor, 'report.created', report_id)
        return self.get_report(report_id)

    def get_report(self, report_id):
        with self.connection() as db:
            row = db.execute('''SELECT id,kind,title,description,category,location,
                    event_date,status,created_at FROM reports WHERE id=?''', (report_id,)).fetchone()
        if row is None:
            raise DomainError('Reporte no encontrado', 404)
        return dict(row)

    def list_reports(self, kind=None, category=None):
        if kind is not None and kind not in ('lost', 'found'):
            raise DomainError('kind debe ser lost o found')
        query = '''SELECT id,kind,title,description,category,location,event_date,status,created_at
                   FROM reports WHERE 1=1'''
        params = []
        for field, value in [('kind', kind), ('category', category)]:
            if value:
                query += f' AND {field}=?'
                params.append(value)
        with self.connection() as db:
            return [dict(row) for row in db.execute(query+' ORDER BY created_at DESC LIMIT 100', params)]

    def create_claim(self, actor, report_id, data):
        evidence = required(data, 'evidence', 4000)
        claim_id = uuid4().hex
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            report = db.execute('SELECT * FROM reports WHERE id=?', (report_id,)).fetchone()
            if report is None:
                raise DomainError('Reporte no encontrado', 404)
            if report['kind'] != 'found' or report['status'] != 'open':
                raise DomainError('Solo se pueden reclamar objetos encontrados abiertos', 409)
            if report['reporter_id'] == actor['id']:
                raise DomainError('No puedes reclamar el objeto que tú mismo reportaste encontrado', 409)
            try:
                db.execute('''INSERT INTO claims
                    (id,report_id,claimant_id,evidence,created_at) VALUES(?,?,?,?,?)''',
                    (claim_id, report_id, actor['id'], evidence, timestamp()))
            except sqlite3.IntegrityError:
                raise DomainError('Ya tienes una reclamación activa para este objeto', 409)
            self.audit(db, actor, 'claim.created', claim_id)
        return self.get_claim(actor, claim_id)

    def list_claims(self, actor):
        query = """SELECT c.*,r.title AS report_title,r.location AS report_location
                   FROM claims c JOIN reports r ON r.id=c.report_id"""
        params = []
        if actor.get('role') != 'custodian':
            query += ' WHERE c.claimant_id=?'
            params.append(actor['id'])
        with self.connection() as db:
            return [dict(row) for row in db.execute(query+' ORDER BY c.created_at DESC LIMIT 100', params)]

    def get_claim(self, actor, claim_id):
        with self.connection() as db:
            row = db.execute('SELECT * FROM claims WHERE id=?', (claim_id,)).fetchone()
        if row is None:
            raise DomainError('Reclamación no encontrada', 404)
        if actor.get('role') != 'custodian' and row['claimant_id'] != actor['id']:
            raise DomainError('No tienes acceso a esta reclamación', 403)
        return dict(row)

    def review_claim(self, actor, claim_id, decision):
        self.custodian(actor)
        if decision not in ('approved', 'rejected'):
            raise DomainError('decision debe ser approved o rejected')
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            claim = db.execute('SELECT * FROM claims WHERE id=?', (claim_id,)).fetchone()
            if claim is None:
                raise DomainError('Reclamación no encontrada', 404)
            report = db.execute('SELECT status FROM reports WHERE id=?', (claim['report_id'],)).fetchone()
            if claim['status'] != 'pending' or report['status'] != 'open':
                raise DomainError('La reclamación ya fue revisada o el objeto fue devuelto', 409)
            if claim['claimant_id'] == actor['id']:
                raise DomainError('No puedes revisar tu propia reclamación', 403)
            try:
                db.execute('UPDATE claims SET status=?,reviewed_by=? WHERE id=?',
                           (decision, actor['id'], claim_id))
            except sqlite3.IntegrityError:
                raise DomainError('Este objeto ya tiene una reclamación aprobada', 409)
            self.audit(db, actor, 'claim.'+decision, claim_id)
        return self.get_claim(actor, claim_id)

    def return_object(self, actor, claim_id):
        self.custodian(actor)
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            claim = db.execute('SELECT * FROM claims WHERE id=?', (claim_id,)).fetchone()
            if claim is None:
                raise DomainError('Reclamación no encontrada', 404)
            if claim['status'] != 'approved':
                raise DomainError('La devolución requiere una reclamación aprobada', 409)
            if claim['claimant_id'] == actor['id']:
                raise DomainError('No puedes autorizar tu propia devolución', 403)
            pending_claims = db.execute(
                "SELECT id FROM claims WHERE report_id=? AND status='pending' ORDER BY id",
                (claim['report_id'],)).fetchall()
            db.execute("UPDATE claims SET status='returned' WHERE id=?", (claim_id,))
            db.execute("UPDATE reports SET status='returned' WHERE id=?", (claim['report_id'],))
            db.execute("UPDATE claims SET status='rejected',reviewed_by=? WHERE report_id=? AND status='pending'",
                       (actor['id'], claim['report_id']))
            for pending_claim in pending_claims:
                self.audit(db, actor, 'claim.rejected_on_return', pending_claim['id'])
            self.audit(db, actor, 'object.returned', claim_id)
        return self.get_claim(actor, claim_id)
