import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageSequenceClip

WIDTH = 1280
HEIGHT = 720


def is_concept_scene(slide):
    """
    Detect if the slide covers Stack, Push, or Pop operations to trigger dynamic animations.
    """
    title = slide.get("title", "").lower()
    narration = slide.get("narration", "").lower()
    bullets_text = " ".join(slide.get("bullets", [])).lower()
    
    combined = f"{title} {narration} {bullets_text}"
    
    if "stack" in combined:
        if any(w in combined for w in ("push", "add", "insert", "put")):
            return "stack_push"
        elif any(w in combined for w in ("pop", "remove", "delete", "pull")):
            return "stack_pop"
        else:
            return "stack_overview"
    return None


def draw_modern_background(draw_obj, t):
    """
    Draw a premium, high-end dark mode gradient background with drifting tech circles.
    """
    # 1. Base Gradient (Deep Slate-Blue to Navy)
    for y in range(HEIGHT):
        # Linear interpolation of colors
        r = int(15 + (15 * y / HEIGHT))
        g = int(23 + (15 * y / HEIGHT))
        b = int(42 + (30 * y / HEIGHT))
        draw_obj.line([(0, y), (WIDTH, y)], fill=(r, g, b))

    # 2. Glowing technology ambient circles (moving slowly over time t)
    # Circle 1 (Cyan glow)
    c1_x = int(100 + 40 * math.sin(t * 0.5))
    c1_y = int(600 + 30 * math.cos(t * 0.5))
    draw_obj.ellipse([c1_x - 300, c1_y - 300, c1_x + 300, c1_y + 300], fill=(56, 189, 248, 12)) # opacity ~5%
    
    # Circle 2 (Indigo glow on top-right)
    c2_x = int(1100 + 30 * math.cos(t * 0.4))
    c2_y = int(100 + 20 * math.sin(t * 0.4))
    draw_obj.ellipse([c2_x - 400, c2_y - 400, c2_x + 400, c2_y + 400], fill=(99, 102, 241, 15))


def load_font(size, bold=False):
    fonts = [
        "arialbd.ttf" if bold else "arial.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"
    ]
    for font in fonts:
        try:
            return ImageFont.truetype(font, size)
        except:
            pass
    return ImageFont.load_default()


def draw_stack_animation(draw, t, duration, mode, cx=920):
    """
    Draw a dynamic stack data structure animation frame.
    """
    border_color = (148, 163, 184) # Light Slate
    
    # Draw U-shape bucket container
    draw.line([(cx - 90, 240), (cx - 90, 520), (cx + 90, 520), (cx + 90, 240)], fill=border_color, width=6)
    
    # Label
    font_small = load_font(16)
    draw.text((cx - 70, 535), "STACK MEMORY", fill=(148, 163, 184), font=font_small)

    font_block = load_font(18, True)
    items = [
        {"name": "Item A (Push)", "color": (59, 130, 246)},    # Blue
        {"name": "Item B (Push)", "color": (236, 72, 153)},   # Pink
        {"name": "Item C (Push)", "color": (20, 184, 166)}     # Teal
    ]

    if mode == "stack_push":
        step_dur = duration / 3.0
        for i, item in enumerate(items):
            final_y = 450 - i * 65
            start_y = 100 
            
            item_start_t = i * step_dur
            if t < item_start_t:
                continue
            elif t >= item_start_t + step_dur:
                y = final_y
            else:
                fraction = (t - item_start_t) / step_dur
                y = int(start_y + (final_y - start_y) * fraction)
            
            draw_block(draw, cx, y, item["name"], item["color"], font_block)

    elif mode == "stack_pop":
        step_dur = duration / 3.0
        pop_items = [
            {"name": "Item C (Pop)", "color": (20, 184, 166), "final_y": 320},
            {"name": "Item B (Pop)", "color": (236, 72, 153), "final_y": 385},
            {"name": "Item A (Pop)", "color": (59, 130, 246), "final_y": 450}
        ]
        for i, item in enumerate(pop_items):
            item_start_t = i * step_dur
            
            if t < item_start_t:
                y = item["final_y"]
                draw_block(draw, cx, y, item["name"], item["color"], font_block)
            elif t >= item_start_t + step_dur:
                continue
            else:
                fraction = (t - item_start_t) / step_dur
                y = int(item["final_y"] - 220 * fraction) # Move upwards
                draw_block(draw, cx, y, item["name"], item["color"], font_block)

    else:  # stack_overview
        for i, item in enumerate(items):
            y = 450 - i * 65
            draw_block(draw, cx, y, item["name"], item["color"], font_block)
            
        # Draw LIFO pointer
        draw.line([(cx + 110, 325), (cx + 135, 325)], fill=(244, 63, 94), width=3)
        draw.line([(cx + 110, 325), (cx + 115, 320)], fill=(244, 63, 94), width=3)
        draw.line([(cx + 110, 325), (cx + 115, 330)], fill=(244, 63, 94), width=3)
        draw.text((cx + 145, 314), "LIFO (Top)", fill=(244, 63, 94), font=font_small)


def draw_block(draw, cx, y, label, fill_color, font):
    bbox = [cx - 80, y, cx + 80, y + 55]
    draw.rounded_rectangle(bbox, radius=8, fill=fill_color, outline=(255, 255, 255, 60), width=1)
    # Center text inside block
    draw.text((cx - 68, y + 17), label, fill=(255, 255, 255), font=font)


