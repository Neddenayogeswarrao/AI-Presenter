import os
import sys
import io
from pathlib import Path

BASE = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, BASE)

from app import app

# Create a simple test file
upload_file = Path(BASE) / 'tmp_test_document.txt'
with upload_file.open('w', encoding='utf-8') as f:
    f.write('This is a short educational document about machine learning. It should produce a script, storyboard, and narration.')

client = app.test_client()
with open(upload_file, 'rb') as f:
    data = {
        'file': (f, upload_file.name)
    }
    response = client.post('/upload', data=data, content_type='multipart/form-data')

print('status:', response.status_code)
print('content-type:', response.headers.get('content-type'))
text = response.get_data(as_text=True)
print('response size:', len(text))
print(text[:2000])

# cleanup
# upload_file.unlink()
