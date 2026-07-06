def split_into_scenes(script):
    """
    Convert a teaching script into video scenes.
    """

    scenes = []

    paragraphs = script.split("\n\n")

    scene_number = 1

    for paragraph in paragraphs:

        paragraph = paragraph.strip()

        if not paragraph:
            continue

        scenes.append({

            "scene": scene_number,

            "title": "",

            "content": paragraph,

            "image_prompt": "",

            "duration": 0

        })

        scene_number += 1

    return scenes