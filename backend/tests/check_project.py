import sqlite3
import json

db_path = r"C:\Users\Yogesh\OneDrive\cv\Documents\Desktop\Ai agent text to speech\backend\database.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("SELECT id, filename, script, storyboard, video_url FROM projects")
rows = cursor.fetchall()

found = False
for r in rows:
    pid, fname, script, sb, vurl = r
    if "3d4b523" in pid or (vurl and "3d4b523" in vurl):
        print("FOUND PROJECT:", pid)
        print("Filename:", fname)
        print("Script:", script[:1500])
        print("Storyboard:")
        try:
            print(json.dumps(json.loads(sb), indent=2))
        except:
            print(sb)
        found = True
        break

if not found:
    print("Project 3d4b523 not found in DB")
conn.close()
