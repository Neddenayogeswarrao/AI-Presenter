from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

WIDTH = 1280
HEIGHT = 720
SHIFT_X = 340  # Presenter zone width (left margin)
SCALE_X = 860.0 / 1280.0  # Scales coordinates to fit in the remaining 860px (x: 340 to 1200)

def shift_x(x):
    return int(SHIFT_X + x * SCALE_X)


class CoordinateShifter:
    """
    PIL ImageDraw wrapper that maps full 1280px layouts into the 860px right column.
    Ensures zero clipping or cut-off elements.
    """
    def __init__(self, draw):
        self._draw = draw

    def __getattr__(self, name):
        return getattr(self._draw, name)

    def text(self, xy, text, *args, **kwargs):
        x, y = xy
        return self._draw.text((shift_x(x), y), text, *args, **kwargs)

    def rounded_rectangle(self, xy, *args, **kwargs):
        fill = kwargs.get("fill")
        outline = kwargs.get("outline")
        # Strip card panels / presentation outlines to keep it as an animated background explainer
        if fill in ((255, 255, 255), (248, 249, 252), (248, 250, 252)) or outline == (220, 220, 220):
            return None
        if isinstance(xy, (list, tuple)):
            if len(xy) == 4:
                x0, y0, x1, y1 = xy
                xy = (shift_x(x0), y0, shift_x(x1), y1)
            elif len(xy) == 2 and isinstance(xy[0], (list, tuple)):
                p0, p1 = xy
                xy = ((shift_x(p0[0]), p0[1]), (shift_x(p1[0]), p1[1]))
        return self._draw.rounded_rectangle(xy, *args, **kwargs)

    def rectangle(self, xy, *args, **kwargs):
        fill = kwargs.get("fill")
        outline = kwargs.get("outline")
        # Strip container shapes
        if fill in ((255, 255, 255), (248, 249, 252), (248, 250, 252)) or outline == (220, 220, 220):
            return None
        if isinstance(xy, (list, tuple)):
            if len(xy) == 4:
                x0, y0, x1, y1 = xy
                xy = (shift_x(x0), y0, shift_x(x1), y1)
            elif len(xy) == 2 and isinstance(xy[0], (list, tuple)):
                p0, p1 = xy
                xy = ((shift_x(p0[0]), p0[1]), (shift_x(p1[0]), p1[1]))
        return self._draw.rectangle(xy, *args, **kwargs)

    def line(self, xy, *args, **kwargs):
        if isinstance(xy, (list, tuple)):
            if len(xy) == 4 and all(isinstance(i, (int, float)) for i in xy):
                x0, y0, x1, y1 = xy
                xy = (shift_x(x0), y0, shift_x(x1), y1)
            else:
                shifted = []
                for item in xy:
                    if isinstance(item, (list, tuple)):
                        shifted.append((shift_x(item[0]), item[1]))
                    else:
                        shifted.append(item)
                xy = shifted
        return self._draw.line(xy, *args, **kwargs)


class BaseLayout:

    def __init__(self, theme):
        self.theme = theme
        self.image = Image.new("RGB", (WIDTH, HEIGHT), theme["background"])
        
        self.raw_draw = ImageDraw.Draw(self.image)
        self.draw = CoordinateShifter(self.raw_draw)

        # Scaled down slightly to fit the narrower slide content area
        self.title_font = self.load_font(44, True)
        self.subtitle_font = self.load_font(28)
        self.body_font = self.load_font(22)
        self.small_font = self.load_font(18)

    def load_font(self, size, bold=False):
        fonts = [
            "arialbd.ttf" if bold else "arial.ttf",
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"
        ]
        for font in fonts:
            try:
                return ImageFont.truetype(font, size)
            except:
                pass
        return ImageFont.load_default()

    def draw_header(self):
        # Disabled headers to make it a clean explainer video
        pass

    def draw_footer(self):
        # Disabled footers to make it a clean explainer video
        pass

    def draw_title(self, title):
        self.draw.text(
            (70, 55),
            title,
            fill=self.theme["title"],
            font=self.title_font
        )

    def draw_subtitle(self, subtitle):
        y = 140
        lines = textwrap.wrap(subtitle, width=45)
        for line in lines:
            self.draw.text(
                (70, y),
                line,
                fill=(90, 90, 90),
                font=self.subtitle_font
            )
            y += 38
        return y

    def draw_card(self, x, y, w, h, radius=20):
        # Disabled backgrounds for images
        pass

    def draw_wrapped_text(self, text, x, y, width=45, font=None, fill=None, line_spacing=38):
        if font is None:
            font = self.body_font
        if fill is None:
            fill = self.theme["text"]
        lines = textwrap.wrap(text, width=width)
        for line in lines:
            self.draw.text((x, y), line, fill=fill, font=font)
            y += line_spacing
        return y

    def draw_bullets(self, bullets, x, y, width=42):
        for bullet in bullets:
            lines = textwrap.wrap(bullet, width=width)
            first = True
            for line in lines:
                prefix = "• " if first else "   "
                self.draw.text(
                    (x, y),
                    prefix + line,
                    fill=self.theme["text"],
                    font=self.body_font
                )
                y += 36
                first = False
            y += 15
        return y

    def draw_image(self, image_path, x, y, w=420, h=420):
        # We do not draw cards outline anymore, just the image
        if image_path and os.path.exists(image_path):
            try:
                # Scale width dynamically
                new_w = int(w * SCALE_X)
                img = Image.open(image_path)
                img.thumbnail((new_w - 20, h - 20))
                
                px = shift_x(x) + (new_w - img.width) // 2
                py = y + (h - img.height) // 2
                self.image.paste(img, (px, py))
                return
            except Exception:
                pass
        self.draw.text(
            (x + 120, y + 180),
            "IMAGE",
            fill=(150, 150, 150),
            font=self.body_font
        )

    def draw_divider(self, x, y, w=500):
        self.draw.rounded_rectangle(
            (x, y, x + w, y + 5),
            radius=3,
            fill=self.theme["accent"]
        )

    def draw_caption(self, caption, x, y, width=30):
        return self.draw_wrapped_text(
            caption,
            x,
            y,
            width=width,
            font=self.small_font,
            fill=(120, 120, 120),
            line_spacing=24
        )

    def save(self, output_path):
        folder = os.path.dirname(output_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self.image.save(output_path, quality=95)