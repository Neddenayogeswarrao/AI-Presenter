import os
import sys
from pathlib import Path

BASE = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, BASE)

from services.tts.tts_service import generate_voice
from services.video.video_service import create_video

outputs = Path(BASE) / 'outputs'
images = outputs / 'images'
outputs.mkdir(exist_ok=True)
images.mkdir(exist_ok=True)

# Generate a test voice file if missing
voice_path = outputs / 'test_voice.wav'
if not voice_path.exists():
    generate_voice('Hello world testing voice output for video narration.', str(voice_path))

# Ensure placeholder slide image exists
slide_image = images / 'test_slide.png'
if not slide_image.exists():
    from PIL import Image
    img = Image.new('RGB', (1280, 720), (255, 255, 255))
    img.save(slide_image)

slides = [
    {
        'scene': 1,
        'title': 'Test Slide',
        'subtitle': 'This is a subtitle for the demo slide.',
        'bullets': ['Point one', 'Point two', 'Point three'],
        'layout': 'image_left',
        'animation': 'zoom_in',
        'transition': 'fade',
        'theme': 'education',
        'visual': 'Test visual',
        'image': str(slide_image),
        'narration': 'This is a test narration for the generated video.',
        'duration': 7
    }
]

video_path = outputs / 'tmp_test_video.mp4'
if video_path.exists():
    video_path.unlink()

create_video(slides, str(voice_path), str(video_path))
print('video generated:', video_path.exists(), video_path.stat().st_size if video_path.exists() else 'no file')
