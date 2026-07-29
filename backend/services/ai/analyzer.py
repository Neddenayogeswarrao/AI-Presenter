import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:latest"


def analyze_document(text):
    """
    Analyze the uploaded document and return structured information.
    """

    # Prevent sending extremely large prompts
    text = text[:15000]

    prompt = f"""
You are an expert educational content analyzer.

Analyze the following document.

Return ONLY valid JSON.

Output format:

{{
    "title": "",
    "subject": "",
    "difficulty": "",
    "estimated_time": "",
    "summary": "",
    "learning_objectives": [],
    "topics": [],
    "keywords": [],
    "course_modules": [
        {{
            "id": 1,
            "title": "",
            "description": ""
        }}
    ]
}}

Rules:

1. Return ONLY JSON.
2. Do NOT use markdown.
3. Do NOT explain anything.
4. learning_objectives must be an array.
5. topics must be an array.
6. keywords must be an array.
7. course_modules must be ordered from basic to advanced.
8. Create between 5 and 12 modules depending on the document.
9. estimated_time should be like "30 Minutes" or "2 Hours".

Document:

{text}
"""

    import os
    gemini_key = os.environ.get("GEMINI_API_KEY")
    is_render = "RENDER" in os.environ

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
                    "temperature": 0.2
                }
            }
            print("[INFO] Analyzing document using Gemini API...")
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            result = response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            result = result.replace("```json", "").replace("```", "").strip()
            return json.loads(result)
        except Exception as e:
            print("[WARNING] Gemini document analysis failed:", e)
            if is_render:
                raise RuntimeError(f"Gemini API analysis failed: {e}. Please check that your GEMINI_API_KEY environment variable on Render is correct and active.")

    if is_render:
        raise ValueError("GEMINI_API_KEY environment variable is missing or empty on Render. Please configure it in your Render dashboard under the Environment tab.")

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=300
        )

        response.raise_for_status()

        result = response.json()["response"].strip()

        # Remove markdown if the model accidentally adds it
        result = result.replace("```json", "")
        result = result.replace("```", "").strip()

        return json.loads(result)

    except json.JSONDecodeError:

        return {
            "error": "Invalid JSON returned by Ollama.",
            "raw_response": result
        }

    except Exception as e:

        return {
            "error": str(e)
        }