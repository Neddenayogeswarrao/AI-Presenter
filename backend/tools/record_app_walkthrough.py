import os
import time
import subprocess
from playwright.sync_api import sync_playwright

def record_walkthrough():
    outputs_dir = os.path.abspath("../outputs")
    os.makedirs(outputs_dir, exist_ok=True)

    test_file = os.path.abspath("test_material.txt")

    with sync_playwright() as p:
        print("[1/5] Launching browser recorder...")
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': 1280, 'height': 720},
            record_video_dir=outputs_dir,
            record_video_size={'width': 1280, 'height': 720}
        )
        page = context.new_page()

        print("[2/5] Navigating to AI Presenter Dashboard...")
        page.goto("http://localhost:5000", wait_until="networkidle")
        time.sleep(2)

        # Handle Auth overlay with unique user
        print("[3/5] Handling registration and login...")
        uname = f"user_{int(time.time())}"
        
        # Switch to register mode
        page.click("#authSwitchBtn")
        time.sleep(0.5)
        page.fill("#authUsername", uname)
        page.fill("#authPassword", "password123")
        page.click("#authSubmitBtn") # Submit registration
        time.sleep(1)

        # Now login with the newly created account
        page.fill("#authUsername", uname)
        page.fill("#authPassword", "password123")
        page.click("#authSubmitBtn") # Submit login
        time.sleep(1.5)

        # Wait for auth overlay active class to be removed
        page.wait_for_function('() => !document.getElementById("authOverlay").classList.contains("active")', timeout=10000)
        print("Logged in successfully as:", uname)

        # Upload document
        print("[4/5] Uploading source material & configuring 1-minute target...")
        page.set_input_files("#fileInput", test_file)
        page.click('.duration-option[data-duration="1"]')
        time.sleep(1)

        # Step 1 -> Step 2 (Extract text)
        print("Extracting text...")
        page.click('#uploadForm button[type="submit"]')
        page.wait_for_selector('#panel2.active', timeout=30000)
        time.sleep(1.5)

        # Step 2 -> Step 3 (Generate AI Script via LLM)
        print("Generating AI Script (analyzing document)...")
        page.click('#btnExtractNext')
        page.wait_for_selector('#panel3.active', timeout=60000)
        time.sleep(2)

        # Step 3 -> Step 4 (Generate Video Compilation)
        print("Starting video compilation...")
        page.click('#btnScriptNext')
        page.wait_for_selector('#panel4.active', timeout=30000)

        # Wait for video generation to finish (max 180s timeout)
        print("[5/5] Compiling video & recording results UI...")
        page.wait_for_selector('#compilationResults', state='visible', timeout=180000)
        time.sleep(8)

        # Get recorded video path
        video_path = page.video.path()
        context.close()
        browser.close()

        print("Playwright webm recorded at:", video_path)

        # Convert webm to MP4 using ffmpeg for maximum compatibility on LinkedIn
        mp4_output = os.path.join(outputs_dir, "AI_Presenter_App_Demo_ScreenRecording.mp4")
        print("Converting to high-definition MP4:", mp4_output)

        cmd = ["ffmpeg", "-y", "-i", video_path, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", mp4_output]
        subprocess.run(cmd, check=True)
        print("[SUCCESS] Screen recording MP4 generated:", mp4_output)

if __name__ == "__main__":
    record_walkthrough()
