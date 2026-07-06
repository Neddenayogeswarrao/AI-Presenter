from services.layouts.base_layout import BaseLayout
from PIL import Image, ImageDraw
import textwrap


def render(scene, theme, output_path):

    layout = BaseLayout(theme)

    layout.draw_header()

    # -----------------------------
    # Left Content
    # -----------------------------

    title = scene.get("title", "Untitled")

    subtitle = scene.get("subtitle", "")

    layout.draw.text(

        (70, 70),

        title,

        fill=theme["title"],

        font=layout.title_font

    )

    wrapped = textwrap.wrap(subtitle, width=45)

    y = 150

    for line in wrapped:

        layout.draw.text(

            (70, y),

            line,

            fill=theme["text"],

            font=layout.subtitle_font

        )

        y += 40

    # -----------------------------
    # Decorative Accent
    # -----------------------------

    layout.draw.rounded_rectangle(

        (60, 250, 560, 255),

        radius=5,

        fill=theme["accent"]

    )

    # -----------------------------
    # Image Card
    # -----------------------------

    layout.draw.rounded_rectangle(

        (720, 80, 1200, 580),

        radius=20,

        fill=(255, 255, 255),

        outline=(220, 220, 220),

        width=2

    )

    layout.draw_image(

        scene.get("image"),

        740,

        100,

        w=420,

        h=420

    )

    # -----------------------------
    # Bottom Description
    # -----------------------------

    bullets = scene.get("bullets", [])

    y = 300

    for bullet in bullets:

        wrapped = textwrap.wrap(

            bullet,

            width=38

        )

        for line in wrapped:

            layout.draw.text(

                (80, y),

                "• " + line,

                fill=theme["text"],

                font=layout.body_font

            )

            y += 38

        y += 12

    # -----------------------------
    # Footer
    # -----------------------------

    layout.draw_footer()

    layout.save(output_path)