import os
import requests
import urllib.parse


def build_prompt(prompt):

    return f"""
Professional educational illustration.

Topic:
{prompt}

Style:
- Modern flat design
- Clean vector illustration
- White background
- Blue technology theme
- High quality infographic
- Minimal
- No text
- No watermark
- Professional presentation
- 16:9
- Detailed
"""


def generate_image(prompt, scene_id, wrap_style=True):

    folder = "outputs/images"

    os.makedirs(folder, exist_ok=True)

    filename = os.path.join(
        folder,
        f"scene_{scene_id}.png"
    )

    if wrap_style:
        final_prompt = build_prompt(prompt)
    else:
        final_prompt = prompt

    encoded = urllib.parse.quote(final_prompt)

    url = f"https://image.pollinations.ai/prompt/{encoded}"

    print("Generating image...")
    print(final_prompt)

    response = requests.get(
        url,
        timeout=120
    )

    if response.status_code == 200:

        with open(filename, "wb") as f:

            f.write(response.content)

        return filename

    return None