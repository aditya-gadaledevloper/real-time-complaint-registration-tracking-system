from imagehash import hex_to_hash


def hamming_distance(hash1, hash2):
    """
    Returns hamming distance between two hex pHashes
    """
    return hex_to_hash(hash1) - hex_to_hash(hash2)


def find_duplicate(existing_hashes, new_hash, threshold=7.5):
    """
    Checks whether new_hash is duplicate of any existing hashes.

    Returns:
        (bool, duplicate_hash, distance)
    """
    for h in existing_hashes:
        try:
            dist = hamming_distance(h, new_hash)
            if dist <= threshold:
                return True, h, dist
        except Exception:
            continue

    return False, None, None
