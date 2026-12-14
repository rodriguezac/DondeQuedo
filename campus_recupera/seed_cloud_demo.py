"""Seed only the bundled fictitious Gemini examples, without sending email."""
import os
import secrets
from pathlib import Path
from .auth import AuthStore
from .cloud_storage import SupabasePhotos
from .demo_catalog import catalog, demo_image, allowed_report
from .media import MediaStore
from .service import Service, timestamp


def main():
    service=Service(os.environ['DQ_DATABASE_URL'])
    auth=AuthStore(service)
    store=SupabasePhotos(os.environ['DQ_SUPABASE_URL'],os.environ['DQ_SUPABASE_SERVICE_ROLE_KEY'])
    media=MediaStore(service,Path('var/demo-scratch'),object_store=store)
    access=Path('var/cloud-demo-access.txt')
    access.parent.mkdir(exist_ok=True)
    for rid,item in catalog().items():
        if item.get('purpose')=='evaluation':
            continue  # Evaluation examples stay in isolated temporary databases.
        report=item['report'];email='demo.'+report['kind']+'@dondequedo.test'
        with service.connection() as db:
            user=db.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
        if user is None:
            password='Demo!'+secrets.token_urlsafe(24)+'7a'
            user=auth.register(dict(name='Demo ficticia · '+report['kind'],email=email,password=password))
            fd=os.open(access,os.O_WRONLY|os.O_CREAT|os.O_APPEND,0o600)
            with os.fdopen(fd,'a') as output:output.write(email+'\n'+password+'\n\n')
        user=dict(user)
        with service.connection() as db:
            existing=db.execute('SELECT * FROM reports WHERE id=?',(rid,)).fetchone()
            if existing is None:
                db.execute('INSERT INTO reports(id,reporter_id,kind,title,description,category,location,event_date,created_at) VALUES(?,?,?,?,?,?,?,?,?)',
                    (rid,user['id'],report['kind'],report['title'],report['description'],report['category'],report['location'],report['event_date'],timestamp()))
                service.audit(db,user,'demo.seeded',rid)
            elif not allowed_report(dict(existing)):
                raise ValueError('El ejemplo existente cambió; no se sobrescribe')
        if not media.list_for_report(user,rid):
            # Upload the same clean JPEG bytes; avoid a second lossy encoding pass.
            raw=demo_image(rid);photo_id=secrets.token_hex(16);name=photo_id+'.jpg'
            store.put(name,raw)
            try:
                with service.connection() as db:
                    db.execute('INSERT INTO photos(id,report_id,storage_name,width,height,mime_type,created_at,ai_consent) VALUES(?,?,?,?,?,?,?,1)',
                        (photo_id,rid,name,384,384,'image/jpeg',timestamp()))
                    service.audit(db,user,'demo.photo.seeded',photo_id)
            except Exception:
                store.delete(name)
                raise
    print('Dos reportes ficticios y sus imágenes preparados. Accesos solo en var/cloud-demo-access.txt.')


if __name__=='__main__':main()
