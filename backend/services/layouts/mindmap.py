from services.layouts.base_layout import BaseLayout


def render(scene, theme, output_path):

    layout = BaseLayout(theme)

    layout.draw_header()

    title = scene["title"]

    layout.draw_title(title)

    center_x = 640
    center_y = 320

    layout.draw.ellipse(

        (560, 260, 720, 380),

        fill=theme["accent"]

    )

    layout.draw.text(

        (590, 310),

        title,

        fill="white",

        font=layout.body_font

    )

    bullets = scene.get("bullets", [])

    positions = [

        (220,120),

        (980,120),

        (220,500),

        (980,500),

        (640,550)

    ]

    for i, bullet in enumerate(bullets[:5]):

        x, y = positions[i]

        layout.draw.line(

            (640,320,x+50,y+20),

            fill=theme["accent"],

            width=3

        )

        layout.draw.rounded_rectangle(

            (x,y,x+180,y+60),

            radius=10,

            fill=(255,255,255)

        )

        layout.draw.text(

            (x+10,y+18),

            bullet,

            fill=theme["text"],

            font=layout.small_font

        )

    layout.draw_footer()

    layout.save(output_path)