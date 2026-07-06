import os, requests
fp = r"c:\Users\Yogesh\OneDrive\cv\Documents\Desktop\Ai agent text to speech\backend\uploads\System design for Amazon.pdf"
print('file exists', os.path.exists(fp))
url = 'http://127.0.0.1:5000/upload'
with open(fp, 'rb') as f:
    r = requests.post(url, files={'file': f}, timeout=600)
print('status', r.status_code)
d = r.json()
print('keys', list(d.keys()))
print('audio', d.get('audio'))
print('video_audio', d.get('video_audio'))
print('video', d.get('video'))
