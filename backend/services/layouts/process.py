from services.layouts.base_layout import BaseLayout
import textwrap


def render(scene, theme, output_path):

    layout = BaseLayout(theme)

    layout.draw_header()

    # -----------------------------------
    # Title
    # -----------------------------------

    layout.draw_title(

        scene.get("title", "Process")

    )

    subtitle = scene.get("subtitle", "")

    y = 140

    if subtitle:

        y = layout.draw_subtitle(subtitle)

    layout.draw_divider(70, y + 10, 1140)

    bullets = scene.get("bullets", [])

    if len(bullets) == 0:

        bullets = [

            "Step 1",

            "Step 2",

            "Step 3"

        ]

    # -----------------------------------
    # Timeline Line
    # -----------------------------------

    line_y = 360

    start_x = 140

    end_x = 1140

    layout.draw.line(

        (start_x, line_y, end_x, line_y),

        fill=theme["accent"],

        width=6

    )

    count = len(bullets)

    gap = (end_x - start_x) / max(count - 1, 1)

    # -----------------------------------
    # Steps
    # -----------------------------------

    for i, bullet in enumerate(bullets):

        cx = int(start_x + i * gap)

        cy = line_y

        # Circle

        layout.draw.ellipse(

            (

                cx - 28,

                cy - 28,

                cx + 28,

                cy + 28

            ),

            fill=theme["accent"],

            outline="white",

            width=3

        )

        # Number

        layout.draw.text(

            (

                cx - 8,

                cy - 14

            ),

            str(i + 1),

            fill="white",

            font=layout.subtitle_font

        )

        yy = cy + 60

        lines = textwrap.wrap(

            bullet,

            width=18

        )

        for line in lines:

            bbox = layout.draw.textbbox(

                (0, 0),

                line,

                font=layout.body_font

            )

            tw = bbox[2] - bbox[0]

            layout.draw.text(

                (

                    cx - tw // 2,

                    yy

                ),

                line,

                fill=theme["text"],

                font=layout.body_font

            )

            yy += 34

    # -----------------------------------
    # Footer
    # -----------------------------------

    layout.draw_footer()

    layout.save(output_path)