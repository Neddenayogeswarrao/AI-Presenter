"""
Professional Video Service

Presentation
        ↓
Slides
        ↓
Animations
        ↓
Timeline
        ↓
MoviePy
        ↓
Video
"""

import os
from moviepy.editor import AudioFileClip, VideoFileClip, CompositeVideoClip


def _set_duration(clip, duration):
    if hasattr(clip, 'with_duration'):
        return clip.with_duration(duration)
    if hasattr(clip, 'set_duration'):
        return clip.set_duration(duration)
    clip.duration = duration
    return clip


def _set_position(clip, position):
    if hasattr(clip, 'with_position'):
        return clip.with_position(position)
    if hasattr(clip, 'set_position'):
        return clip.set_position(position)
    clip.pos = position
    return clip


def _attach_audio(clip, audio):
    if hasattr(clip, 'with_audio'):
        return clip.with_audio(audio)
    if hasattr(clip, 'set_audio'):
        return clip.set_audio(audio)
    clip.audio = audio
    return clip


def _resize_clip(clip, width):
    if hasattr(clip, 'resized'):
        return clip.resized(width=width)
    if hasattr(clip, 'resize'):
        return clip.resize(width=width)
    return clip


def concatenate_videoclips(clips, padding=0.5):
    if not clips:
        raise ValueError("No clips to concatenate")

    # Shift start times sequentially with overlap (crossfade)
    shifted = []
    current_start = 0.0
    for i, c in enumerate(clips):
        if i == 0:
            try:
                c2 = c.set_start(0)
            except Exception:
                try:
                    c2 = c.with_start(0)
                except Exception:
                    setattr(c, 'start', 0)
                    c2 = c
            shifted.append(c2)
            current_start = float(getattr(c, 'duration', 0) or 0)
        else:
            start_time = max(0.0, current_start - padding)
            try:
                c2 = c.crossfadein(padding)
            except Exception:
                c2 = c
            
            try:
                c2 = c2.set_start(start_time)
            except Exception:
                try:
                    c2 = c2.with_start(start_time)
                except Exception:
                    setattr(c2, 'start', start_time)
            shifted.append(c2)
            current_start = start_time + float(getattr(c2, 'duration', 0) or 0)

    comp = CompositeVideoClip(shifted)
    comp.duration = current_start
    return comp


from services.video.slide_renderer import SlideRenderer
from services.animation.animation_engine import AnimationEngine
from services.timeline.timeline import build_timeline


