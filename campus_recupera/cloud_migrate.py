"""One-time, explicit SQLite -> PostgreSQL/private Storage migration.

Dry-run by default. Does not copy sessions, tokens, limits, OAuth challenges or mail.
"""
import argparse
import os
from pathlib import Path
import sqlite3
import tempfile

from .auth import AuthStore
from .cloud_storage import SupabasePhotos
from .database import is_postgres, table_exists, connection as database_connection
from .matching import MatchingService
from .media import MediaStore
from .oauth import OAuthStore
from .service import Service

TABLES=('users','reports','claims','report_links','audit','photos','match_runs','matches',
        'notifications','match_alerts','oauth_identities')


def migrate(source_file, photos_dir, target_url=None, object_store=None, *, apply=False):
    source_file=Path(source_file).resolve();photos_dir=Path(photos_dir).resolve()
    if not source_file.is_file():
        raise ValueError('No se encontró la base local')
    # SQLite backup gives a consistent snapshot without modifying the original.
    with tempfile.TemporaryDirectory(prefix='dq-migration-') as folder:
        source=sqlite3.connect(source_file.as_uri()+'?mode=ro',uri=True)
        snapshot=sqlite3.connect(Path(folder)/'snapshot.sqlite3')
        source.backup(snapshot);source.close();snapshot.row_factory=sqlite3.Row
        try:
            counts={table:snapshot.execute('SELECT count(*) FROM '+table).fetchone()[0]
                    for table in TABLES if table_exists(snapshot,table)}
            if not apply:return counts
            if not is_postgres(target_url) or object_store is None:
                raise ValueError('Configura PostgreSQL y almacenamiento privado antes de aplicar')
            with database_connection(target_url,readonly=True) as db:
                if any(db.execute('SELECT count(*) FROM '+table).fetchone()[0] for table in TABLES if table_exists(db,table)):
                    raise ValueError('El destino contiene datos; no se altera su estado')
            target=Service(target_url);auth=AuthStore(target)
            media=MediaStore(target,Path(folder)/'photos',object_store=object_store)
            oauth=OAuthStore(auth,base_url='https://migration.invalid')
            matching=MatchingService(target,media)
            matching.close()  # Schema only: no inference, notifications or outgoing mail.
            uploaded=[]
            try:
                with target.connection() as db:
                    db.execute('BEGIN IMMEDIATE')
                    if any(db.execute('SELECT count(*) FROM '+table).fetchone()[0] for table in TABLES if table_exists(db,table)):
                        raise ValueError('El destino contiene datos; no se sobrescribe ni se mezcla')
                    if counts.get('photos'):
                        for photo in snapshot.execute('SELECT * FROM photos'):
                            name=photo['storage_name'];path=photos_dir/name
                            if path.is_symlink() or path.resolve().parent!=photos_dir or not path.is_file():
                                raise ValueError('Falta una fotografía local; migración cancelada')
                            # The target adapter validates immutable storage names and never upserts.
                            object_store.put(name,path.read_bytes());uploaded.append(name)
                    for table in TABLES:
                        if table not in counts:continue
                        target_columns=[row[0] for row in db.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='dondequedo' AND table_name=?",(table,))]
                        for row in snapshot.execute('SELECT * FROM '+table):
                            columns=[name for name in row.keys() if name in target_columns]
                            values=[row[name] for name in columns]
                            # Historical local photos have no consent for an external model.
                            if table=='photos' and 'ai_consent' not in columns:
                                columns.append('ai_consent');values.append(0)
                            db.execute('INSERT INTO '+table+'('+','.join(columns)+') VALUES('+','.join('?' for _ in columns)+')',values)
                    db.execute("SELECT setval(pg_get_serial_sequence('dondequedo.audit','id'),COALESCE((SELECT max(id) FROM audit),1),EXISTS(SELECT 1 FROM audit))")
                    for table,count in counts.items():
                        if db.execute('SELECT count(*) FROM '+table).fetchone()[0]!=count:
                            raise ValueError('La verificación de cantidades no coincide')
            except Exception:
                for name in uploaded:
                    try:object_store.delete(name)
                    except Exception:pass
                raise
            return counts
        finally:snapshot.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-db',default='var/app.sqlite3')
    parser.add_argument('--source-photos',default='var/private-photos')
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    store=None
    if args.apply:
        store=SupabasePhotos(os.environ.get('DQ_SUPABASE_URL',''),os.environ.get('DQ_SUPABASE_SERVICE_ROLE_KEY',''),
                            os.environ.get('DQ_SUPABASE_BUCKET','dondequedo-photos'))
    try:
        result=migrate(args.source_db,args.source_photos,os.environ.get('DQ_DATABASE_URL'),store,apply=args.apply)
    except Exception:
        parser.exit(1,'No se completó la migración. El origen no se modificó; revisa configuración y destino vacío.\n')
    print(('Migración verificada: ' if args.apply else 'Vista previa sin modificar datos: ')+str(result))


if __name__=='__main__':main()
