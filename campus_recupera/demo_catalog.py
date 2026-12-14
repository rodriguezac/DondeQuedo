"""Immutable synthetic examples allowed at the free Gemini boundary."""
import hashlib
from functools import lru_cache
from pathlib import Path

FIELDS = ('id','kind','title','description','category','location','event_date')

@lru_cache(maxsize=1)
def catalog():
    import json
    root=Path(__file__).resolve().parent/'demo_assets'
    manifest=json.loads((root/'catalog.json').read_text())
    return manifest


def allowed_report(report):
    expected=catalog().get(report.get('id'))
    return bool(expected and all(report.get(k)==expected['report'][k] for k in FIELDS))


def allowed_image(report_id, raw):
    expected=catalog().get(report_id)
    return bool(expected and hashlib.sha256(raw).hexdigest()==expected['jpeg_sha256'])


def demo_image(report_id):
    return (Path(__file__).resolve().parent/'demo_assets'/catalog()[report_id]['image']).read_bytes()
