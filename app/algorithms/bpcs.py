"""BPCS steganography, Kawaguchi and Eason, 1998 (04_bpcs_steganography)."""

import struct

import numpy as np

from algorithm_base import Algorithm, CapacityError, Embedding, Extraction, Parameter

BLOCK = 8
MAX_BORDER = 2 * BLOCK * (BLOCK - 1)  # max. number of black-white changes in an 8x8 block
CHECKERBOARD = (np.indices((BLOCK, BLOCK)).sum(axis=0) % 2).astype(np.uint8)


def pbc_to_cgc(image):
    """Pure Binary Code -> Canonical Gray Code (element-wise)."""
    return image ^ (image >> 1)


def cgc_to_pbc(gray_code):
    binary = gray_code.copy()
    for shift in (1, 2, 4):
        binary ^= binary >> shift
    return binary


def with_channel_axis(image):
    return image[..., None] if image.ndim == 2 else image


def to_planes(image):
    """Image -> CGC bit-planes (8 * channels, H8, W8), cropped to multiples of 8."""
    image = with_channel_axis(image)
    height, width = image.shape[0] // BLOCK * BLOCK, image.shape[1] // BLOCK * BLOCK
    gray_code = pbc_to_cgc(image[:height, :width])
    bits = (gray_code[..., None] >> np.arange(8)) & 1
    return bits.transpose(2, 3, 0, 1).reshape(-1, height, width).astype(np.uint8)


def from_planes(planes, image):
    """Inverse of to_planes; the part outside the full blocks is copied from the original."""
    _, height, width = planes.shape
    weights = (1 << np.arange(8)).astype(np.uint8)[None, :, None, None]
    gray_code = (planes.reshape(-1, 8, height, width) * weights).sum(axis=1, dtype=np.uint8)
    result = with_channel_axis(image).copy()
    result[:height, :width] = cgc_to_pbc(gray_code.transpose(1, 2, 0))
    return result.reshape(image.shape)


def to_blocks(planes):
    """(P, H, W) -> (P, H/8, W/8, 8, 8)."""
    plane_count, height, width = planes.shape
    return planes.reshape(plane_count, height // BLOCK, BLOCK, width // BLOCK, BLOCK).transpose(0, 1, 3, 2, 4)


def from_blocks(blocks):
    plane_count, block_rows, block_columns = blocks.shape[:3]
    return blocks.transpose(0, 1, 3, 2, 4).reshape(plane_count, block_rows * BLOCK, block_columns * BLOCK)


def complexity(blocks):
    changes = (blocks[..., 1:] != blocks[..., :-1]).sum(axis=(-1, -2))
    changes += (blocks[..., 1:, :] != blocks[..., :-1, :]).sum(axis=(-1, -2))
    return changes / MAX_BORDER


def conjugate(blocks):
    return blocks ^ CHECKERBOARD


def bytes_to_blocks(data):
    data = data + bytes(-len(data) % 8)
    return np.unpackbits(np.frombuffer(data, np.uint8)).reshape(-1, BLOCK, BLOCK)


def blocks_to_bytes(blocks):
    return np.packbits(blocks.reshape(-1)).tobytes()


def whiten(blocks, key, salt):
    """XOR with a key-dependent pseudo-random stream (its own inverse)."""
    mask = np.random.default_rng([key, salt]).integers(0, 2, blocks.shape, dtype=np.uint8)
    return blocks ^ mask


def noise_positions(blocks, key, alpha0):
    """Noise-like blocks: least significant bits first, keyed random order within a bit level."""
    positions = np.argwhere(complexity(blocks) >= alpha0)
    positions = positions[np.random.default_rng([key, 2]).permutation(len(positions))]
    return positions[np.argsort(positions[:, 0] % 8, kind="stable")]


class Bpcs(Algorithm):
    name = "BPCS (Bit-Plane Complexity Segmentation)"
    tab_title = "BPCS"
    parameters = (
        Parameter("key", "Klucz", default=1234, minimum=0, maximum=999999),
        Parameter("alpha0", "Próg złożoności α0", default=0.3, minimum=0.0, maximum=0.5, kind=float),
    )

    def embed(self, cover, payload, key, alpha0):
        blocks = to_blocks(to_planes(cover))
        positions = noise_positions(blocks, key, alpha0)

        data_blocks = bytes_to_blocks(payload)
        block_count = len(data_blocks)
        is_simple = complexity(data_blocks) < alpha0
        data_blocks = np.where(is_simple[:, None, None], conjugate(data_blocks), data_blocks)
        conjugation_map = np.pad(is_simple.astype(np.uint8), (0, -block_count % 64)).reshape(-1, BLOCK, BLOCK)

        header = whiten(bytes_to_blocks(struct.pack("<Q", len(payload))), key, 0)
        conjugation_map = whiten(conjugation_map, key, 1)
        stream = np.concatenate([header, data_blocks, conjugation_map])

        if len(stream) > len(positions):
            raise CapacityError(
                f"Tekst się nie mieści: potrzeba {len(stream)} bloków szumowych, "
                f"ten obraz ma {len(positions)}."
            )
        if (complexity(np.concatenate([header, conjugation_map])) < alpha0).any():
            raise ValueError("Nagłówek lub mapa są zbyt proste - zmień klucz albo próg.")

        blocks[tuple(positions[:len(stream)].T)] = stream
        stego = from_planes(from_blocks(blocks), cover)
        return Embedding(stego, {"key": key, "alpha0": alpha0}, payload)

    def extract(self, stego, side_info):
        key, alpha0 = side_info["key"], side_info["alpha0"]
        blocks = to_blocks(to_planes(stego))
        positions = noise_positions(blocks, key, alpha0)
        if len(positions) == 0:
            raise ValueError("Obraz nie zawiera bloków szumowych.")

        def get(start, stop):
            return blocks[tuple(positions[start:stop].T)]

        length = struct.unpack("<Q", blocks_to_bytes(whiten(get(0, 1), key, 0)))[0]
        if length > len(positions) * BLOCK:
            raise ValueError("Brak danych albo zły klucz / próg.")

        count = -(-length // 8)
        conjugation_map = whiten(get(1 + count, 1 + count + -(-count // 64)), key, 1)
        is_conjugated = conjugation_map.reshape(-1)[:count].astype(bool)
        data_blocks = get(1, 1 + count)
        data_blocks = np.where(is_conjugated[:, None, None], conjugate(data_blocks), data_blocks)
        return Extraction(blocks_to_bytes(data_blocks)[:length])
