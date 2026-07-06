from services.layouts.base_layout import BaseLayout
import textwrap


def render(scene, theme, output_path):

    layout = BaseLayout(theme)

    layout.draw_header()

    # ---------------------------------
    # Title
    # ---------------------------------

    layout.draw_title(

        scene.get("title", "Timeline")

    )

    subtitle = scene.get("subtitle", "")

    y = 140

    if subtitle:

        y = layout.draw_subtitle(subtitle)

    layout.draw_divider(

        70,

        y + 10,

        1140

    )

    bullets = scene.get("bullets", [])

    if len(bullets) == 0:

        bullets = [

            "Start",

            "Middle",

            "Finish"

        ]

    # ---------------------------------
    # Timeline
    # ---------------------------------

    line_y = 350

    start_x = 120

    end_x = 1160

    layout.draw.line(

        (start_x, line_y, end_x, line_y),

        fill=theme["accent"],

        width=6

    )

    count = len(bullets)

    gap = (end_x - start_x) / max(count - 1, 1)

    for i, bullet in enumerate(bullets):

        x = int(start_x + i * gap)

        # Node

        layout.draw.ellipse(

            (

                x - 20,

                line_y - 20,

                x + 20,

                line_y + 20

            ),

            fill=theme["accent"],

            outline="white",

            width=3

        )

        # Number

        layout.draw.text(

            (

                x - 7,

                line_y - 13

            ),

            str(i + 1),

            fill="white",

            font=layout.small_font

        )

        # Vertical connector

        layout.draw.line(

            (

                x,

                line_y + 20,

                x,

                line_y + 60

            ),

            fill=theme["accent"],

            width=3

        )

        yy = line_y + 75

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

                    x - tw // 2,

                    yy

                ),

                line,

                fill=theme["text"],

                font=layout.body_font

            )

            yy += 34

    # ---------------------------------
    # Footer
    # ---------------------------------

    layout.draw_footer()

    layout.save(output_path)