class VideoService:

    def __init__(self):
        self.renderer = SlideRenderer()
        self.animator = AnimationEngine()

    def create_video(
        self,
        slides,
        output_path,
        avatar_path=None
    ):
        if not slides:
            raise Exception("No presentation slides found.")

        # 1. Render Slides
        slide_paths = self.renderer.render_presentation(slides)

        clips = []
        padding = 0.2  # Tiny padding for tight transition crossfades

        # 4. Build Slide Clips (All scenes use the universal motion graphics animation engine!)
        from services.animation.concept_animator import render_motion_graphics_clip
        from services.layouts.base_layout import BaseLayout

        for i, (slide, image_path) in enumerate(zip(slides, slide_paths)):
            audio_path = slide.get("audio_path")
            if not audio_path or not os.path.exists(audio_path):
                # Fallback if audio generation failed
                duration = 5.0
                slide_audio = None
            else:
                slide_audio = AudioFileClip(audio_path)
                duration = slide_audio.duration
                if i > 0:
                    duration += padding

            # Render slide as a dynamic motion graphics clip (lower FPS on Render cloud to compile faster)
            is_render = "RENDER" in os.environ
            fps = 6 if is_render else 8
            clip = render_motion_graphics_clip(slide, BaseLayout, self.renderer.theme, duration, fps=fps)

            if slide_audio:
                clip = _attach_audio(clip, slide_audio)
                
            clips.append(clip)

        # 5. Merge Slide Clips with Crossfades (MoviePy automatically merges audio tracks)
        final = concatenate_videoclips(clips, padding=padding)
        if final.audio:
            final.audio.fps = 44100

        # Helper to mix background music loop at a subtle volume (8%)
        def _add_bg_music(voice_audio, duration):
            bg_path = "outputs/bg_music.mp3"
            if os.path.exists(bg_path) and voice_audio:
                try:
                    from moviepy.editor import CompositeAudioClip
                    from moviepy.audio.fx.audio_loop import audio_loop
                    bg_music = AudioFileClip(bg_path)
                    # Loop/trim background track to match exact duration of narration
                    bg_clip = audio_loop(bg_music, duration=duration).volumex(0.08)
                    mixed = CompositeAudioClip([voice_audio, bg_clip])
                    mixed.fps = 44100
                    return mixed
                except Exception as e:
                    print("[WARNING] Failed to mix background music:", e)
            return voice_audio

        final_mixed_audio = _add_bg_music(final.audio, final.duration)

        # 6. Retrieve Avatar Clip (Enabled for realistic professor presentations)
        from services.avatar.avatar_generator import generate_avatar_clip
        avatar_clip = generate_avatar_clip(final_mixed_audio)
        is_greenscreen = True

        # 7. Apply Overlay & Write Output MP4 using speed presets
        if avatar_clip:
            try:
                if is_greenscreen:
                    from moviepy.video.fx.mask_color import mask_color
                    # Sample exact green screen backdrop color to key it out perfectly!
                    target_color = [34, 197, 94] # standard green
                    avatar_img_path = "outputs/images/scene_teacher_greenscreen_portrait.png"
                    if os.path.exists(avatar_img_path):
                        try:
                            from PIL import Image
                            img_temp = Image.open(avatar_img_path).convert("RGB")
                            target_color = list(img_temp.getpixel((5, 5)))
                            print("[INFO] Sampled chroma key color from avatar image:", target_color)
                        except Exception as e:
                            print("[WARNING] Failed to sample background color:", e)
                    avatar_clip = avatar_clip.fx(mask_color, color=target_color, thr=45, s=2)

                avatar_clip = _set_duration(avatar_clip, final.duration)
                avatar_clip = _resize_clip(avatar_clip, int(final.w * 0.25))
                avatar_clip = _set_position(avatar_clip, (10, final.h - avatar_clip.h - 10))

                composite = CompositeVideoClip([final, avatar_clip])
                composite = _attach_audio(composite, final_mixed_audio)
                if composite.audio:
                    composite.audio.fps = 44100
                composite = _set_duration(composite, final.duration)

                composite.write_videofile(
                    output_path,
                    fps=8,
                    codec="libx264",
                    audio_codec="aac",
                    threads=4,
                    preset="ultrafast"
                )
                
                # Write the aligned WAV audio track directly from the final edited timeline!
                audio_output_path = output_path.replace(".mp4", ".wav")
                composite.audio.write_audiofile(audio_output_path, fps=44100, logger=None)

                # Clean up clips
                avatar_clip.close()
                composite.close()
            except Exception as e:
                print("[ERROR] Failed to overlay avatar video:", e)
                is_render = "RENDER" in os.environ
                render_fps = 6 if is_render else 8
                render_threads = 1 if is_render else 4
                final = _attach_audio(final, final_mixed_audio)
                final.write_videofile(
                    output_path,
                    fps=render_fps,
                    codec="libx264",
                    audio_codec="aac",
                    threads=render_threads,
                    preset="ultrafast"
                )
                audio_output_path = output_path.replace(".mp4", ".wav")
                if final.audio:
                    final.audio.write_audiofile(audio_output_path, fps=44100, logger=None)
        else:
            # Standard video compile without avatar overlays
            is_render = "RENDER" in os.environ
            render_fps = 6 if is_render else 8
            render_threads = 1 if is_render else 4
            
            final = _attach_audio(final, final_mixed_audio)
            final.write_videofile(
                output_path,
                fps=render_fps,
                codec="libx264",
                audio_codec="aac",
                threads=render_threads,
                preset="ultrafast"
            )
            audio_output_path = output_path.replace(".mp4", ".wav")
            if final.audio:
                final.audio.write_audiofile(audio_output_path, fps=44100, logger=None)

        # Close all audio file clips to release handles on Windows
        for c in clips:
            if c.audio:
                c.audio.close()
            c.close()
        final.close()

        # Cleanup temporary slide audio files to keep project disk usage small
        for slide in slides:
            audio_p = slide.get("audio_path")
            if audio_p and os.path.exists(audio_p):
                try:
                    os.remove(audio_p)
                except Exception as cleanup_err:
                    print(f"[WARNING] Failed to remove temp audio {audio_p}: {cleanup_err}")

        print("===================================")
        print("[SUCCESS] Video Generated Successfully")
        print(output_path)
        print("===================================")


# Wrapper
_service = VideoService()

def create_video(
    slides,
    output_path,
    avatar_path=None,
):
    _service.create_video(
        slides,
        output_path,
        avatar_path=avatar_path
    )