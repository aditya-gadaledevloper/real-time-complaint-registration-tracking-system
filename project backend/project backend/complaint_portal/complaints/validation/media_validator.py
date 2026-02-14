import os
from .image_validator import validate_image
from .video_validator import validate_video
from .audio_validator import validate_audio


def validate_media(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext in [".jpg", ".jpeg", ".png", ".bmp", ".webp"]:
        return validate_image(file_path)

    if ext in [".mp4", ".avi", ".mov", ".mkv", ".webm"]:
        return validate_video(file_path)

    if ext in [".wav", ".mp3", ".aac", ".flac", ".ogg", ".m4a"]:
        return validate_audio(file_path)

    return {"valid": False, "reason": "unsupported_format"}
