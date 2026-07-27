import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def build_word_documentation(output_path):
    doc = Document()
    
    # Define styles & colors
    primary_color = RGBColor(15, 23, 42)    # Slate 900
    accent_color = RGBColor(14, 116, 144)  # Cyan 700
    text_color = RGBColor(51, 65, 85)      # Slate 700
    
    # -------------------- Title Page --------------------
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_p.add_run("AI PRESENTER")
    title_run.font.name = 'Arial'
    title_run.font.size = Pt(36)
    title_run.font.bold = True
    title_run.font.color.rgb = primary_color
    
    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_run = sub_p.add_run("Complete Technical Specification & System Manual")
    sub_run.font.name = 'Arial'
    sub_run.font.size = Pt(16)
    sub_run.font.italic = True
    sub_run.font.color.rgb = accent_color
    
    doc.add_paragraph().paragraph_format.space_after = Pt(120)
    
    info_p = doc.add_paragraph()
    info_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info_run = info_p.add_run("Author: AI Presenter Team\nDate: July 2026\nVersion: 1.0.0")
    info_run.font.name = 'Arial'
    info_run.font.size = Pt(12)
    info_run.font.color.rgb = text_color
    
    doc.add_page_break()
    
    # -------------------- Helper functions for sections --------------------
    def add_heading(text, level):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        
        run = p.add_run(text)
        run.font.name = 'Arial'
        run.font.bold = True
        if level == 1:
            run.font.size = Pt(20)
            run.font.color.rgb = primary_color
        elif level == 2:
            run.font.size = Pt(15)
            run.font.color.rgb = accent_color
        else:
            run.font.size = Pt(12)
            run.font.color.rgb = primary_color
            
    def add_body_text(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(11)
        run.font.color.rgb = text_color
        return p
        
    def add_bullet(text):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(11)
        run.font.color.rgb = text_color
        
    def add_code_block(text):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.space_before = Pt(4)
        
        run = p.add_run(text)
        run.font.name = 'Courier New'
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(30, 41, 59)
        
    # -------------------- Section 1: Executive Summary --------------------
    add_heading("1. Executive Summary", 1)
    add_body_text(
        "The AI Presenter system is a cloud-ready, automated educational video creation pipeline. "
        "It converts raw uploaded documents (such as PDF slide sheets, text files, and tutorials) "
        "into highly professional, slide-only explanation videos. The final output video combines "
        "voiceovers, text animations, visual illustration layouts, and ambient background music. "
        "The system runs on a Flask REST API on the backend and an interactive single-page dashboard "
        "on the frontend."
    )
    
    # -------------------- Section 2: Folder Structure --------------------
    add_heading("2. File and Folder Walkthrough", 1)
    add_body_text("The project directory contains a modular structure separating the server endpoints from the business logic layer:")
    
    add_bullet("backend/app.py: The primary Flask gateway containing all web routes, session authentications, and orchestrator tasks.")
    add_bullet("backend/database.py: Integrates SQLite3 schema initializations, password hashing, and project persistence utilities.")
    add_bullet("backend/requirements.txt: Lists all third-party dependencies required to run the pipeline.")
    add_bullet("backend/templates/index.html: Widescreen single-page dashboard layout styled with glassmorphism CSS.")
    add_bullet("backend/static/js/script.js: Manages front-end states, wizard loading screens, and Chatbot drawer UI events.")
    add_bullet("backend/services/ai/ollama_service.py: Communicates with local Llama models or redirects queries to Gemini 2.5 Flash API.")
    add_bullet("backend/services/ai/storyboard_generator.py: Structurally decomposes scripts into slide titles, subtitles, bullets, and image prompt visual descriptors.")
    add_bullet("backend/services/animation/concept_animator.py: Renders individual widescreen slide frames with text transitions, floating glow particles, and right-aligned illustration containers.")
    add_bullet("backend/services/extractor/extract_text.py: Handles PyMuPDF file reading and downsampled EasyOCR scanned sheet parsing.")
    add_bullet("backend/services/image/image_generator.py: Connects to Pollinations AI API to fetch royalty-free illustration graphics.")
    add_bullet("backend/services/tts/tts_service.py: Runs local Piper ONNX voice synthesis or falls back to Google Translate gTTS API cloud streams.")
    add_bullet("backend/services/video/video_service.py: Combines slide clips with crossfades, loops background audio loops via audio_loop, and writes outputs at 8 FPS.")
    add_bullet(".gitignore: Tells Git to exclude database.db, local Piper binaries, uploads, video outputs, and virtualenv files from GitHub.")
    
    # -------------------- Section 3: Database & APIs --------------------
    add_heading("3. Database and API Integration Specifications", 1)
    add_heading("3.1. SQLite database schemas", 2)
    add_body_text("The database utilizes SQLite to maintain data integrity and persist historical records.")
    
    add_heading("Table: users", 3)
    add_body_text("- id: INTEGER (Primary Key, Autoincrement)\n- username: TEXT (Unique, Not Null)\n- password_hash: TEXT (Hashed string using PBKDF2)\n- created_at: TIMESTAMP (Default Current)")
    
    add_heading("Table: projects", 3)
    add_body_text("- id: TEXT (Primary Key, UUID Hex)\n- user_id: INTEGER (Foreign Key referencing users.id)\n- filename: TEXT (original document file name)\n- text: TEXT (raw extracted text content)\n- analysis: TEXT (JSON analysis metrics)\n- script: TEXT (narrator script text)\n- storyboard: TEXT (JSON storyboard sequence of slides)\n- audio_url: TEXT (WAV audio track path)\n- video_url: TEXT (MP4 output video path)\n- created_at: TIMESTAMP (Default Current)")
    
    add_heading("3.2. REST Endpoints", 2)
    
    add_bullet("/api/register [POST] - Registers user account with username and password.")
    add_bullet("/api/login [POST] - Checks credentials and initiates user session cookie.")
    add_bullet("/api/user [GET] - Verifies session active states.")
    add_bullet("/api/extract [POST] - Multipart form upload parsing PDFs.")
    add_bullet("/api/analyze [POST] - Synthesizes script matching target durations (1, 2, or 3 mins).")
    add_bullet("/api/storyboard [POST] - Plans titles, bullet details, layouts, and image visual prompts.")
    add_bullet("/api/generate_video [POST] - Concurrently downloads image assets, builds voice tracks, and compiles the final MP4.")
    add_bullet("/api/history [GET] - Retreives all user project run outputs.")
    add_bullet("/api/chat [POST] - Answers questions based on extracted PDF context.")
    
    # -------------------- Section 4: Detailed Component Logic --------------------
    add_heading("4. Detailed Component Logic & Service Code", 1)
    
    add_heading("4.1. Text Extraction & Context Optimization", 2)
    add_body_text(
        "Text extraction is run through backend/services/extractor/extract_text.py. "
        "It uses PyMuPDF (fitz) for digital text retrieval. For scanned sheets, the pipeline triggers EasyOCR. "
        "To protect the system from memory bottlenecks during massive PDF uploads (50 to 100 pages), "
        "the scanner is capped to run OCR on a maximum of 5 index-sampled pages (first 2, middle, last 2) "
        "and scales down images to a 2.5 multiplier. Furthermore, in app.py, inputs exceeding 12,000 "
        "characters are summarized by extracting the first 6,000 and the last 6,000 characters."
    )
    
    add_heading("4.2. Target Duration Scripting & Cloud API Fallback", 2)
    add_body_text(
        "Ollama Llama 3.2 is utilized locally to generate the professor-style teaching scripts. "
        "The script generator (ollama_service.py) enforces strict duration constraints: "
        "1 Minute maps to exactly 4 slides (~140 words), 2 Minutes maps to exactly 6 slides (~280 words), "
        "and 3 Minutes maps to exactly 8 slides (~420 words). "
        "To make deployment simple in environments lacking local GPU capabilities, the service automatically "
        "inspects for the GEMINI_API_KEY environment variable. If active, it querys the Google Gemini 2.5 Flash "
        "endpoint, producing scripts under 2 seconds."
    )
    
    add_heading("4.3. Text-to-Speech (gTTS Fallback)", 2)
    add_body_text(
        "Speech synthesis runs through services/tts/tts_service.py. Locally, it invokes the Piper ONNX "
        "voice binary model. If the system is hosted on Linux servers (where piper.exe cannot execute) "
        "or if the models are missing, the service catches the execution exception and falls back to "
        "the gtts python library to download vocal segments from Google's Cloud API."
    )
    
    add_heading("4.4. Motion Graphics & Video Compiling", 2)
    add_body_text(
        "Slides are compiled frame-by-frame by concept_animator.py inside a widescreen (1280x720) canvas. "
        "The background is drawn with a slow-moving, dark slate-blue gradient and glowing technology circles. "
        "Slide text content is left-aligned, and visual illustrations are right-aligned inside a rounded card. "
        "VideoService (video_service.py) concatenates the slide frames with 0.5-second crossfades and loops "
        "the bg_music.mp3 ambient audio loop at an 8% volume level using MoviePy's audio_loop function. "
        "Frames are resized to 960x540 qHD and written at 8 FPS, rendering a complete video compile in under 10 seconds."
    )
    
    # Save document
    doc.save(output_path)
    print("Word document generated at:", output_path)

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "../outputs/project_documentation.docx"
    build_word_documentation(out)
