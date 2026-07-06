from moviepy.editor import ImageClip

def _set_duration(clip, duration):
    if hasattr(clip, 'with_duration'):
        return clip.with_duration(duration)
    if hasattr(clip, 'set_duration'):
        return clip.set_duration(duration)
    clip.duration = duration
    return clip


class AnimationEngine:

    def __init__(self):
        self.fade_duration = 0.6
        self.width = 1280
        self.height = 720

    # ---------------------------------
    # Fade (just basic clip, transitions handle fade)
    # ---------------------------------
    def fade(self, image_path, duration):
        clip = ImageClip(image_path)
        return _set_duration(clip, duration)

    # ---------------------------------
    # Ken Burns Zoom In
    # ---------------------------------
    def zoom_in(self, image_path, duration):
        clip = ImageClip(image_path)
        # Slow zoom in: start at 1.0x, grow 3% per second
        animated = clip.resize(lambda t: 1.0 + 0.02 * t)
        return _set_duration(animated, duration)

    # ---------------------------------
    # Ken Burns Zoom Out
    # ---------------------------------
    def zoom_out(self, image_path, duration):
        clip = ImageClip(image_path)
        # Slow zoom out: start at 1.1x, shrink down
        animated = clip.resize(lambda t: 1.1 - 0.02 * t)
        return _set_duration(animated, duration)

    # ---------------------------------
    # Pan Left (move camera left = shift image right)
    # ---------------------------------
    def pan_left(self, image_path, duration):
        clip = ImageClip(image_path)
        # Resize slightly larger, then shift X from left to right
        resized = clip.resize(height=int(self.height * 1.1))
        animated = resized.set_position(lambda t: (int(-0.1 * self.width + (0.1 * self.width * (t / duration))), 'center'))
        return _set_duration(animated, duration)

    # ---------------------------------
    # Pan Right (move camera right = shift image left)
    # ---------------------------------
    def pan_right(self, image_path, duration):
        clip = ImageClip(image_path)
        # Resize slightly larger, then shift X from right to left
        resized = clip.resize(height=int(self.height * 1.1))
        animated = resized.set_position(lambda t: (int(-0.1 * self.width * (t / duration)), 'center'))
        return _set_duration(animated, duration)

    # ---------------------------------
    # Gentle Pulse (grow and shrink)
    # ---------------------------------
    def pulse(self, image_path, duration):
        clip = ImageClip(image_path)
        # Gentle scale oscillation
        import math
        animated = clip.resize(lambda t: 1.0 + 0.025 * (1 + math.sin(2 * math.pi * t / 4)) / 2)
        return _set_duration(animated, duration)

    # ---------------------------------
    # Animation Router
    # ---------------------------------
    def animate(self, image_path, duration, animation="zoom_in"):
        animation = animation.lower().strip()

        if animation == "fade":
            return self.fade(image_path, duration)
        elif animation == "zoom_out":
            return self.zoom_out(image_path, duration)
        elif animation == "pan_left":
            return self.pan_left(image_path, duration)
        elif animation == "pan_right":
            return self.pan_right(image_path, duration)
        elif animation == "pulse":
            return self.pulse(image_path, duration)
        else:
            return self.zoom_in(image_path, duration)