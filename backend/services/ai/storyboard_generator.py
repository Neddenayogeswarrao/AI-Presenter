import json
import re
import requests
import textwrap

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:latest"


def clean_json(text):
    if not text:
        return ""
    text = text.replace("```json", "")
    text = text.replace("```", "")
    text = text.replace("`", '"')
    text = re.sub(r",\s*}", "}", text)
    text = re.sub(r",\s*]", "]", text)
    return text.strip()


def safe_load_json(text):
    text = clean_json(text)
    if not text:
        return []

    try:
        data = json.loads(text)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return [data]
    except Exception:
        pass

    decoder = json.JSONDecoder()
    objects = []
    index = 0

    while index < len(text):
        while index < len(text) and text[index].isspace():
            index += 1
        if index >= len(text):
            break
        try:
            obj, end = decoder.raw_decode(text, index)
            objects.append(obj)
            index = end
        except Exception:
            break

    return objects


def normalize_layout(layout):
    if not layout:
        return "image_left"
    layout = str(layout).lower().strip()
    mapping = {
        "slide": "image_left",
        "vertical": "image_left",
        "horizontal": "image_right",
        "left": "image_left",
        "right": "image_right",
        "hero": "hero",
        "image_left": "image_left",
        "image_right": "image_right",
        "comparison": "comparison",
        "process": "process",
        "timeline": "timeline",
        "mindmap": "mindmap"
    }
    return mapping.get(layout, "image_left")


def normalize_animation(animation):
    if not animation:
        return "zoom_in"
    animation = str(animation).lower().strip()
    valid = ["zoom_in", "zoom_out", "fade", "pan_left", "pan_right"]
    if animation in valid:
        return animation
    return "zoom_in"


