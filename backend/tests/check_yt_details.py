import re
import os

snippet_path = "tests/yt_snippet.txt"
if os.path.exists(snippet_path):
    with open(snippet_path, "r", encoding="utf-8") as f:
        data = f.read()
    
    # Search for ytPlayerResponse or similar script blocks
    # which contains description, keywords, title, etc.
    player_response_match = re.search(r'ytInitialPlayerResponse\s*=\s*({.*?});', data)
    if player_response_match:
        import json
        try:
            player_data = json.loads(player_response_match.group(1))
            video_details = player_data.get("videoDetails", {})
            microformat = player_data.get("microformat", {}).get("playerMicroformatRenderer", {})
            
            print("Title:", video_details.get("title"))
            print("Short Description:", video_details.get("shortDescription")[:1000] if video_details.get("shortDescription") else None)
            print("Keywords:", video_details.get("keywords"))
            print("Category:", microformat.get("category"))
        except Exception as e:
            print("JSON parse error:", e)
    else:
        print("ytInitialPlayerResponse not found in snippet, searching general HTML tags")
        desc = re.search(r'name="description" content="(.*?)"', data)
        keywords = re.search(r'name="keywords" content="(.*?)"', data)
        print("Desc:", desc.group(1) if desc else "None")
        print("Keywords:", keywords.group(1) if keywords else "None")
else:
    print("Snippet not found")