def render_motion_graphics_clip(slide, base_layout_class, theme, duration, fps=8):
    """
    Renders the slide scene frame-by-frame with high-quality slide-only layouts.
    Returns a MoviePy ImageSequenceClip.
    """
    n_frames = max(1, int(duration * fps))
    frames = []

    title_color = (255, 255, 255)     # Clean white
    subtitle_color = (56, 189, 248)  # Glowing cyan
    body_color = (203, 213, 225)      # Light gray

    title_font = load_font(42, True)
    subtitle_font = load_font(24)
    body_font = load_font(22)
    
    title_text = slide.get("title", "")
    subtitle_text = slide.get("subtitle", "")
    bullets = slide.get("bullets", [])
    
    # Pre-load slide image if available
    img_path = slide.get("image")
    illustration_img = None
    if img_path and os.path.exists(img_path):
        try:
            illustration_img = Image.open(img_path).convert("RGBA")
        except:
            illustration_img = None

    for frame_idx in range(n_frames):
        t = frame_idx / fps
        
        # Create base canvas image
        frame = Image.new("RGB", (WIDTH, HEIGHT))
        draw_rgba = ImageDraw.Draw(frame, "RGBA")
        
        # 1. Draw premium tech background gradient & glowing ambient elements
        draw_modern_background(draw_rgba, t)

        # 2. Animate Title (Slide right + Fade in over 0.5s)
        content_x = 80
        title_y_target = 100
        if t < 0.5:
            progress = t / 0.5
            title_x = int(content_x - 30 * (1.0 - progress))
            alpha = int(255 * progress)
        else:
            title_x = content_x
            alpha = 255
        draw_rgba.text((title_x, title_y_target), title_text, fill=(title_color[0], title_color[1], title_color[2], alpha), font=title_font)

        # 3. Animate Subtitle (Fade in after title)
        if subtitle_text:
            sub_y = title_y_target + 65
            if t > 0.5:
                progress = min(1.0, (t - 0.5) / 0.5)
                sub_alpha = int(255 * progress)
                draw_rgba.text((content_x, sub_y), subtitle_text, fill=(subtitle_color[0], subtitle_color[1], subtitle_color[2], sub_alpha), font=subtitle_font)

        # 4. Animate Bullet Points (Sequential reveal + Fade + slide-in)
        bullets_y_start = 280
        bullets_spacing = 60
        M = len(bullets)
        
        for i, bullet in enumerate(bullets):
            # Calculate when this bullet should start animating
            bullet_start_t = 1.0 + i * max(0.5, (duration - 2.5) / max(1, M))
            
            if t >= bullet_start_t:
                progress = min(1.0, (t - bullet_start_t) / 0.4)
                bullet_x = int(content_x + 20 * (progress - 1.0))
                bullet_y = bullets_y_start + i * bullets_spacing
                bullet_alpha = int(255 * progress)
                
                # Draw Bullet Point
                draw_rgba.text((bullet_x, bullet_y), f"• {bullet}", fill=(body_color[0], body_color[1], body_color[2], bullet_alpha), font=body_font)

        # 5. Animate Illustration zone on the Right Side
        cx = 920
        concept_mode = is_concept_scene(slide)
        
        if concept_mode:
            # Concept Animation (Stack operations)
            draw_stack_animation(draw_rgba, t, duration, concept_mode, cx=cx)
        else:
            # Standard Slide Image Animation (Reveal + Pulse)
            img_start_t = 0.5
            if t >= img_start_t and illustration_img:
                # Spring Bounce scale reveal over first 0.6 seconds
                if t < img_start_t + 0.6:
                    progress = (t - img_start_t) / 0.6
                    # Elastic spring multiplier
                    s = 1.0 - math.exp(-6 * progress) * math.cos(12 * progress)
                else:
                    # Breathing pulse
                    s = 1.0 + 0.02 * math.sin((t - img_start_t) * math.pi * 0.5)
                
                # Scale and paste image centered at (920, 360)
                base_w, base_h = 420, 420
                new_w = int(base_w * s)
                new_h = int(base_h * s)
                
                if new_w > 10 and new_h > 10:
                    # Resize thumbnail copy
                    img_thumb = illustration_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                    
                    # Create card background container for illustration
                    card_half_w = new_w // 2 + 10
                    card_half_h = new_h // 2 + 10
                    draw_rgba.rounded_rectangle(
                        [cx - card_half_w, 360 - card_half_h, cx + card_half_w, 360 + card_half_h],
                        radius=12,
                        fill=(255, 255, 255, 10), # Dark semitransparent card
                        outline=(255, 255, 255, 20),
                        width=2
                    )
                    
                    # Paste illustration
                    px = cx - new_w // 2
                    py = 360 - new_h // 2
                    frame.paste(img_thumb, (px, py), img_thumb)

        # Scale down to keep compilation super-fast (640x360 NEAREST on Render cloud to avoid 100s timeout)
        import os
        is_render = "RENDER" in os.environ
        target_size = (640, 360) if is_render else (960, 540)
        resample_algo = Image.Resampling.NEAREST if is_render else Image.Resampling.BILINEAR
        
        frame_resized = frame.resize(target_size, resample_algo)
        frames.append(np.array(frame_resized))

    clip = ImageSequenceClip(frames, fps=fps)
    return clip
