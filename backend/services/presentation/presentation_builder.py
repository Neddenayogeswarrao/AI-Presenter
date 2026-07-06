"""
Professional Presentation Builder

Builds intelligent presentation slides from storyboard.
"""

import random


class PresentationBuilder:

    def __init__(self):

        self.animations = [

            "zoom_in",

            "zoom_out",

            "fade",

            "pan_left",

            "pan_right"

        ]

    # -----------------------------------
    # Smart Layout Selection
    # -----------------------------------

    def choose_layout(self, scene):

        # Respect AI decision first
        layout = scene.get("layout", "").lower().strip()

        valid = [

            "hero",

            "image_left",

            "image_right",

            "comparison",

            "timeline",

            "process",

            "mindmap"

        ]

        if layout in valid:
            return layout

        # -----------------------------
        # Fallback Intelligence
        # -----------------------------

        title = scene.get("title", "").lower()

        subtitle = scene.get("subtitle", "").lower()

        bullets = scene.get("bullets", [])

        narration = scene.get("narration", "").lower()

        text = f"{title} {subtitle} {narration}"

        if scene.get("scene", 1) == 1:
            return "hero"

        if any(word in text for word in [

            "history",

            "timeline",

            "evolution",

            "generation",

            "year"

        ]):

            return "timeline"

        if any(word in text for word in [

            "step",

            "process",

            "workflow",

            "algorithm",

            "procedure"

        ]):

            return "process"

        if any(word in text for word in [

            "compare",

            "difference",

            "advantages",

            "disadvantages",

            "versus",

            "vs"

        ]):

            return "comparison"

        if len(bullets) >= 5:
            return "mindmap"

        if scene["scene"] % 2 == 0:
            return "image_left"

        return "image_right"

    # -----------------------------------
    # Animation
    # -----------------------------------

    def choose_animation(self, scene):

        animation = scene.get("animation")

        if animation:

            return animation

        return random.choice(

            self.animations

        )

    # -----------------------------------
    # Transition
    # -----------------------------------

    def choose_transition(self, scene):

        return scene.get(

            "transition",

            "fade"

        )

    # -----------------------------------
    # Build Slides
    # -----------------------------------

    def build(self, storyboard):

        slides = []

        for scene in storyboard:

            slide = {

                "scene": scene.get("scene"),

                "title": scene.get("title", ""),

                "subtitle": scene.get(

                    "subtitle",

                    ""

                ),

                "bullets": scene.get(

                    "bullets",

                    []

                )[:4],

                "layout": self.choose_layout(

                    scene

                ),

                "animation": self.choose_animation(

                    scene

                ),

                "transition": self.choose_transition(

                    scene

                ),

                "theme": "education",

                "visual": scene.get(

                    "visual",

                    ""

                ),

                "image": scene.get(

                    "image"

                ),

                "narration": scene.get(

                    "narration",

                    ""

                ),

                "duration": scene.get(

                    "duration",

                    8

                )

            }

            slides.append(

                slide

            )

        return slides

    # -----------------------------------
    # Statistics
    # -----------------------------------

    def statistics(self, slides):

        layouts = {}

        for slide in slides:

            name = slide["layout"]

            layouts[name] = layouts.get(

                name,

                0

            ) + 1

        return {

            "total_slides": len(slides),

            "layouts": layouts

        }