import cv2
import numpy as np
import imagehash
from PIL import Image


# ================================
# Frame Quality Metrics
# ================================

def is_blank_frame(frame, threshold=10):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return np.mean(gray) < threshold


def blur_score(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(gray, cv2.CV_64F).var()


def noise_score(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    noise = np.std(gray - cv2.GaussianBlur(gray, (5, 5), 0))
    return noise


def frame_phash(frame):
    pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    return imagehash.phash(pil)


# ================================
# pHash Aggregation
# ================================

def aggregate_hashes(hashes):
    arr = np.array([h.hash for h in hashes], dtype=np.uint8)
    median = np.median(arr, axis=0)
    final = median > 0.5
    return imagehash.ImageHash(final)


# ================================
# Video Analyzer
# ================================

def analyze_video(video_path, frame_skip=10):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return {"valid": False, "reason": "cannot_open"}

    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    blank_frames = 0
    blurry_frames = 0
    noisy_frames = 0
    freeze_count = 0
    hashes = []

    prev_frame = None

    for i in range(0, total, frame_skip):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ret, frame = cap.read()
        if not ret:
            continue

        if is_blank_frame(frame):
            blank_frames += 1

        if blur_score(frame) < 80:
            blurry_frames += 1

        if noise_score(frame) > 25:
            noisy_frames += 1

        if prev_frame is not None:
            diff = cv2.absdiff(prev_frame, frame)
            if np.mean(diff) < 1:
                freeze_count += 1

        prev_frame = frame
        hashes.append(frame_phash(frame))

    cap.release()

    if not hashes:
        return {"valid": False, "reason": "no_frames"}

    video_hash = aggregate_hashes(hashes)

    return {
        "valid": True,
        "blank_ratio": blank_frames / len(hashes),
        "blur_ratio": blurry_frames / len(hashes),
        "noise_ratio": noisy_frames / len(hashes),
        "freeze_ratio": freeze_count / len(hashes),
        "video_phash": str(video_hash)
    }


# ================================
# Final Decision Logic
# ================================

def is_bad_video(result):
    if not result.get("valid", False):
        return True, "Unreadable / corrupted video"

    blank = result["blank_ratio"]
    blur = result["blur_ratio"]
    noise = result["noise_ratio"]
    freeze = result["freeze_ratio"]
    phash = result["video_phash"]

    if blank > 0.30:
        return True, f"Too many blank frames ({blank:.2f})"

    if blur > 0.65:
        return True, f"Too blurry ({blur:.2f})"

    if freeze > 0.40:
        return True, f"Frozen video ({freeze:.2f})"

    if phash == "0000000000000000":
        return True, "Visually empty video"

    if noise > 0.60:
        return True, f"Excessive noise ({noise:.2f})"

    return False, "Video quality acceptable"


# ================================
# Unified Django Entry
# ================================

def validate_video(video_path):
    """
    Main function to be called from Django.

    Returns:
        dict:
            valid: bool
            reason: str
            phash: str or None
            metrics: dict
    """
    metrics = analyze_video(video_path)
    bad, reason = is_bad_video(metrics)

    return {
        "valid": not bad,
        "reason": reason,
        "phash": metrics.get("video_phash"),
        "metrics": metrics
    }
