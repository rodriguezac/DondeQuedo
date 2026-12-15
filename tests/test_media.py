import io
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from campus_recupera.media import MediaStore, MAX_UPLOAD_BYTES
from campus_recupera.service import DomainError, Service

OWNER = {'id':'owner','role':'member'}
OTHER = {'id':'other','role':'member'}
STAFF = {'id':'staff','role':'custodian'}


def image_bytes(format='PNG',size=(25,20),exif=None):
    stream=io.BytesIO()
    image=Image.new('RGB',size,'red')
    options={'exif':exif} if exif is not None else {}
    image.save(stream,format=format,**options)
    return stream.getvalue()


class MediaTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.service=Service(Path(self.tmp.name)/'media.sqlite3')
        self.folder=Path(self.tmp.name)/'photos'
        self.media=MediaStore(self.service,self.folder)
        self.report=self.service.create_report(OWNER,{'kind':'found','title':'Botella','description':'Botella roja',
            'category':'Botellas','location':'Biblioteca','event_date':'2026-01-01'})

    def tearDown(self):
        self.tmp.cleanup()

    def upload(self,actor=OWNER,raw=None,mime='image/png'):
        return self.media.upload(actor,self.report['id'],image_bytes() if raw is None else raw,mime)

    def assert_status(self,status,operation):
        with self.assertRaises(DomainError) as error:
            operation()
        self.assertEqual(error.exception.status,status)

    def test_supported_formats_reencode_to_jpeg_with_opaque_private_storage(self):
        for format,mime in [('PNG','image/png'),('JPEG','image/jpeg'),('WEBP','image/webp')]:
            with self.subTest(format=format):
                photo=self.upload(raw=image_bytes(format),mime=mime)
                self.assertEqual(photo['mime_type'],'image/jpeg')
                self.assertEqual((photo['width'],photo['height']),(25,20))
                self.assertEqual(photo['url'],'/api/photos/'+photo['id'])
                self.assertNotIn('storage_name',photo)
                self.assertNotIn(str(self.folder),str(photo))
                raw,served_type=self.media.read(OTHER,photo['id'])
                self.assertEqual(served_type,'image/jpeg')
                with Image.open(io.BytesIO(raw)) as decoded:
                    self.assertEqual(decoded.format,'JPEG')
                stored=self.folder/(photo['id']+'.jpg')
                self.assertEqual(stored.stat().st_mode & 0o777,0o600)
        self.assertEqual(len(self.media.list_for_report(STAFF,self.report['id'])),3)

    def test_anonymous_and_foreign_uploads_rejected_but_members_can_read_report_photos(self):
        for actor in [None,{}, {'id':'x','role':'anonymous'}]:
            with self.subTest(actor=actor):
                self.assert_status(401,lambda:self.upload(actor))
                self.assert_status(401,lambda:self.media.list_for_report(actor,self.report['id']))
                self.assert_status(401,lambda:self.media.read(actor,'0'*32))
        self.assert_status(403,lambda:self.upload(OTHER))
        photo=self.upload(STAFF)
        self.assertEqual(self.media.list_for_report(OTHER,self.report['id'])[0]['id'],photo['id'])
        self.assertTrue(self.media.read(OTHER,photo['id'])[0])

    def test_uploads_to_closed_or_missing_report_rejected(self):
        with self.service.connection() as db:
            db.execute("UPDATE reports SET status='returned' WHERE id=?",(self.report['id'],))
        for actor in [OWNER,STAFF]:
            self.assert_status(409,lambda:self.upload(actor))
        self.assert_status(404,lambda:self.media.upload(OWNER,'missing',image_bytes(),'image/png'))
        self.assert_status(404,lambda:self.media.list_for_report(OWNER,'missing'))

    def test_mime_mismatch_non_images_truncation_and_oversize_rejected_without_files(self):
        for raw,mime,status in [(b'<svg>not-a-photo</svg>','image/svg+xml',415),
                                (image_bytes(),'image/jpeg',415),(b'not an image','image/png',400),
                                (image_bytes()[:30],'image/png',400),(b'','image/png',400),
                                (b'x'*(MAX_UPLOAD_BYTES+1),'image/png',413)]:
            with self.subTest(mime=mime,status=status):
                self.assert_status(status,lambda:self.upload(raw=raw,mime=mime))
        self.assertEqual(list(self.folder.iterdir()),[])
        self.assertEqual(self.media.list_for_report(OWNER,self.report['id']),[])

    def test_pixel_limit_and_pillow_bomb_warning_rejected(self):
        large=image_bytes(size=(4001,4000))
        self.assert_status(413,lambda:self.upload(raw=large))
        with patch.object(Image,'MAX_IMAGE_PIXELS',100):
            self.assert_status(413,lambda:self.upload(raw=image_bytes(size=(11,10))))
            self.assert_status(413,lambda:self.upload(raw=image_bytes(size=(21,10))))
        self.assertEqual(list(self.folder.iterdir()),[])

    def test_reencoding_strips_exif_and_applies_orientation(self):
        exif=Image.Exif()
        exif[270]='PRIVATE-LOCATION-METADATA'
        exif[274]=6
        photo=self.upload(raw=image_bytes('JPEG',size=(40,20),exif=exif),mime='image/jpeg')
        self.assertEqual((photo['width'],photo['height']),(20,40))
        raw,_=self.media.read(OWNER,photo['id'])
        self.assertNotIn(b'PRIVATE-LOCATION-METADATA',raw)
        with Image.open(io.BytesIO(raw)) as cleaned:
            self.assertEqual(dict(cleaned.getexif()),{})
            self.assertNotIn('icc_profile',cleaned.info)

    def test_five_photo_limit_is_transactional_under_concurrent_uploads(self):
        for _ in range(4):self.upload()
        def attempt(_):
            try:
                return self.upload()['id']
            except DomainError as error:
                return error.status
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(attempt,range(2)))
        self.assertEqual(results.count(409),1)
        self.assertEqual(len(self.media.list_for_report(OWNER,self.report['id'])),5)
        self.assertEqual(len(list(self.folder.iterdir())),5)

    def test_failed_database_insert_cleans_reencoded_file_and_metadata(self):
        with self.service.connection() as db:
            db.executescript("""CREATE TRIGGER fail_photo BEFORE INSERT ON photos
                BEGIN SELECT RAISE(ABORT,'simulated storage database failure'); END;""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.upload()
        self.assertEqual(list(self.folder.iterdir()),[])
        self.assertEqual(self.media.list_for_report(OWNER,self.report['id']),[])

    def test_path_traversal_and_tampered_storage_reference_cannot_read_outside(self):
        for value in ['../secret','0'*32+'/secret','missing']:
            self.assert_status(404,lambda:self.media.read(OWNER,value))
        photo=self.upload()
        secret=Path(self.tmp.name)/'secret'
        secret.write_bytes(b'PRIVATE')
        with self.service.connection() as db:
            db.execute('UPDATE photos SET storage_name=? WHERE id=?',('../secret',photo['id']))
        self.assert_status(404,lambda:self.media.read(OWNER,photo['id']))
        with self.service.connection() as db:
            db.execute('UPDATE photos SET storage_name=? WHERE id=?',(photo['id']+'.jpg',photo['id']))
        stored=self.folder/(photo['id']+'.jpg')
        stored.unlink()
        stored.symlink_to(secret)
        self.assert_status(404,lambda:self.media.read(OWNER,photo['id']))

    def test_web_directory_cannot_be_used_for_private_storage(self):
        import campus_recupera.media as module
        folder=Path(module.__file__).parent/'web'/'photos-should-not-exist'
        with self.assertRaises(ValueError):
            MediaStore(self.service,folder)

    def test_delete_photo_removes_file_metadata_and_enforces_permissions(self):
        photo1=self.upload(OWNER)
        photo2=self.upload(OWNER)
        self.assert_status(401,lambda:self.media.delete(None,self.report['id'],photo1['id']))
        self.assert_status(403,lambda:self.media.delete(OTHER,self.report['id'],photo1['id']))
        self.assert_status(404,lambda:self.media.delete(OWNER,self.report['id'],'bad-id'))
        result=self.media.delete(OWNER,self.report['id'],photo1['id'])
        self.assertTrue(result['ok'])
        self.assertFalse((self.folder/(photo1['id']+'.jpg')).exists())
        self.assert_status(404,lambda:self.media.read(OWNER,photo1['id']))
        self.assertEqual([p['id'] for p in self.media.list_for_report(OWNER,self.report['id'])],[photo2['id']])
        with self.service.connection() as db:
            actions=[r['action'] for r in db.execute('SELECT action FROM audit WHERE entity_id=?',(photo1['id'],))]
            self.assertEqual(actions,['photo.deleted'])
            db.execute("UPDATE reports SET status='returned' WHERE id=?",(self.report['id'],))
        self.assert_status(409,lambda:self.media.delete(OWNER,self.report['id'],photo2['id']))
        self.assert_status(409,lambda:self.media.delete(STAFF,self.report['id'],photo2['id']))

    def test_delete_photo_delegates_to_object_store_when_configured(self):
        deleted=[]
        class FakeStore:
            def __init__(self):self.data={}
            def put(self,name,content):self.data[name]=content
            def get(self,name):return self.data[name]
            def delete(self,name):deleted.append(name);self.data.pop(name,None)
        store=FakeStore()
        cloud_media=MediaStore(self.service,Path(self.tmp.name)/'cloud-fallback',object_store=store)
        photo=cloud_media.upload(OWNER,self.report['id'],image_bytes(),'image/png')
        cloud_media.delete(STAFF,self.report['id'],photo['id'])
        self.assertEqual(deleted,[photo['id']+'.jpg'])
        self.assertEqual(cloud_media.list_for_report(OWNER,self.report['id']),[])
