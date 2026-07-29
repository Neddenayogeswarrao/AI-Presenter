from flask import Flask, render_template, request, jsonify, send_from_directory, session
import os
import sys
import uuid
import json
import requests

# Ensure backend folder is on sys.path so imports work from the project root.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, os.pardir))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Import Database Helper
from database import create_user, verify_user, save_project, get_user_projects, get_project

# ==========================================
# AI Services
# ==========================================
from services.extractor.extract_text import extract_text
from services.ai.analyzer import analyze_document
from services.ai.ollama_service import generate_script
from services.ai.storyboard_generator import generate_storyboard
from services.presentation.presentation_builder import PresentationBuilder
from services.image.image_generator import generate_image
from services.tts.tts_service import generate_voice
from services.video.video_service import create_video

# ==========================================
# Flask App Setup
# ==========================================
app = Flask(__name__)
app.secret_key = "ai_learning_assistant_super_secret_key_12345"

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
OUTPUT_FOLDER = os.path.join(ROOT_DIR, "outputs")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# ==========================================
# Authentication Endpoints
# ==========================================
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"message": "Error", "error": "Username and password are required."}), 400

    user_id = create_user(username, password)
    if user_id is None:
        return jsonify({"message": "Error", "error": "Username already exists."}), 400

    return jsonify({"message": "Success", "userId": user_id})


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"message": "Error", "error": "Username and password are required."}), 400

    user = verify_user(username, password)
    if not user:
        return jsonify({"message": "Error", "error": "Invalid username or password."}), 401

    session["user"] = user
    return jsonify({"message": "Success", "user": user})


