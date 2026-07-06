"""
Smart Slide Renderer

Renders presentation slides using different layouts.
"""

import os

from services.theme.theme_manager import get_theme

from services.layouts import hero
from services.layouts import image_left
from services.layouts import image_right
from services.layouts import comparison
from services.layouts import process
from services.layouts import timeline
from services.layouts import mindmap


SLIDE_FOLDER = "outputs/slides"

os.makedirs(SLIDE_FOLDER, exist_ok=True)


class SlideRenderer:

    def __init__(self, theme="education"):

        self.theme = get_theme(theme)

    # ---------------------------------------
    # Render One Slide
    # ---------------------------------------

    def render_slide(self, slide):

        output_path = os.path.join(

            SLIDE_FOLDER,

            f"scene_{slide['scene']}.png"

        )

        # ---------------------------------------
        # Layout Selection
        # ---------------------------------------

        layout = slide.get("layout", "image_left")

        if layout is None:
            layout = "image_left"

        layout = layout.lower().strip()

        # AI returns "auto"
        if layout == "auto":
            layout = "image_left"

        # AI returns old layout names
        if layout == "title-left":
            layout = "image_left"

        if layout == "center":
            layout = "hero"

        if layout == "left":
            layout = "image_left"

        if layout == "right":
            layout = "image_right"

        # ---------------------------------------
        # Render
        # ---------------------------------------

        if layout == "hero":

            hero.render(

                slide,

                self.theme,

                output_path

            )

        elif layout == "image_left":

            image_left.render(

                slide,

                self.theme,

                output_path

            )

        elif layout == "image_right":

            image_right.render(

                slide,

                self.theme,

                output_path

            )

        elif layout == "comparison":

            comparison.render(

                slide,

                self.theme,

                output_path

            )

        elif layout == "process":

            process.render(

                slide,

                self.theme,

                output_path

            )

        elif layout == "timeline":

            timeline.render(

                slide,

                self.theme,

                output_path

            )

        elif layout == "mindmap":

            mindmap.render(

                slide,

                self.theme,

                output_path

            )

        else:

            # Default Layout

            image_left.render(

                slide,

                self.theme,

                output_path

            )

        return output_path

    # ---------------------------------------
    # Render Presentation
    # ---------------------------------------

    def render_presentation(self, slides):

        rendered = []

        for slide in slides:

            try:

                rendered.append(

                    self.render_slide(slide)

                )

            except Exception as e:

                print(f"Error rendering Scene {slide.get('scene')}")

                print(e)

        return rendered