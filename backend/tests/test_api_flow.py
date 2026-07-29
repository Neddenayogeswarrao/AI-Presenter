import requests
import json
import os

BASE_URL = "http://127.0.0.1:5000"

def test_pipeline():
    session = requests.Session()
    import uuid
    rand_username = f"testuser_{uuid.uuid4().hex[:8]}"
    print(f"Using test username: {rand_username}")
    
    print("--- 1. Testing Registration ---")
    reg_data = {"username": rand_username, "password": "password123"}
    resp = session.post(f"{BASE_URL}/api/register", json=reg_data)
    print("Status:", resp.status_code)
    print("Response:", resp.json())
    
    print("\n--- 2. Testing Login ---")
    login_data = {"username": rand_username, "password": "password123"}
    resp = session.post(f"{BASE_URL}/api/login", json=login_data)
    print("Status:", resp.status_code)
    print("Response:", resp.json())
    assert resp.status_code == 200
    
    print("\n--- 3. Testing User Session Check ---")
    resp = session.get(f"{BASE_URL}/api/user")
    print("Status:", resp.status_code)
    print("Response:", resp.json())
    assert resp.status_code == 200

    print("\n--- 4. Testing History List (Empty) ---")
    resp = session.get(f"{BASE_URL}/api/history")
    print("Status:", resp.status_code)
    print("Response:", resp.json())
    assert resp.status_code == 200

    # Create a dummy text file to upload
    temp_txt_path = "temp_val_test.txt"
    with open(temp_txt_path, "w", encoding="utf-8") as f:
        f.write("Machine learning is a field of study in artificial intelligence concerned with the development and study of statistical algorithms that can learn from data and generalize to unseen data.")

    print("\n--- 5. Testing Document Extraction ---")
    with open(temp_txt_path, "rb") as f:
        resp = session.post(f"{BASE_URL}/api/extract", files={"file": f})
    print("Status:", resp.status_code)
    extracted = resp.json()
    print("Response:", extracted)
    assert resp.status_code == 200
    extracted_text = extracted["text"]

    os.remove(temp_txt_path)

    print("\n--- 6. Testing Document Analysis & Script ---")
    resp = session.post(f"{BASE_URL}/api/analyze", json={"text": extracted_text, "duration": "1"})
    print("Status:", resp.status_code)
    analysis_res = resp.json()
    print("Response Keys:", list(analysis_res.keys()))
    assert resp.status_code == 200
    script = analysis_res["script"]

    print("\n--- 7. Testing Storyboard Generator ---")
    resp = session.post(f"{BASE_URL}/api/storyboard", json={"script": script, "duration": "1"})
    print("Status:", resp.status_code)
    storyboard_res = resp.json()
    print("Response:", storyboard_res)
    assert resp.status_code == 200
    storyboard = storyboard_res["storyboard"]
    assert len(storyboard) == 4  # 1 minute = 4 slides

    print("\n--- 8. Testing Context-Aware Chatbot ---")
    resp = session.post(f"{BASE_URL}/api/chat", json={
        "message": "What is machine learning concerned with according to the text?",
        "context": extracted_text
    })
    print("Status:", resp.status_code)
    chat_res = resp.json()
    print("Response:", chat_res)
    assert resp.status_code == 200

    print("\n[SUCCESS] API Verification pipeline completed successfully!")

if __name__ == "__main__":
    try:
        test_pipeline()
    except Exception as e:
        print("[FAIL] Verification failed:", e)
