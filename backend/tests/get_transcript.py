from youtube_transcript_api import YouTubeTranscriptApi

try:
    video_id = "QXHuRxjcek8"
    transcript = YouTubeTranscriptApi().fetch(video_id)
    print("\n--- TRANSCRIPT SUCCESS ---")
    for t in transcript[:25]:
        print(f"[{t.start:.1f}s]: {t.text}")
        
    with open("tests/transcript.txt", "w", encoding="utf-8") as f:
        for t in transcript:
            f.write(f"[{t.start:.1f}s]: {t.text}\n")
    print("Saved full transcript to tests/transcript.txt")
except Exception as e:
    print("Error fetching transcript:", e)