def build_fallback_slides(script, min_slides=4, max_slides=8):
    script = str(script or "").strip()
    if not script:
        return []

    segments = re.split(r"(?<=[.!?])\s+", script)
    if len(segments) < min_slides:
        words = script.split()
        if not words:
            segments = [script]
        else:
            chunk = max(1, len(words) // min_slides)
            segments = [
                " ".join(words[i * chunk:(i + 1) * chunk])
                for i in range(min_slides)
            ]

    slides = []
    for i, segment in enumerate(segments[:max_slides]):
        text = segment.strip()
        title = text.split(".")[0].strip()
        if len(title) > 60:
            title = title[:60].rsplit(" ", 1)[0] + "..."
        narration = text
        bullets = []
        lines = re.split(r"(?<=[.!?])\s+", text)
        for line in lines[1:4]:
            if line.strip():
                bullets.append(line.strip())
        if not bullets:
            bullets = [textwrap.shorten(text, width=60, placeholder="...")]

        slide = {
            "scene": i + 1,
            "title": title or f"Slide {i+1}",
            "subtitle": "",
            "bullets": bullets,
            "visual": title or textwrap.shorten(text, width=40, placeholder="..."),
            "layout": "image_left",
            "animation": "zoom_in",
            "narration": narration
        }
        slides.append(slide)

    return slides


def generate_storyboard(script, target_duration="2"):
    if target_duration == "1":
        slide_count = 4
        narration_words = 38
        sentences_count = 3
    elif target_duration == "3":
        slide_count = 8
        narration_words = 58
        sentences_count = 5
    else:
        slide_count = 6
        narration_words = 50
        sentences_count = 4

    prompt = f"""
You are a senior instructional designer and motion graphics director.
Convert the teaching script into an animated storyboard structure.

IMPORTANT RULES:
Return ONLY JSON. Do NOT use markdown. Do NOT use explanations.
Return a JSON list in this format:
[
  {{
    "scene": 1,
    "title": "Short Title",
    "subtitle": "Short Subtitle",
    "bullets": ["Bullet 1", "Bullet 2", "Bullet 3"],
    "visual": "A detailed description of the graphic illustration",
    "layout": "image_right",
    "animation": "zoom_in",
    "narration": "Narration text"
  }}
]

Generate EXACTLY {slide_count} slides.
STRICT TEXT RULES:
1. Maximum 3 to 4 bullets per slide.
2. Maximum 6 words per bullet! Keep bullets short, visual, and punchy. No long sentences.
3. For narration, write EXACTLY {sentences_count} detailed explanatory sentences explaining the concept thoroughly (around {narration_words} words total per slide).

STRICT VISUAL PROMPT RULES:
1. The "visual" field must be a descriptive prompt for an image generator. It should describe a clean, modern flat vector illustration representing the concept.
2. You MUST append the following style suffix exactly to every "visual" prompt:
", Modern flat design, Clean vector illustration, White background, Blue technology theme, High quality infographic, Minimal, No text, No watermark, Professional presentation, 16:9, Detailed"

Teaching Script:
{script}
"""
    import os
    gemini_key = os.environ.get("GEMINI_API_KEY")
    is_render = "RENDER" in os.environ
    storyboard = []
    
    if gemini_key:
        try:
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
            headers = {
                "Content-Type": "application/json",
                "x-goog-api-key": gemini_key
            }
            payload = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "temperature": 0.2,
                    "topP": 0.9
                }
            }
            print("[INFO] Generating storyboard using Gemini API...")
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            result = response.json()["candidates"][0]["content"]["parts"][0]["text"]
            result = result.replace("```json", "").replace("```", "").strip()
            storyboard = safe_load_json(result)
        except Exception as e:
            print("[WARNING] Gemini storyboard failed:", e)
            if is_render:
                raise RuntimeError(f"Gemini API storyboard failed: {e}. Please check that your GEMINI_API_KEY environment variable on Render is correct and active.")

    if not storyboard:
        if is_render:
            raise ValueError("GEMINI_API_KEY environment variable is missing or empty on Render. Please configure it in your Render dashboard under the Environment tab.")
        try:
            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2,
                        "top_p": 0.9
                    }
                },
                timeout=300
            )
            response.raise_for_status()
            result = response.json()["response"]

            print("\n========== RAW OLLAMA RESPONSE ==========\n")
            print(result)
            print("\n=========================================\n")

            storyboard = safe_load_json(result)
        except Exception as e:
            print(f"\n[ERROR] Storyboard generation failed: {e}\n")
            storyboard = []

    slides = []

    def build_narration(scene):
        narration = str(scene.get("narration", "") or "").strip()
        if narration:
            return narration

        title = str(scene.get("title", "") or "").strip()
        bullets = [str(b).strip() for b in scene.get("bullets", []) if str(b).strip()]

        if title and bullets:
            return f"{title}: {bullets[0]}"
        if title:
            return f"{title} covers the main idea for this slide."
        if bullets:
            return bullets[0]
        return "This slide introduces a key concept about the topic."

    for i, scene in enumerate(storyboard):
        slide = {
            "scene": i + 1,
            "title": scene.get("title", f"Slide {i+1}"),
            "subtitle": scene.get("subtitle", ""),
            "bullets": scene.get("bullets", [])[:4],
            "visual": scene.get("visual", scene.get("title", "")),
            "layout": normalize_layout(scene.get("layout", "image_left")),
            "animation": normalize_animation(scene.get("animation", "zoom_in")),
            "narration": build_narration(scene)
        }
        slides.append(slide)

    if len(slides) < slide_count:
        print(f"\n[ERROR] Storyboard generated {len(slides)} slides instead of {slide_count}, supplementing with fallback slides.\n")
        fallback = build_fallback_slides(script, min_slides=slide_count, max_slides=slide_count)
        slides = (slides + fallback[len(slides):])[:slide_count]
        for idx, slide in enumerate(slides, start=1):
            slide["scene"] = idx

    print("\n========== STORYBOARD ==========")
    print(f"Slides Generated: {len(slides)}")
    print("================================\n")

    return slides