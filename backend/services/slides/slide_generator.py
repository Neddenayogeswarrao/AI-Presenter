import json


def generate_slides(course_modules):
    """
    Convert course modules into presentation slides.
    """

    slides = []

    for module in course_modules:

        slide = {
            "title": module["title"],
            "subtitle": module["description"],
            "content": [],
            "image_prompt": "",
            "voice_script": ""
        }

        slides.append(slide)

    return slides