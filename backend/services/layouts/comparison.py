from services.layouts.base_layout import BaseLayout
import textwrap


def render(scene, theme, output_path):

    layout = BaseLayout(theme)

    layout.draw_header()

    # ---------------------------------
    # Title
    # ---------------------------------

    layout.draw_title(

        scene.get("title", "Comparison")

    )

    # ---------------------------------
    # Subtitle
    # ---------------------------------

    subtitle = scene.get("subtitle", "")

    y = 140

    if subtitle:

        y = layout.draw_subtitle(subtitle)

    # ---------------------------------
    # Divider
    # ---------------------------------

    layout.draw_divider(70, y + 10, 1140)

    # ---------------------------------
    # Cards
    # ---------------------------------

    left_x = 70
    right_x = 670

    card_y = y + 40

    card_w = 520
    card_h = 470

    layout.draw_card(

        left_x,
        card_y,
        card_w,
        card_h

    )

    layout.draw_card(

        right_x,
        card_y,
        card_w,
        card_h

    )

    # ---------------------------------
    # Card Titles
    # ---------------------------------

    layout.draw.text(

        (left_x + 25, card_y + 20),

        "Concept A",

        fill=theme["accent"],

        font=layout.subtitle_font

    )

    layout.draw.text(

        (right_x + 25, card_y + 20),

        "Concept B",

        fill=theme["accent"],

        font=layout.subtitle_font

    )

    bullets = scene.get("bullets", [])

    left = bullets[:len(bullets)//2]

    right = bullets[len(bullets)//2:]

    yy = card_y + 80

    layout.draw_bullets(

        left,

        left_x + 25,

        yy,

        width=28

    )

    layout.draw_bullets(

        right,

        right_x + 25,

        yy,

        width=28

    )

    layout.draw_footer()

    layout.save(output_path)