from services.layouts.base_layout import BaseLayout
from PIL import Image
import textwrap


def render(scene, theme, output_path):

    layout = BaseLayout(theme)

    layout.draw_header()

    # -----------------------------
    # Image Card
    # -----------------------------

    layout.draw.rounded_rectangle(

        (45, 70, 470, 650),

        radius=20,

        fill=(255, 255, 255),

        outline=(220, 220, 220),

        width=2

    )

    layout.draw_image(

        scene.get("image"),

        65,

        100,

        w=380,

        h=380

    )

    # -----------------------------
    # Title
    # -----------------------------

    title = scene.get("title", "Untitled")

    layout.draw.text(

        (520, 70),

        title,

        fill=theme["title"],

        font=layout.title_font

    )

    # -----------------------------
    # Subtitle
    # -----------------------------

    subtitle = scene.get("subtitle", "")

    y = 145

    if subtitle:

        for line in textwrap.wrap(subtitle, width=42):

            layout.draw.text(

                (520, y),

                line,

                fill=(100, 100, 100),

                font=layout.subtitle_font

            )

            y += 35

        y += 20

    # -----------------------------
    # Accent Line
    # -----------------------------

    layout.draw.rounded_rectangle(

        (520, y, 1120, y + 5),

        radius=3,

        fill=theme["accent"]

    )

    y += 30

    # -----------------------------
    # Bullet Points
    # -----------------------------

    bullets = scene.get("bullets", [])

    for bullet in bullets:

        wrapped = textwrap.wrap(

            bullet,

            width=40

        )

        first = True

        for line in wrapped:

            prefix = "• " if first else "   "

            layout.draw.text(

                (520, y),

                prefix + line,

                fill=theme["text"],

                font=layout.body_font

            )

            y += 38

            first = False

        y += 15

    # -----------------------------
    # Bottom Card
    # -----------------------------

    narration = scene.get("narration", "")

    if narration:

        layout.draw.rounded_rectangle(

            (500, 520, 1180, 650),

            radius=18,

            fill=(248, 249, 252)

        )

        yy = 540

        for line in textwrap.wrap(

            narration,

            width=55

        ):

            layout.draw.text(

                (525, yy),

                line,

                fill=(70, 70, 70),

                font=layout.small_font

            )

            yy += 28

    layout.draw_footer()

    layout.save(output_path)