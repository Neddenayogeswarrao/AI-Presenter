import urllib.request
import re

url = "https://www.youtube.com/watch?v=QXHuRxjcek8"
req = urllib.request.Request(
    url, 
    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
)

try:
    with urllib.request.urlopen(req) as response:
        html = response.read().decode('utf-8')
    
    # Try finding title
    title_match = re.search(r"<title>(.*?)</title>", html)
    og_title = re.search(r'property="og:title" content="(.*?)"', html)
    og_desc = re.search(r'property="og:description" content="(.*?)"', html)
    
    print("Title:", title_match.group(1) if title_match else "None")
    print("OG Title:", og_title.group(1) if og_title else "None")
    print("OG Desc:", og_desc.group(1) if og_desc else "None")
    
    # Let's save a bit of it for inspection if needed
    with open("tests/yt_snippet.txt", "w", encoding="utf-8") as f:
        f.write(html[:100000])
except Exception as e:
    print("Error:", e)