@app.route("/api/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"message": "Success"})


@app.route("/api/user", methods=["GET"])
def get_user():
    if "user" in session:
        return jsonify({"message": "Success", "user": session["user"]})
    return jsonify({"message": "Unauthorized", "user": None}), 401


# ==========================================
# History Endpoints
# ==========================================
@app.route("/api/history", methods=["GET"])
def history():
    if "user" not in session:
        return jsonify({"message": "Unauthorized"}), 401
    
    user_id = session["user"]["id"]
    projects = get_user_projects(user_id)
    return jsonify({"message": "Success", "projects": projects})


@app.route("/api/history/<project_id>", methods=["GET"])
def history_detail(project_id):
    if "user" not in session:
        return jsonify({"message": "Unauthorized"}), 401
    
    project = get_project(project_id)
    if not project:
        return jsonify({"message": "Error", "error": "Project not found"}), 404
        
    if project["user_id"] != session["user"]["id"]:
        return jsonify({"message": "Unauthorized"}), 403

    try:
        analysis_data = json.loads(project["analysis"])
    except:
        analysis_data = {}
        
    try:
        storyboard_data = json.loads(project["storyboard"])
    except:
        storyboard_data = []

    return jsonify({
        "message": "Success",
        "project": {
            "id": project["id"],
            "filename": project["filename"],
            "text": project["text"],
            "analysis": analysis_data,
            "script": project["script"],
            "storyboard": storyboard_data,
            "audio": project["audio_url"],
            "video": project["video_url"]
        }
    })


# ==========================================
# Modular Pipeline Endpoints
# ==========================================

@app.route("/api/extract", methods=["POST"])
def api_extract():
    if "user" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    if "file" not in request.files:
        return jsonify({"message": "Error", "error": "No file selected"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"message": "Error", "error": "Please choose a file"}), 400

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    try:
        text = extract_text(filepath)
        if text == "Unsupported file format":
            return jsonify({
                "message": "Error",
                "error": "Unsupported file format. Please upload a PDF, TXT, or Image."
            }), 400

        return jsonify({
            "message": "Success",
            "filename": file.filename,
            "filepath": filepath,
            "text": text
        })
    except Exception as e:
        return jsonify({"message": "Error", "error": str(e)}), 500


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    if "user" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    data = request.get_json() or {}
    text = data.get("text", "")
    target_duration = data.get("duration", "2")  # '1', '2', or '3' minutes

    # Optimize text context length for large documents (30+ pages) to keep Ollama parsing under 15 seconds!
    if len(text) > 12000:
        print(f"[INFO] Truncating large text input ({len(text)} chars) to speed up LLM context processing.")
        text = text[:6000] + "\n\n... [TRUNCATED FOR SPEED] ...\n\n" + text[-6000:]

    try:
        # Step 2: Analyze
        analysis = analyze_document(text)
        
        # Step 3: Generate Script (with duration guidelines)
        script = generate_script(text, analysis, target_duration=target_duration)

        return jsonify({
            "message": "Success",
            "analysis": analysis,
            "script": script
        })
    except Exception as e:
        return jsonify({"message": "Error", "error": str(e)}), 500


@app.route("/api/storyboard", methods=["POST"])
def api_storyboard():
    if "user" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    data = request.get_json() or {}
    script = data.get("script", "")
    target_duration = data.get("duration", "2")

    if not script.strip():
        return jsonify({"message": "Error", "error": "Script is empty."}), 400

    try:
        # Step 4: Generate Storyboard
        storyboard = generate_storyboard(script, target_duration=target_duration)

        # Plan layouts
        from services.ai.content_planner import ContentPlanner
        planner = ContentPlanner()
        planned_storyboard = planner.plan(storyboard)

        return jsonify({
            "message": "Success",
            "storyboard": planned_storyboard
        })
    except Exception as e:
        return jsonify({"message": "Error", "error": str(e)}), 500


@app.route("/api/generate_video", methods=["POST"])
def api_generate_video():
    if "user" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    # Handled as multipart form because avatar files can be uploaded
    slides_json = request.form.get("slides")
    filename = request.form.get("filename", "Untitled Video")
    text = request.form.get("text", "")
    analysis_json = request.form.get("analysis", "{}")
    script = request.form.get("script", "")
    avatar_mode = request.form.get("avatar_mode", "auto")

    if not slides_json:
        return jsonify({"message": "Error", "error": "No slides data provided."}), 400

    try:
        slides = json.loads(slides_json)
    except Exception as e:
        return jsonify({"message": "Error", "error": f"Invalid slides JSON format: {str(e)}"}), 400

    avatar_path = None
    if avatar_mode == 'upload':
        if 'avatar' in request.files:
            avatar_file = request.files['avatar']
            if avatar_file and avatar_file.filename:
                avatar_filename = f"avatar_{uuid.uuid4().hex}_{avatar_file.filename}"
                avatar_path = os.path.join(app.config["UPLOAD_FOLDER"], avatar_filename)
                avatar_file.save(avatar_path)

    try:
        # Build Presentation Slides
        builder = PresentationBuilder()
        slides = builder.build(slides)

        # Step 6: Generate Images and Audios (Parallelized for major speedup!)
        import concurrent.futures
        
        def process_slide(slide):
            # 1. Fetch visual image
            image_path = generate_image(slide["visual"], slide["scene"], slide_title=slide.get("title", ""))
            slide["image"] = image_path
            
            # 2. Fetch slide narration audio
            narration = slide.get("narration", "").strip()
            if not narration:
                narration = slide.get("title", "")
            
            audio_filename = f"slide_{slide['scene']}_{uuid.uuid4().hex}.wav"
            audio_path = os.path.join(OUTPUT_FOLDER, audio_filename)
            generate_voice(narration, audio_path)
            slide["audio_path"] = audio_path

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
            list(executor.map(process_slide, slides))

        # Step 9: Generate Video
        video_filename = f"video_{uuid.uuid4().hex}.mp4"
        video_path = os.path.join(OUTPUT_FOLDER, video_filename)

        create_video(slides, video_path, avatar_path)

        if not os.path.isfile(video_path):
            raise FileNotFoundError(f"Video file was not generated: {video_path}")

        video_url = f"/outputs/{video_filename}"
        
        # Audio URL is dynamically generated directly from the synced video timeline!
        audio_filename = video_filename.replace(".mp4", ".wav")
        video_audio_url = f"/outputs/{audio_filename}"
        full_audio_url = video_audio_url

        # Save to Project History Database
        project_id = uuid.uuid4().hex
        user_id = session["user"]["id"]
        save_project(
            project_id=project_id,
            user_id=user_id,
            filename=filename,
            text=text,
            analysis=analysis_json,
            script=script,
            storyboard=slides_json,
            audio_url=full_audio_url,
            video_url=video_url
        )

        return jsonify({
            "message": "Success",
            "projectId": project_id,
            "audio": full_audio_url,
            "video": video_url,
            "slides": slides
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"message": "Error", "error": str(e)}), 500



# ==========================================
# Audio Preview Endpoint
# ==========================================
@app.route("/api/preview_audio", methods=["POST"])
def api_preview_audio():
    if "user" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    data = request.get_json() or {}
    script = data.get("script", "").strip()

    if not script:
        return jsonify({"message": "Error", "error": "Script text is required."}), 400

    try:
        audio_filename = f"preview_{uuid.uuid4().hex}.wav"
        audio_path = os.path.join(OUTPUT_FOLDER, audio_filename)
        
        # Use our speech generator to synthesize the voice
        from services.tts.tts_service import generate_voice
        generate_voice(script, audio_path)

        if not os.path.isfile(audio_path):
            raise FileNotFoundError("Audio preview file failed to generate.")

        return jsonify({
            "message": "Success",
            "audio": f"/outputs/{audio_filename}"
        })
    except Exception as e:
        return jsonify({"message": "Error", "error": str(e)}), 500


# ==========================================
# Context-Aware Chatbot Endpoint
# ==========================================
@app.route("/api/chat", methods=["POST"])
def api_chat():
    if "user" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    data = request.get_json() or {}
    message = data.get("message", "").strip()
    text_context = data.get("context", "").strip()

    if not message:
        return jsonify({"message": "Error", "error": "Message is required."}), 400

    prompt = f"""
You are a friendly, expert AI teaching assistant.
Answer the user's question or explain the doubt based on the learning material context provided.
Be concise, clear, and encouraging. If the context doesn't contain the answer, use your general knowledge but keep it highly relevant to the context.

Learning Material Context:
{text_context[:10000]}

User Question:
{message}

AI Assistant response:
"""
    gemini_key = os.environ.get("GEMINI_API_KEY")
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
                    "temperature": 0.4
                }
            }
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            result = response.json()
            chatbot_reply = result["candidates"][0]["content"]["parts"][0]["text"]
            return jsonify({
                "message": "Success",
                "response": chatbot_reply
            })
        except Exception as e:
            print("[WARNING] Chatbot Gemini API failed, falling back to Ollama:", e)

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:latest",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.4
                }
            },
            timeout=120
        )
        response.raise_for_status()
        result = response.json()
        return jsonify({
            "message": "Success",
            "response": result.get("response", "No response generated.")
        })
    except Exception as e:
        return jsonify({"message": "Error", "error": f"Ollama chat error: {str(e)}"}), 500


# ==========================================
# Static and Home Routes
# ==========================================
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/outputs/<path:filename>")
def serve_outputs(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)


if __name__ == "__main__":
    app.run(debug=True)