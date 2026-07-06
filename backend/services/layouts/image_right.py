from services.layouts.base_layout import BaseLayout
import textwrap


def render(scene, theme, output_path):

    layout = BaseLayout(theme)

    layout.draw_header()

    # -----------------------------
    # Title
    # -----------------------------

    title = scene.get("title", "Untitled")

    layout.draw.text(

        (70, 70),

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

        for line in textwrap.wrap(subtitle, width=45):

            layout.draw.text(

                (70, y),

                line,

                fill=(100, 100, 100),

                font=layout.subtitle_font

            )

            y += 35

        y += 15

    # -----------------------------
    # Accent Line
    # -----------------------------

    layout.draw.rounded_rectangle(

        (70, y, 620, y + 5),

        radius=3,

        fill=theme["accent"]

    )

    y += 35

    # -----------------------------
    # Bullet Points
    # -----------------------------

    bullets = scene.get("bullets", [])

    for bullet in bullets:

        wrapped = textwrap.wrap(

            bullet,

            width=38

        )

        first = True

        for line in wrapped:

            prefix = "• " if first else "   "

            layout.draw.text(

                (70, y),

                prefix + line,

                fill=theme["text"],

                font=layout.body_font

            )

            y += 38

            first = False

        y += 12

    # -----------------------------
    # Image Card
    # -----------------------------

    layout.draw.rounded_rectangle(

        (760, 90, 1220, 610),

        radius=20,

        fill=(255, 255, 255),

        outline=(220, 220, 220),

        width=2

    )

    layout.draw_image(

        scene.get("image"),

        785,

        120,

        w=400,

        h=400

    )

    # -----------------------------
    # Caption
    # -----------------------------

    caption = scene.get("visual", "")

    yy = 545

    for line in textwrap.wrap(caption, width=28):

        layout.draw.text(

            (790, yy),

            line,

            fill=(120, 120, 120),

            font=layout.small_font

        )

        yy += 24

    # -----------------------------
    # Footer
    # -----------------------------

    layout.draw_footer()

    layout.save(output_path)