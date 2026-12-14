import tempfile
import unittest
from pathlib import Path
from campus_recupera.service import Service, DomainError
from campus_recupera.auth import AuthStore
from campus_recupera.notifications import NotificationStore


def exercise_report_pages(test, service, owner, other):
    ids = [f'{i+1000:032x}' for i in range(207)]
    with service.connection() as db:
        for i, report_id in enumerate(ids):
            db.execute('''INSERT INTO reports
                (id,reporter_id,kind,title,description,category,location,event_date,status,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?)''', (report_id, owner['id'] if i%2 else other['id'],
                'lost' if i%2 else 'found', 'CÁMARA 100%_!' if i==0 else f'Objeto {i}',
                'Descripción de prueba', 'Paginación', 'Edificio 1', '2026-01-01',
                'open' if i<200 else 'returned', '2026-01-01T12:00:00+00:00'))
    first = service.reports_page(category='Paginación', page_size=9)
    test.assertEqual(first['total'],207)
    collected = []
    # Insert a newer report after taking the snapshot: it must not shift subsequent pages.
    service.create_report(owner,dict(kind='found',title='Recién registrado',description='Nuevo',
        category='Paginación',location='Campus',event_date='2026-01-01'))
    for page in range(1,first['total_pages']+1):
        result=service.reports_page(category='Paginación',page=page,page_size=9,snapshot=first['snapshot'])
        test.assertEqual(result['total'],207)
        collected.extend(r['id'] for r in result['items'])
        test.assertTrue(all('reporter_id' not in r for r in result['items']))
    test.assertEqual(collected,list(reversed(ids)))
    test.assertEqual(len(set(collected)),207)
    search=service.reports_page(q='camara 100%_!',category='Paginación',location='Edificio No. 1')
    test.assertEqual([r['id'] for r in search['items']],[ids[0]])
    test.assertEqual(service.reports_page(q='100X',category='Paginación')['total'],0)
    mine=service.reports_page(category='Paginación',reporter_id=owner['id'],snapshot=first['snapshot'])
    test.assertEqual(mine['total'],103)
    test.assertTrue(all(r['id'] in ids[1::2] for r in mine['items']))
    returned=service.reports_page(category='Paginación',status='returned',kind='found')
    test.assertEqual(returned['total'],4)
    last=service.reports_page(category='Paginación',page=999999,page_size=9)
    test.assertEqual(last['page'],last['total_pages'])
    test.assertTrue(last['items'])


def exercise_notice_pages(test, service, owner, other):
    store=NotificationStore(service)
    ids=[f'{i+2000:032x}' for i in range(207)]
    with service.connection() as db:
        for i,notice_id in enumerate(ids):
            db.execute('''INSERT INTO notifications
                (id,user_id,event_key,type,title,message,target_path,created_at)
                VALUES(?,?,?,?,?,?,?,?)''',(notice_id,owner['id'],f'page-{i}','test',f'Aviso {i}',
                'Ficticio','/app','2026-01-01T12:00:00+00:00'))
        store.insert_into(db,other['id'],event_key='other',type='test',title='Ajeno',message='Privado',target_path='/app')
    first=store.list(owner,page_size=6)
    test.assertEqual(first['total'],207)
    test.assertEqual(first['unread_count'],207)
    collected=[]
    for page in range(1,first['total_pages']+1):
        result=store.list(owner,page=page,page_size=6,snapshot=first['snapshot'])
        collected.extend(r['id'] for r in result['items'])
    test.assertEqual(collected,list(reversed(ids)))
    test.assertEqual(len(set(collected)),207)
    test.assertEqual(store.list(other)['total'],1)
    store.set_dismissed(owner,ids[0],dismissed=True)
    result=store.list(owner,page=999,page_size=6)
    test.assertEqual(result['total'],206)
    test.assertEqual(result['unread_count'],206)
    test.assertEqual(result['page'],result['total_pages'])
    test.assertNotIn(ids[0],[r['id'] for r in result['items']])
    store.set_dismissed(owner,ids[0],dismissed=False)
    test.assertEqual(store.list(owner)['total'],207)


class PaginationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.service=Service(Path(self.tmp.name)/'db')
        auth=AuthStore(self.service)
        self.owner=auth.register(dict(name='Uno',email='one@example.test',password='Cuenta prueba 2026!'))
        self.other=auth.register(dict(name='Dos',email='two@example.test',password='Cuenta prueba 2026!'))
    def tearDown(self):self.tmp.cleanup()
    def test_reports_beyond_100_with_snapshot_filters_search_and_ownership(self):
        exercise_report_pages(self,self.service,self.owner,self.other)
    def test_notices_beyond_100_remain_recipient_scoped_and_reversible(self):
        exercise_notice_pages(self,self.service,self.owner,self.other)
    def test_invalid_options_are_rejected(self):
        for options in [{'page':0},{'page':True},{'page':'1e2'},{'page_size':101},
                        {'snapshot':'not-a-date'},{'snapshot':'2026-01-01'},{'q':'x'*201},
                        {'kind':'other'},{'status':'approved'}]:
            with self.subTest(options=options),self.assertRaises(DomainError):self.service.reports_page(**options)
        with self.assertRaises(DomainError):NotificationStore(self.service).list(self.owner,page_size=0)
