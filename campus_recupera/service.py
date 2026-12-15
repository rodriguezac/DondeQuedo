import re
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo
from statistics import median

from .notifications import NotificationStore
from .database import PostgresConnection, connection as database_connection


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


def optional_text(value, key, limit=600):
    if value is None:
        return None
    if not isinstance(value, str):
        raise DomainError(f'{key}: texto opcional de hasta {limit} caracteres')
    cleaned = value.replace('\r\n', '\n').replace('\r', '\n').strip()
    if not cleaned:
        return None
    if len(cleaned) > limit or any(ord(ch) < 32 and ch not in ('\n', '\t') or ord(ch) == 127 for ch in cleaned):
        raise DomainError(f'{key}: texto opcional de hasta {limit} caracteres')
    return cleaned


class Service:
    def __init__(self, database):
        self.database = str(database)
        with database_connection(self.database, initialize=True) as db:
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
                    reviewed_by TEXT, pickup_instructions TEXT, created_at TEXT NOT NULL
                );
                CREATE UNIQUE INDEX IF NOT EXISTS one_accepted_claim
                    ON claims(report_id) WHERE status IN ('approved','returned');
                CREATE UNIQUE INDEX IF NOT EXISTS one_active_claim_per_person
                    ON claims(report_id,claimant_id) WHERE status IN ('pending','approved','returned');
                CREATE TABLE IF NOT EXISTS audit (
                    id INTEGER PRIMARY KEY, actor_id TEXT NOT NULL,
                    action TEXT NOT NULL, entity_id TEXT NOT NULL, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS report_links (
                    id TEXT PRIMARY KEY,
                    lost_report_id TEXT NOT NULL UNIQUE REFERENCES reports(id),
                    found_report_id TEXT NOT NULL UNIQUE REFERENCES reports(id),
                    claim_id TEXT NOT NULL UNIQUE REFERENCES claims(id),
                    status TEXT NOT NULL DEFAULT 'linked' CHECK(status IN ('linked','returned')),
                    linked_by TEXT NOT NULL, created_at TEXT NOT NULL, returned_at TEXT
                );
            ''')
            if isinstance(db, PostgresConnection):
                db.execute('ALTER TABLE claims ADD COLUMN IF NOT EXISTS pickup_instructions TEXT')
            elif 'pickup_instructions' not in [row['name'] for row in db.execute('PRAGMA table_info(claims)')]:
                db.execute('ALTER TABLE claims ADD COLUMN pickup_instructions TEXT')
            db.execute('CREATE INDEX IF NOT EXISTS reports_page_order ON reports(created_at DESC,id DESC)')
            db.execute('CREATE INDEX IF NOT EXISTS reports_owner_page ON reports(reporter_id,created_at DESC,id DESC)')
            NotificationStore.initialize(db)

    @contextmanager
    def connection(self):
        with database_connection(self.database) as db:
            yield db

    @staticmethod
    def audit(db, actor, action, entity_id):
        db.execute('INSERT INTO audit(actor_id,action,entity_id,created_at) VALUES(?,?,?,?)',
                   (actor['id'], action, entity_id, timestamp()))

    @staticmethod
    def custodian(actor):
        if actor.get('role') != 'custodian':
            raise DomainError('Solo el personal responsable puede realizar esta acción', 403)

    @staticmethod
    def _validate_report(data):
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
        return kind, fields

    def create_report(self, actor, data):
        kind, fields = self._validate_report(data)
        report_id = uuid4().hex
        with self.connection() as db:
            db.execute('''INSERT INTO reports
                (id,reporter_id,kind,title,description,category,location,event_date,created_at)
                VALUES(?,?,?,?,?,?,?,?,?)''',
                (report_id, actor['id'], kind, fields['title'], fields['description'],
                 fields['category'], fields['location'], fields['event_date'], timestamp()))
            self.audit(db, actor, 'report.created', report_id)
        return self.get_report(report_id)

    def update_report(self, actor, report_id, data):
        if not isinstance(data, dict):
            raise DomainError('Se requiere un objeto JSON')
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT * FROM reports WHERE id=?', (report_id,)).fetchone()
            if row is None:
                raise DomainError('Reporte no encontrado', 404)
            if actor.get('role') != 'custodian' and row['reporter_id'] != actor.get('id'):
                raise DomainError('Solo quien reportó el objeto o el personal responsable puede editar este reporte', 403)
            if row['status'] != 'open':
                raise DomainError('Solo se pueden editar reportes abiertos', 409)
            merged = {
                'kind': data.get('kind', row['kind']),
                'title': data.get('title', row['title']),
                'description': data.get('description', row['description']),
                'category': data.get('category', row['category']),
                'location': data.get('location', row['location']),
                'event_date': data.get('event_date', row['event_date']),
            }
            kind, fields = self._validate_report(merged)
            if kind != row['kind']:
                has_claim = db.execute('SELECT 1 FROM claims WHERE report_id=? LIMIT 1', (report_id,)).fetchone()
                has_link = db.execute(
                    'SELECT 1 FROM report_links WHERE lost_report_id=? OR found_report_id=? LIMIT 1',
                    (report_id, report_id),
                ).fetchone()
                if has_claim or has_link:
                    raise DomainError('No puedes cambiar el tipo de un reporte que ya tiene reclamaciones o vínculos', 409)
            db.execute('''UPDATE reports
                SET kind=?,title=?,description=?,category=?,location=?,event_date=?
                WHERE id=?''',
                (kind, fields['title'], fields['description'], fields['category'],
                 fields['location'], fields['event_date'], report_id))
            self.audit(db, actor, 'report.updated', report_id)
        return self.get_report(report_id)

    def get_report(self, report_id):
        with self.connection() as db:
            row = db.execute('''SELECT id,kind,title,description,category,location,
                    event_date,status,created_at FROM reports WHERE id=?''', (report_id,)).fetchone()
        if row is None:
            raise DomainError('Reporte no encontrado', 404)
        return dict(row)

    def list_reports(self, kind=None, category=None, **options):
        """Compatibility helper; web clients consume reports_page metadata."""
        return self.reports_page(kind=kind, category=category or '', **options)['items']

    def reports_page(self, *, page=1, page_size=100, snapshot=None, kind=None,
                     category='', q='', location='', status=None, reporter_id=None):
        from .pagination import (page_options, page_metadata, search_value,
                                 normalize_text, normalize_location, contains_pattern, normalized_sql)
        page, page_size, snapshot = page_options(page, page_size, snapshot)
        if kind is not None and kind not in ('lost', 'found'):
            raise DomainError('kind debe ser lost o found')
        if status is not None and status not in ('open', 'returned'):
            raise DomainError('status debe ser open o returned')
        category = search_value(category, 'category', 80)
        q = search_value(q, 'q', 200)
        location = search_value(location, 'location', 200)
        where, params = ['created_at<=?'], [snapshot]
        for field, value in [('kind', kind), ('category', category), ('status', status), ('reporter_id', reporter_id)]:
            if value:
                where.append(f'{field}=?')
                params.append(value)
        with self.connection() as db:
            if q:
                where.append(normalized_sql(db, "title || ' ' || description || ' ' || location") + " LIKE ? ESCAPE '!' ")
                params.append(contains_pattern(normalize_text(q)))
            if location:
                where.append(normalized_sql(db, 'location', location=True) + " LIKE ? ESCAPE '!' ")
                params.append(contains_pattern(normalize_location(location)))
            condition = ' AND '.join(where)
            total = db.execute('SELECT count(*) FROM reports WHERE '+condition, params).fetchone()[0]
            result = page_metadata(page, page_size, total, snapshot)
            rows = db.execute('SELECT id,kind,title,description,category,location,event_date,status,created_at '
                'FROM reports WHERE '+condition+' ORDER BY created_at DESC,id DESC LIMIT ? OFFSET ?',
                [*params, page_size, (result['page']-1)*page_size]).fetchall()
            summary = db.execute("""SELECT
                coalesce(sum(CASE WHEN status='open' THEN 1 ELSE 0 END),0),
                coalesce(sum(CASE WHEN status='open' AND kind='found' THEN 1 ELSE 0 END),0),
                coalesce(sum(CASE WHEN status='returned' AND kind='found' THEN 1 ELSE 0 END),0)
                FROM reports WHERE created_at<=?""", (snapshot,)).fetchone()
        return {**result, 'items': [dict(row) for row in rows],
                'summary': dict(zip(('open', 'found', 'returned'), summary))}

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
            self._notify_staff_pending(db, claim_id)
        return self.get_claim(actor, claim_id)

    def list_claims(self, actor):
        staff = actor.get('role') == 'custodian'
        with self.connection() as db:
            include_claimant = staff and NotificationStore._has_users(db)
            extra_cols = ',u.name AS claimant_name,u.email AS claimant_email' if include_claimant else ''
            extra_join = ' LEFT JOIN users u ON u.id=c.claimant_id' if include_claimant else ''
            query = f"""SELECT c.*,r.title AS report_title,r.location AS report_location,
                              r.description AS report_description,r.category AS report_category,
                              r.event_date AS report_event_date,r.status AS report_status,
                              l.lost_report_id AS linked_lost_report_id,l.status AS link_status,
                              lp.title AS linked_lost_report_title{extra_cols}
                       FROM claims c JOIN reports r ON r.id=c.report_id
                       LEFT JOIN report_links l ON l.claim_id=c.id
                       LEFT JOIN reports lp ON lp.id=l.lost_report_id{extra_join}"""
            params = []
            if not staff:
                query += ' WHERE c.claimant_id=?'
                params.append(actor['id'])
            return [dict(row) for row in db.execute(query+' ORDER BY c.created_at DESC LIMIT 100', params)]

    def get_claim(self, actor, claim_id):
        staff = actor.get('role') == 'custodian'
        with self.connection() as db:
            include_claimant = staff and NotificationStore._has_users(db)
            extra_cols = ',u.name AS claimant_name,u.email AS claimant_email' if include_claimant else ''
            extra_join = ' LEFT JOIN users u ON u.id=c.claimant_id' if include_claimant else ''
            row = db.execute(f'''SELECT c.*,r.title AS report_title,r.location AS report_location,
                    r.description AS report_description,r.category AS report_category,
                    r.event_date AS report_event_date,r.status AS report_status,
                    l.lost_report_id AS linked_lost_report_id,l.status AS link_status,
                    lp.title AS linked_lost_report_title{extra_cols}
                FROM claims c JOIN reports r ON r.id=c.report_id
                LEFT JOIN report_links l ON l.claim_id=c.id
                LEFT JOIN reports lp ON lp.id=l.lost_report_id{extra_join} WHERE c.id=?''', (claim_id,)).fetchone()
        if row is None:
            raise DomainError('Reclamación no encontrada', 404)
        if not staff and row['claimant_id'] != actor['id']:
            raise DomainError('No tienes acceso a esta reclamación', 403)
        return dict(row)

    def review_claim(self, actor, claim_id, decision, pickup_instructions=None):
        self.custodian(actor)
        if decision not in ('approved', 'rejected'):
            raise DomainError('decision debe ser approved o rejected')
        instructions = optional_text(pickup_instructions, 'pickup_instructions', 600) if decision == 'approved' else None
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
                db.execute('UPDATE claims SET status=?,reviewed_by=?,pickup_instructions=? WHERE id=?',
                           (decision, actor['id'], instructions, claim_id))
            except sqlite3.IntegrityError:
                raise DomainError('Este objeto ya tiene una reclamación aprobada', 409)
            self.audit(db, actor, 'claim.'+decision, claim_id)
            self._notify_claimant(db, claim, decision, has_instructions=bool(instructions))
        return self.get_claim(actor, claim_id)

    @staticmethod
    def _staff_context(db, actor):
        """Comprobar también el rol persistido cuando la aplicación tiene cuentas."""
        Service.custodian(actor)
        if NotificationStore._has_users(db):
            user = db.execute('SELECT role FROM users WHERE id=?', (actor.get('id'),)).fetchone()
            if user is None or user['role'] != 'custodian':
                raise DomainError('Solo el personal responsable puede realizar esta acción', 403)

    @staticmethod
    def _notify_staff_pending(db, claim_id):
        if not NotificationStore._has_users(db):
            return
        for user in db.execute("SELECT id FROM users WHERE role='custodian'").fetchall():
            NotificationStore.insert_into(db,user['id'],event_key='claim:'+claim_id+':pending',
                type='claim.pending',title='Nueva reclamación para revisar',
                message='Se recibió una solicitud. Revisa los detalles en el panel del responsable.',
                target_path='/app?view=claims&claim='+claim_id)

    @staticmethod
    def _notify_claimant(db, claim, status, *, has_instructions=False):
        approved_msg = (
            'Tu solicitud fue aprobada. Consulta las instrucciones de retiro y tu código de caso en Mis reclamaciones.'
            if has_instructions
            else 'Tu solicitud fue aprobada. Coordina la entrega con el personal responsable.'
        )
        messages = {
            'approved': ('Reclamación aprobada', approved_msg),
            'rejected': ('Reclamación no aprobada','La revisión de tu solicitud terminó sin aprobación. Consulta su estado en reclamaciones.'),
            'returned': ('Devolución registrada','El personal responsable registró la entrega del objeto de tu reclamación.'),
            'rejected_on_return': ('Reclamación cerrada','El objeto fue devuelto tras verificar otra reclamación. Tu solicitud quedó cerrada.')
        }
        title,message = messages[status]
        NotificationStore.insert_into(db,claim['claimant_id'],
            event_key='claim:'+claim['id']+':'+status,type='claim.'+status,title=title,message=message,
            target_path='/app?view=claims&claim='+claim['id'])

    def recovery_candidates(self, actor, claim_id):
        with self.connection() as db:
            self._staff_context(db, actor)
            claim = db.execute('SELECT * FROM claims WHERE id=?',(claim_id,)).fetchone()
            if claim is None:
                raise DomainError('Reclamación no encontrada',404)
            found = db.execute('SELECT * FROM reports WHERE id=?',(claim['report_id'],)).fetchone()
            if claim['status'] not in ('pending', 'approved') or found['status'] != 'open' or found['kind'] != 'found':
                raise DomainError('La vinculación requiere un hallazgo abierto con reclamación pendiente o aprobada',409)
            rows = db.execute("""SELECT id FROM reports WHERE kind='lost' AND status='open'
                AND reporter_id=? AND id NOT IN (SELECT lost_report_id FROM report_links)
                ORDER BY created_at DESC,id LIMIT 100""", (claim['claimant_id'],)).fetchall()
        return [self.get_report(row['id']) for row in rows]

    def link_reports(self, actor, lost_id, found_id):
        with self.connection() as db:
            self._staff_context(db, actor)
            if any(not isinstance(value,str) or not re.fullmatch(r'[0-9a-f]{32}',value)
                   for value in (lost_id,found_id)):
                raise DomainError('Identificador de reporte inválido')
            db.execute('BEGIN IMMEDIATE')
            lost = db.execute('SELECT * FROM reports WHERE id=?',(lost_id,)).fetchone()
            found = db.execute('SELECT * FROM reports WHERE id=?',(found_id,)).fetchone()
            if lost is None or found is None:
                raise DomainError('Reporte no encontrado',404)
            if lost['kind'] != 'lost' or found['kind'] != 'found':
                raise DomainError('Debes vincular un reporte de pérdida con uno de hallazgo')
            if lost['status'] != 'open' or found['status'] != 'open':
                raise DomainError('Ambos reportes deben estar abiertos',409)
            claim = db.execute("SELECT * FROM claims WHERE report_id=? AND status='approved'",(found_id,)).fetchone()
            if claim is None:
                raise DomainError('Primero debe aprobarse una reclamación del hallazgo',409)
            if claim['claimant_id'] != lost['reporter_id']:
                raise DomainError('La pérdida no pertenece a quien tiene la reclamación aprobada',409)
            link_id = uuid4().hex
            try:
                db.execute("""INSERT INTO report_links
                    (id,lost_report_id,found_report_id,claim_id,linked_by,created_at)
                    VALUES(?,?,?,?,?,?)""",(link_id,lost_id,found_id,claim['id'],actor['id'],timestamp()))
            except sqlite3.IntegrityError:
                raise DomainError('Uno de los reportes ya tiene un vínculo de devolución',409)
            self.audit(db,actor,'reports.linked',link_id)
            result = dict(db.execute('SELECT * FROM report_links WHERE id=?',(link_id,)).fetchone())
        return result

    def metrics(self, actor):
        with self.connection() as db:
            self._staff_context(db, actor)
            counts = {(row['kind'],row['status']):row['total'] for row in db.execute(
                'SELECT kind,status,count(*) AS total FROM reports GROUP BY kind,status')}
            lost_total = sum(value for (kind,_),value in counts.items() if kind=='lost')
            found_total = sum(value for (kind,_),value in counts.items() if kind=='found')
            returned_lost = counts.get(('lost','returned'),0)
            returned_found = counts.get(('found','returned'),0)
            recovered = db.execute("""SELECT l.returned_at,r.created_at FROM report_links l
                JOIN reports r ON r.id=l.lost_report_id
                WHERE l.status='returned' AND l.returned_at IS NOT NULL""").fetchall()
            linked_open = db.execute("SELECT count(*) FROM report_links WHERE status='linked'").fetchone()[0]
        elapsed = []
        for row in recovered:
            try:
                hours = (datetime.fromisoformat(row['returned_at'])-datetime.fromisoformat(row['created_at'])).total_seconds()/3600
            except (TypeError,ValueError):
                continue
            if hours >= 0:
                elapsed.append(hours)
        return {'lost_reports':lost_total,'found_reports':found_total,
                'returned_lost_reports':returned_lost,'returned_found_reports':returned_found,
                'paired_returns':len(recovered),'unpaired_returns':returned_found-len(recovered),
                'linked_open':linked_open,
                'recovery_rate':round(returned_lost/lost_total*100,2) if lost_total else None,
                'median_recovery_hours':round(median(elapsed),2) if elapsed else None}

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
            found = db.execute('SELECT * FROM reports WHERE id=?',(claim['report_id'],)).fetchone()
            if found is None or found['kind'] != 'found' or found['status'] != 'open':
                raise DomainError('El reporte de hallazgo no está abierto',409)
            link = db.execute('SELECT * FROM report_links WHERE found_report_id=?',(found['id'],)).fetchone()
            lost = None
            if link is not None:
                lost = db.execute('SELECT * FROM reports WHERE id=?',(link['lost_report_id'],)).fetchone()
                if (link['claim_id'] != claim_id or link['status'] != 'linked' or lost is None
                        or lost['kind'] != 'lost' or lost['status'] != 'open'
                        or lost['reporter_id'] != claim['claimant_id']):
                    raise DomainError('El vínculo no permite cerrar estos reportes',409)
            pending_claims = db.execute(
                "SELECT id,claimant_id FROM claims WHERE report_id=? AND status='pending' ORDER BY id",
                (claim['report_id'],)).fetchall()
            db.execute("UPDATE claims SET status='returned' WHERE id=?", (claim_id,))
            db.execute("UPDATE reports SET status='returned' WHERE id=?", (claim['report_id'],))
            if link is not None:
                db.execute("UPDATE reports SET status='returned' WHERE id=?",(lost['id'],))
                db.execute("UPDATE report_links SET status='returned',returned_at=? WHERE id=?",(timestamp(),link['id']))
                self.audit(db,actor,'recovery.paired_returned',link['id'])
            db.execute("UPDATE claims SET status='rejected',reviewed_by=? WHERE report_id=? AND status='pending'",
                       (actor['id'], claim['report_id']))
            for pending_claim in pending_claims:
                self.audit(db, actor, 'claim.rejected_on_return', pending_claim['id'])
                self._notify_claimant(db,pending_claim,'rejected_on_return')
            self.audit(db, actor, 'object.returned', claim_id)
            self._notify_claimant(db,claim,'returned')
        return self.get_claim(actor, claim_id)
