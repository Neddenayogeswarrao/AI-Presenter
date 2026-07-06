import os
import sys
from pathlib import Path

BASE = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, BASE)

from services.tts.tts_service import PIPER_EXE, VOICE_MODEL, VOICE_CONFIG, generate_voice

print('PIPER_EXE:', PIPER_EXE, os.path.exists(PIPER_EXE))
print('VOICE_MODEL:', VOICE_MODEL, os.path.exists(VOICE_MODEL))
print('VOICE_CONFIG:', VOICE_CONFIG, os.path.exists(VOICE_CONFIG))

output = os.path.join(BASE, 'outputs', 'test_voice.wav')
Path(output).unlink(missing_ok=True)
try:
    generate_voice('Hello world testing voice output.', output)
    print('File exists:', Path(output).exists())
    if Path(output).exists():
        print('Size:', Path(output).stat().st_size)
except Exception as exc:
    print('Error:', type(exc).__name__, exc)
