import os
import uuid
import math
import numpy as np
from PIL import Image, ImageDraw
from moviepy.editor import ImageSequenceClip, AudioFileClip


def _create_mouth_shapes(width, height, mouth_width=0.14, mouth_height=0.03):
    """
    Create vector-style mouth shapes (medium open, wide open).
    Renders as transparent PIL images that will blend with the vector avatar.
    Returns a dictionary mapping state index to overlay image.
    """
    shapes = {}
    mw = int(width * mouth_width)
    y = int(height * 0.63)  # Standard mouth location on centered face portrait
    x = (width - mw) // 2

    # State 1: Slightly Open
    img1 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw1 = ImageDraw.Draw(img1)
    mh1 = int(height * (mouth_height + 0.5 * 0.03))
    bbox1 = [x, y, x + mw, y + mh1]
    # Draw dark mouth cavity
    draw1.ellipse(bbox1, fill=(90, 24, 30, 255), outline=(40, 40, 45, 255), width=3)
    # Draw top teeth
    teeth_w1 = int(mw * 0.75)
    teeth_h1 = int(mh1 * 0.3)
    teeth_x1 = x + (mw - teeth_w1) // 2
    draw1.rectangle([teeth_x1, y + 2, teeth_x1 + teeth_w1, y + 2 + teeth_h1], fill=(255, 255, 255, 255))
    shapes[1] = img1

    # State 2: Fully Open
    img2 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw2 = ImageDraw.Draw(img2)
    mh2 = int(height * (mouth_height + 1.0 * 0.03))
    bbox2 = [x, y, x + mw, y + mh2]
    # Draw dark mouth cavity
    draw2.ellipse(bbox2, fill=(90, 24, 30, 255), outline=(40, 40, 45, 255), width=3)
    # Draw top teeth
    teeth_w2 = int(mw * 0.75)
    teeth_h2 = int(mh2 * 0.3)
    teeth_x2 = x + (mw - teeth_w2) // 2
    draw2.rectangle([teeth_x2, y + 2, teeth_x2 + teeth_w2, y + 2 + teeth_h2], fill=(255, 255, 255, 255))
    # Draw tongue
    tongue_w2 = int(mw * 0.6)
    tongue_h2 = int(mh2 * 0.3)
    tongue_x2 = x + (mw - tongue_w2) // 2
    tongue_y2 = y + mh2 - tongue_h2 - 2
    draw2.chord([tongue_x2, tongue_y2 - 2, tongue_x2 + tongue_w2, tongue_y2 + tongue_h2 + 2], start=0, end=180, fill=(230, 100, 110, 255))
    shapes[2] = img2

    return shapes


def generate_avatar_clip(audio, avatar_label="teacher_greenscreen_portrait", size=(320, 320)):
    """
    Generate an in-memory talking vector avatar VideoClip with natural sways, tilts, and speech bobbing.
    Resizes image and uses low FPS (10) for 5x faster processing.
    """
    folder = "outputs/images"
    os.makedirs(folder, exist_ok=True)
    avatar_image_path = os.path.join(folder, f"scene_{avatar_label}.png")
    
    # Check cache first
    if not os.path.isfile(avatar_image_path):
        from services.image.image_generator import generate_image
        prompt = "3D Disney Pixar character style portrait of a friendly young male teacher with black glasses, modern hairstyle, warm smile, wearing a smart casual blue full-sleeve shirt, looking at camera, solid chroma key green (0, 255, 0) background, high facial detail, realistic lighting, 4k rendering, octane render"
        generated_path = generate_image(prompt, avatar_label, wrap_style=False)
        if generated_path and os.path.isfile(generated_path):
            try:
                os.replace(generated_path, avatar_image_path)
            except Exception:
                avatar_image_path = generated_path
        else:
            # Emergency fallback: solid colored square
            img = Image.new("RGBA", size, (99, 102, 241, 255))
            avatar_image_path = os.path.join(folder, f"scene_{avatar_label}.png")
            img.save(avatar_image_path)

    # Load and resize base image immediately
    base_img = Image.open(avatar_image_path).convert("RGBA")
    base_img = base_img.resize(size, Image.Resampling.LANCZOS)
    w, h = base_img.size

    # Detect the chroma key background color to fill rotated boundaries
    try:
        bg_color = base_img.getpixel((5, 5))
    except:
        bg_color = (34, 197, 94, 255) # Green screen fallback

    # Build mouth overlays (only for speaking states)
    mouths = _create_mouth_shapes(w, h, mouth_width=0.16, mouth_height=0.03)

    duration = audio.duration
    fps = 10
    n_frames = max(1, int(duration * fps))

    # Precompute RMS amplitude envelope
    rms = []
    for i in range(n_frames):
        t = (i / fps)
        try:
            frame = audio.get_frame(t)
            if frame is None:
                value = 0.0
            else:
                value = float(np.sqrt(np.mean(frame.astype(np.float64) ** 2)))
        except Exception:
            value = 0.0
        rms.append(value)

    rms = np.array(rms)
    max_rms = rms.max() if rms.size else 1.0
    if max_rms <= 0:
        max_rms = 1.0

    frames = []
    silence_threshold = 0.08
    
    for i in range(n_frames):
        t = i / fps
        level = rms[i] / max_rms
        
        if level < silence_threshold:
            idx = 0  # Silence: keep original generated face (natural smile)
        elif level < 0.5:
            idx = 1  # Moderate speech: slightly open
        else:
            idx = 2  # Loud speech: fully open

        # 1. Overlay mouth onto base portrait frame
        frame_img = base_img.copy()
        if idx in mouths:
            mouth = mouths[idx]
            frame_img.paste(mouth, (0, 0), mouth)
            
        # 2. Calculate dynamic teacher head sways and nodding gestures
        angle = math.sin(t * 1.8) * 2.5 + level * math.sin(t * 8.0) * 1.5  # sway + speech tilt
        dx = int(math.sin(t * 1.5) * 5)  # horizontal drift
        dy = int(math.cos(t * 1.2) * 3 + level * 5)  # vertical bobbing / nodding
        scale = 1.0 + 0.01 * math.sin(t * 1.0) + level * 0.01  # breathing
        
        # Apply scaling
        if abs(scale - 1.0) > 0.001:
            sw = int(w * scale)
            sh = int(h * scale)
            transformed = frame_img.resize((sw, sh), Image.Resampling.BICUBIC)
            # Crop/center to size
            cx_img = sw // 2
            cy_img = sh // 2
            frame_img = transformed.crop((cx_img - w//2, cy_img - h//2, cx_img + w//2, cy_img + h//2))

        # Apply rotation
        rotated_img = frame_img.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False, fillcolor=bg_color)
        
        # 3. Paste rotated portrait onto a fresh solid green canvas with translations
        canvas = Image.new("RGBA", size, bg_color)
        canvas.paste(rotated_img, (dx, dy), rotated_img)
            
        frames.append(np.array(canvas.convert("RGB")))

    clip = ImageSequenceClip(frames, fps=fps)
    return clip


def generate_avatar_video(text, audio_path, output_dir, avatar_label="teacher_greenscreen_portrait"):
    """
    Legacy wrapper clip write for tests.
    """
    audio = AudioFileClip(audio_path)
    clip = generate_avatar_clip(audio, avatar_label=avatar_label)
    avatar_filename = f"avatar_{uuid.uuid4().hex}.mp4"
    avatar_path = os.path.join(output_dir, avatar_filename)
    clip.write_videofile(
        avatar_path,
        fps=10,
        codec="libx264",
        audio_codec="aac",
        logger=None
    )
    audio.close()
    clip.close()
    return avatar_path
