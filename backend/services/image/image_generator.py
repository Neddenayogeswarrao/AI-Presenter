import os
import requests
import urllib.parse
import random
import time
import uuid

def build_prompt(prompt, slide_title=""):
    topic_context = f"Slide Title: {slide_title}. Concept: {prompt}." if slide_title else prompt
    return f"""
Professional educational concept diagram representing {topic_context}
Style:
- Modern 2D flat design
- Clean vector concept illustration
- Vibrant technology color palette (blue, cyan, slate theme)
- Infographic element layout
- White background
- Minimalist, no text labels, no watermark
- 16:9 widescreen layout
- Highly detailed, crisp lines
"""


def generate_image(prompt, scene_id, wrap_style=True, slide_title=""):
    folder = "outputs/images"
    os.makedirs(folder, exist_ok=True)

    # Use unique filename containing UUID to prevent cache collisions and thread race locks
    filename = os.path.join(
        folder,
        f"scene_{scene_id}_{uuid.uuid4().hex[:8]}.png"
    )

    if wrap_style:
        final_prompt = build_prompt(prompt, slide_title)
    else:
        final_prompt = prompt

    encoded = urllib.parse.quote(final_prompt.strip())
    
    # Generate random seed to force Pollinations to generate a unique, non-cached image
    seed = random.randint(100000, 999999)
    url = f"https://image.pollinations.ai/prompt/{encoded}?seed={seed}&nologo=true&width=1280&height=720"

    print(f"[IMAGE GEN] Prompt for Slide {scene_id} ({slide_title}):")
    print(final_prompt.strip())

    try:
        response = requests.get(url, timeout=120)
        if response.status_code == 200:
            with open(filename, "wb") as f:
                f.write(response.content)
            return filename
    except Exception as e:
        print(f"[WARNING] Image generation failed for Slide {scene_id}: {e}")
        
    # If API fails, dynamically draw a fallback infographic slide using PIL to prevent duplicate images
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (1280, 720), color=(15, 23, 42)) # slate background
        draw = ImageDraw.Draw(img)
        
        # Draw tech grid background
        for x in range(0, 1280, 80):
            draw.line([(x, 0), (x, 720)], fill=(30, 41, 59), width=1)
        for y in range(0, 720, 80):
            draw.line([(0, y), (1280, y)], fill=(30, 41, 59), width=1)
            
        # Draw visual elements (circles, cards, nodes)
        draw.ellipse([800, 160, 1100, 460], fill=(99, 102, 241, 20), outline=(99, 102, 241), width=4)
        draw.ellipse([900, 260, 1000, 360], fill=(14, 116, 144), outline=(34, 211, 238), width=3)
        draw.line([(950, 360), (950, 460)], fill=(99, 102, 241), width=4)
        
        # Branded outline cards
        draw.rectangle([100, 100, 600, 620], outline=(30, 41, 59), width=2)
        
        img.save(filename)
        print(f"[INFO] Generated Pillowed fallback infographic for Slide {scene_id}")
        return filename
    except Exception as pil_err:
        print(f"[ERROR] Pillowed fallback failed: {pil_err}")

    return None