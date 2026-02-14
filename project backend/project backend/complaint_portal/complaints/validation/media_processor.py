from threading import Thread
from .media_validator import validate_media
from django.conf import settings
import os


def process_media_background(complaint):
    try:
        file_path = os.path.join(settings.MEDIA_ROOT, complaint.media_url)

        result = validate_media(file_path)

        complaint.media_phash = (
    result.get("phash")
    or result.get("image_phash")
    or result.get("video_phash")
    or result.get("audio_phash")
)

        complaint.flag = "valid" if result["valid"] else "invalid"
        
        complaint.save(update_fields=["flag", "media_phash"])

    except Exception as e:
        print("ERROR:", e)
        complaint.flag = "error"
        complaint.save(update_fields=["flag"])



def start_media_processing(complaint):
    Thread(
        target=process_media_background,
        args=(complaint,),
        daemon=True
    ).start()
