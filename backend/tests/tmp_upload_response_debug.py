import os
import sys
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from app import app

upload_file = BASE / 'tmp_test_document.txt'
upload_file.write_text(
    'This is a short educational document about machine learning. It should produce a script, storyboard, and narration.',
    encoding='utf-8'
)

client = app.test_client()
with upload_file.open('rb') as f:
    data = {
        'file': (f, upload_file.name)
    }
    resp = client.post('/upload', data=data, content_type='multipart/form-data')

print('status', resp.status_code)
print('content_type', resp.content_type)
text = resp.get_data(as_text=True)
print('body_length', len(text))

try:
    js = resp.get_json(force=True)
    print('json_keys', list(js.keys()))
    print('message', js.get('message'))
    print('audio', js.get('audio'))
    print('video', js.get('video'))
    analysis = js.get('analysis')
    print('analysis_type', type(analysis).__name__)
    if isinstance(analysis, dict):
        print('analysis_keys', list(analysis.keys()))
    print('slides_count', len(js.get('slides', []) if js.get('slides') else []))
    print('script_length', len(js.get('script', '') or ''))
    print('response_preview', json.dumps(js, indent=2)[:2000])
except Exception as e:
    print('json_parse_error', type(e).__name__, e)
    print(text[:2000])
