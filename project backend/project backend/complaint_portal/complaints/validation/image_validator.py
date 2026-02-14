import cv2
import numpy as np
from PIL import Image
from skimage.measure import shannon_entropy
import imagehash
import os


# ---------- Quality Detection Functions ----------

def is_garbage_image(path: str) -> bool:
    try:
        img = Image.open(path)
        img.verify()
        return False
    except Exception:
        return True


def is_blank_image(path: str,
                   threshold_std: float = 3.0,
                   entropy_threshold: float = 1.5) -> bool:
    try:
        img = np.array(Image.open(path).convert("L"))
    except Exception:
        return True

    _, std = cv2.meanStdDev(img)
    ent = shannon_entropy(img)
    return std < threshold_std or ent < entropy_threshold


def is_noise_image(path: str) -> bool:
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        return True

    img = cv2.equalizeHist(img)

    lap_var = cv2.Laplacian(img, cv2.CV_64F).var()
    ent = shannon_entropy(img)
    edges = cv2.Canny(img, 50, 150)
    edge_density = np.sum(edges > 0) / edges.size
    blur_detect = cv2.Laplacian(cv2.GaussianBlur(img, (3, 3), 0), cv2.CV_64F).var()

    # 1️ Flat / blank
    if ent < 1.5 and lap_var < 10:
        return True

    # 2️ Excessive random noise
    if edge_density > 0.28 and lap_var > 800:
        return True

    # 3️ Too blurry / meaningless
    if blur_detect < 25 and edge_density < 0.03:
        return True

    return False


# ---------- pHash ----------

def compute_phash_image(path: str, hash_size: int = 8) -> str:
    try:
        h = imagehash.phash(Image.open(path), hash_size=hash_size)
        return str(h)
    except Exception:
        return None


# ---------- Main Analyzer ----------

def analyze_image(path: str) -> dict:
    """
    Returns:
        {
            valid: bool,
            reason: str,
            image_phash: str or None
        }
    """
    if not os.path.exists(path):
        return {"valid": False, "reason": "file_not_found", "image_phash": None}

    if is_garbage_image(path):
        return {"valid": False, "reason": "garbage", "image_phash": None}

    if is_blank_image(path):
        return {"valid": False, "reason": "blank", "image_phash": None}

    if is_noise_image(path):
        return {"valid": False, "reason": "noise", "image_phash": None}

    phash = compute_phash_image(path)

    if not phash:
        return {"valid": False, "reason": "hash_failed", "image_phash": None}

    return {
        "valid": True,
        "reason": "valid",
        "image_phash": phash
    }

def validate_image(path: str):
    result = analyze_image(path)

    return {
        "valid": result["valid"],
        "reason": result["reason"],
        "phash": result.get("image_phash")
    }

# ---------- Final Decision ----------

def is_bad_image(result: dict):
    if not result.get("valid", False):
        return True, result.get("reason", "invalid")

    return False, "OK"
