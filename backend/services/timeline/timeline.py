"""
Timeline Manager

Calculates scene durations and timeline positions.
"""

import math


def calculate_scene_duration(narration):
    """
    Calculate duration based on narration.
    Average speaking speed = 2.5 words/sec.
    Minimum = 5 sec.
    """

    if not narration:
        return 5

    words = len(narration.split())

    duration = math.ceil(words / 2.5)

    return max(duration, 5)


def build_timeline(storyboard):

    timeline = []

    current_time = 0

    for scene in storyboard:

        duration = calculate_scene_duration(
            scene.get("narration", "")
        )

        timeline.append({

            "scene": scene["scene"],

            "title": scene["title"],

            "start": current_time,

            "end": current_time + duration,

            "duration": duration

        })

        current_time += duration

    return timeline


def total_duration(timeline):

    if not timeline:
        return 0

    return timeline[-1]["end"]