import librosa
import numpy as np
from scipy.fftpack import dct


# ================================
# Audio Feature Extractors
# ================================

def silence_ratio(y, threshold=0.01):
    silent = np.sum(np.abs(y) < threshold)
    return silent / len(y)


def rms_energy(y):
    return float(np.sqrt(np.mean(y ** 2)))


def clipping_ratio(y, clip_threshold=0.98):
    clipped = np.sum(np.abs(y) > clip_threshold)
    return clipped / len(y)


def spectral_entropy(y):
    S = np.abs(librosa.stft(y))
    psd = S ** 2
    psd_norm = psd / np.sum(psd, axis=0, keepdims=True)
    entropy = -np.sum(psd_norm * np.log2(psd_norm + 1e-10), axis=0)
    return float(np.mean(entropy))


# ================================
# Audio pHash
# ================================

def audio_phash(y, sr, hash_size=16):
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=40)
    dct_mfcc = dct(mfcc, axis=0, norm='ortho')
    avg = np.mean(dct_mfcc[:hash_size], axis=1)
    bits = avg > np.median(avg)
    return ''.join('1' if b else '0' for b in bits)


# ================================
# Main Analyzer
# ================================

def analyze_audio(audio_path):
    try:
        y, sr = librosa.load(audio_path, sr=None)
    except Exception:
        return {"valid": False, "reason": "load_failed"}

    if y is None or len(y) < sr:
        return {"valid": False, "reason": "too_short"}

    sil_ratio = silence_ratio(y)
    rms = rms_energy(y)
    clip_ratio = clipping_ratio(y)
    entropy = spectral_entropy(y)
    phash = audio_phash(y, sr)

    return {
        "valid": True,
        "silence_ratio": sil_ratio,
        "rms_energy": rms,
        "clipping_ratio": clip_ratio,
        "spectral_entropy": entropy,
        "audio_phash": phash
    }


# ================================
# Decision Logic
# ================================

def is_bad_audio(result):
    if not result.get("valid", False):
        return True, "Unreadable / corrupted audio"

    if result["silence_ratio"] > 0.60:
        return True, f"Mostly silent ({result['silence_ratio']:.2f})"

    if result["rms_energy"] < 0.01:
        return True, "Too quiet"

    if result["clipping_ratio"] > 0.05:
        return True, "Distorted / clipped"

    if result["spectral_entropy"] > 8:
        return True, "Excessive noise"

    return False, "Audio quality acceptable"


# ================================
# Unified Django Entry
# ================================

def validate_audio(audio_path):
    """
    Main function to be called from Django.

    Returns:
        dict:
            valid: bool
            reason: str
            phash: str or None
            metrics: dict
    """
    metrics = analyze_audio(audio_path)
    bad, reason = is_bad_audio(metrics)

    return {
        "valid": not bad,
        "reason": reason,
        "phash": metrics.get("audio_phash"),
        "metrics": metrics
    }
