"""KSX-LSB (Key-Scrambled XOR LSB), image hidden inside an image (06_KSX-LSB)."""

import numpy as np
from skimage.transform import resize

from algorithm_base import Algorithm, CapacityError, Embedding, Extraction, Parameter

HEADER_BITS = 32  # height and width of the secret (2 x uint16)


def key_streams(chunk_count, k, key):
    """Permutation of the chunks and XOR mask (k bits per chunk), both derived from the key."""
    rng = np.random.default_rng(key)
    permutation = rng.permutation(chunk_count)
    mask = rng.integers(0, 2 ** k, size=chunk_count, dtype=np.uint8)
    return permutation, mask


def fit_secret(secret, capacity_bits):
    """Shrink the secret (keeping proportions) until it fits; otherwise return it unchanged."""
    height, width = secret.shape[:2]
    bits_per_pixel = 8 * (1 if secret.ndim == 2 else secret.shape[2])
    scale = min(1.0, np.sqrt(capacity_bits / (bits_per_pixel * height * width)))
    if scale == 1.0:
        return secret.copy()
    new_size = (int(height * scale), int(width * scale))
    if 0 in new_size:
        raise CapacityError("Obraz nośny jest zbyt mały, by ukryć w nim jakikolwiek obraz.")
    resized = resize(secret, new_size + secret.shape[2:], anti_aliasing=True, preserve_range=True)
    return np.clip(np.round(resized), 0, 255).astype(np.uint8)


class KsxLsb(Algorithm):
    name = "KSX-LSB (obraz w obrazie)"
    tab_title = "KSX-LSB"
    payload_kind = "image"
    parameters = (
        Parameter("key", "Klucz", default=2026, minimum=0, maximum=999999),
        Parameter("k", "Liczba bitów k", default=2, minimum=1, maximum=4),
    )

    def embed(self, cover, payload, key, k):
        chunk_count = cover.size
        secret = fit_secret(payload, chunk_count * k - HEADER_BITS)
        header = np.array(secret.shape[:2], dtype=">u2").view(np.uint8)
        bits = np.unpackbits(np.concatenate([header, secret.reshape(-1)]))
        bits = np.pad(bits, (0, chunk_count * k - bits.size))
        weights = 1 << np.arange(k - 1, -1, -1)
        chunks = (bits.reshape(chunk_count, k) * weights).sum(axis=1).astype(np.uint8)

        permutation, mask = key_streams(chunk_count, k, key)
        scrambled = np.empty_like(chunks)
        scrambled[permutation] = chunks
        scrambled ^= mask

        keep = np.uint8((0xFF << k) & 0xFF)
        stego = ((cover.reshape(-1) & keep) | scrambled).reshape(cover.shape)
        side_info = {"key": key, "k": k, "secret_channels": 1 if secret.ndim == 2 else 3}
        return Embedding(stego, side_info, secret)

    def extract(self, stego, side_info):
        key, k, channel_count = side_info["key"], side_info["k"], side_info["secret_channels"]
        permutation, mask = key_streams(stego.size, k, key)
        chunks = ((stego.reshape(-1) & np.uint8(2 ** k - 1)) ^ mask)[permutation]
        shifts = np.arange(k - 1, -1, -1)
        bits = ((chunks[:, None] >> shifts) & 1).astype(np.uint8).reshape(-1)

        height, width = (int(value) for value in np.packbits(bits[:HEADER_BITS]).view(">u2"))
        needed = HEADER_BITS + height * width * channel_count * 8
        if height == 0 or width == 0 or needed > bits.size:
            raise ValueError("Nie znaleziono ukrytego obrazu (zły klucz lub k).")
        shape = (height, width) if channel_count == 1 else (height, width, channel_count)
        return Extraction(np.packbits(bits[HEADER_BITS:needed]).reshape(shape))
