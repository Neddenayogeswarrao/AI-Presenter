import subprocess
import os

# ------------------------------------------------------------------
# Project Root
# backend/services/tts/tts_service.py
#            ↑
#            go up 3 folders to reach project root
# ------------------------------------------------------------------

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

PROJECT_ROOT = os.path.abspath(
    os.path.join(CURRENT_DIR, "..", "..", "..")
)

PIPER_DIR = os.path.join(PROJECT_ROOT, "piper")

PIPER_EXE = os.path.join(PIPER_DIR, "piper.exe")

VOICE_MODEL = os.path.join(
    PIPER_DIR,
    "voices",
    "en_US-lessac-medium.onnx"
)

VOICE_CONFIG = VOICE_MODEL + ".json"


def generate_voice(text, output_path):

    print("\n========== PIPER DEBUG ==========")
    print("Current Dir :", CURRENT_DIR)
    print("Project Root:", PROJECT_ROOT)
    print("Piper Dir   :", PIPER_DIR)
    print("Piper Exe   :", PIPER_EXE)
    print("Voice Model :", VOICE_MODEL)
    print("Config File :", VOICE_CONFIG)
    print("---------------------------------")
    print("Piper Folder Exists :", os.path.exists(PIPER_DIR))
    print("Piper Exe Exists    :", os.path.exists(PIPER_EXE))
    print("Voice Exists        :", os.path.exists(VOICE_MODEL))
    print("Config Exists       :", os.path.exists(VOICE_CONFIG))
    print("=================================\n")

    try:
        if not os.path.exists(PIPER_EXE):
            raise FileNotFoundError(f"Piper executable not found:\n{PIPER_EXE}")

        if not os.path.exists(VOICE_MODEL):
            raise FileNotFoundError(f"Voice model not found:\n{VOICE_MODEL}")

        if not os.path.exists(VOICE_CONFIG):
            raise FileNotFoundError(f"Voice config not found:\n{VOICE_CONFIG}")

        command = [
            PIPER_EXE,
            "--model", VOICE_MODEL,
            "--config", VOICE_CONFIG,
            "--output_file", output_path,
            "--noise_scale", "0.4",
            "--length_scale", "1.0",
            "--sentence_silence", "0.4"
        ]

        process = subprocess.run(
            command,
            input=text.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        if process.returncode != 0:
            print(process.stderr.decode())
            raise RuntimeError("Piper failed to generate voice.")

        print("[SUCCESS] Voice generated successfully using Piper")
        print("Saved to:", output_path)

    except Exception as e:
        print("[WARNING] Piper failed or not found, falling back to gTTS API:", e)
        try:
            from gtts import gTTS
            # Strip markdown formatting for clear reading
            clean_text = text.replace("###", "").replace("####", "").replace("-", " ").strip()
            tts = gTTS(text=clean_text, lang='en', slow=False)
            tts.save(output_path)
            print("[SUCCESS] Voice generated successfully using gTTS fallback")
            print("Saved to:", output_path)
        except Exception as gtts_err:
            print("[ERROR] gTTS fallback failed:", gtts_err)
            raise RuntimeError(f"All TTS engines failed. Piper Error: {e} | gTTS Error: {gtts_err}")