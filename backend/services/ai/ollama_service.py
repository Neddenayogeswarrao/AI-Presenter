import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:latest"


def generate_script(text, analysis=None, target_duration="2"):
    title = ""
    subject = ""
    difficulty = ""
    topics = []

    if analysis:
        title = analysis.get("title", "")
        subject = analysis.get("subject", "")
        difficulty = analysis.get("difficulty", "")
        topics = analysis.get("topics", [])

    topic_text = "\n".join(
        f"- {topic}"
        for topic in topics
    )

    # Adjust constraints based on target duration (speaking rate is ~150 words per minute)
    if target_duration == "1":
        sections_limit = 4
        words_limit = 35
        total_words_target = 140
    elif target_duration == "3":
        sections_limit = 8
        words_limit = 70
        total_words_target = 420
    else:  # "2" or fallback
        sections_limit = 6
        words_limit = 50
        total_words_target = 280

    prompt = f"""
You are a senior university professor explaining complex topics to beginners. 
You are writing a conversational, highly engaging teaching script for a YouTube educational animation (Kurzgesagt/3Blue1Brown style).

TEACHING STYLE RULES:
1. Explain every topic from basics. Never assume prior knowledge.
2. Explain WHY a concept matters BEFORE explaining HOW it works.
3. Speak naturally and conversationally. Avoid dry or robotic textbook narration.
4. After every major concept, give a concrete real-world analogy. For example, explain Cloud Computing like storing photos on Google Drive instead of a laptop.
5. Use practical, real-world examples that students can relate to immediately.

SCRIPT LAYOUT RULES:
1. Exactly {sections_limit} sections.
2. Each section teaches ONE key concept.
3. Start every section with:
### Slide Title
4. Under it write:
Concept:
Explanation:
Example:
5. Maximum {words_limit} words per section. Total words for the whole script should be around {total_words_target} words.
6. End with a Summary slide section summarizing key takeaways.

Document Title:
{title}

Subject:
{subject}

Difficulty:
{difficulty}

Topics:
{topic_text}

Document Content:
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
                    "temperature": 0.4,
                    "topP": 0.9
                }
            }
            print("[INFO] Generating script using Gemini API...")
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            result = response.json()
            text_res = result["candidates"][0]["content"]["parts"][0]["text"]
            return text_res
        except Exception as e:
            print("[WARNING] Gemini API failed:", e)
            if is_render:
                raise RuntimeError(f"Gemini API request failed: {e}. Please check that your GEMINI_API_KEY environment variable on Render is correct and active.")

    if is_render:
        raise ValueError("GEMINI_API_KEY environment variable is missing or empty on Render. Please configure it in your Render dashboard under the Environment tab.")

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.4,
                    "top_p": 0.9
                }
            },
            timeout=300
        )
        response.raise_for_status()
        result = response.json()
        return result.get("response", "")
    except Exception as e:
        return str(e)