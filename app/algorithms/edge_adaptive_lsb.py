"""Edge adaptive LSB matching revisited, Luo et al., 2010 (05_edge_adaptive_lsb)."""

import numpy as np

from algorithm_base import ChannelwiseAlgorithm

MAX_THRESHOLD = 31
ALL_FIRST, ALL_SECOND = np.meshgrid(np.arange(256), np.arange(256), indexing="ij")


def split_into_pairs(channel):
    flat = channel.ravel().astype(np.int16)
    return flat[:len(flat) // 2 * 2].reshape(-1, 2)


def pixel_relation(first, second):
    return ((first // 2) + second) % 2


def find_threshold(pairs, bit_count):
    """Largest threshold for which the pairs with difference >= threshold can hide all bits."""
    differences = np.abs(pairs[:, 0] - pairs[:, 1])
    for threshold in range(MAX_THRESHOLD, -1, -1):
        if 2 * np.sum(differences >= threshold) >= bit_count:
            return threshold
    return 0


def embed_pair(first, second, bits, threshold, rng):
    first_bit, second_bit = bits
    new_first, new_second = first, second

    if first % 2 == first_bit:
        if pixel_relation(first, second) != second_bit:
            new_second = second + int(rng.choice([-1, 1]))
    elif pixel_relation(first - 1, second) == second_bit:
        new_first = first - 1
    else:
        new_first = first + 1

    if 0 <= new_first <= 255 and 0 <= new_second <= 255 and abs(new_first - new_second) >= threshold:
        return new_first, new_second

    # readjust: closest valid pair that hides the same bits
    is_valid = (
        (ALL_FIRST % 2 == first_bit)
        & (pixel_relation(ALL_FIRST, ALL_SECOND) == second_bit)
        & (np.abs(ALL_FIRST - ALL_SECOND) >= threshold)
    )
    distance = (np.abs(ALL_FIRST - first) + np.abs(ALL_SECOND - second)).astype(float)
    distance[~is_valid] = np.inf
    new_first, new_second = np.unravel_index(np.argmin(distance), distance.shape)
    return int(new_first), int(new_second)


class EdgeAdaptiveLsb(ChannelwiseAlgorithm):
    name = "Edge Adaptive LSB Matching Revisited"
    tab_title = "Edge-adaptive"

    def embed_channel(self, channel, bits):
        rng = np.random.default_rng()
        pairs = split_into_pairs(channel)
        bit_count = min(len(bits), 2 * len(pairs))
        threshold = find_threshold(pairs, bit_count)
        padded_bits = list(bits[:bit_count]) + [0] * (bit_count % 2)

        marked_pairs = pairs.copy()
        embedded_count = 0
        for pair_index, (first, second) in enumerate(pairs.tolist()):
            if embedded_count >= len(padded_bits):
                break
            if abs(first - second) >= threshold:
                bits_to_hide = padded_bits[embedded_count:embedded_count + 2]
                marked_pairs[pair_index] = embed_pair(first, second, bits_to_hide, threshold, rng)
                embedded_count += 2

        marked = channel.ravel().copy()
        marked[:marked_pairs.size] = marked_pairs.ravel()
        info = {"T": threshold, "bit_count": bit_count}
        return marked.reshape(channel.shape), bit_count, info

    def extract_channel(self, marked_channel, channel_info):
        bit_count = channel_info["bit_count"]
        bits = []
        for first, second in split_into_pairs(marked_channel).tolist():
            if len(bits) >= bit_count:
                break
            if abs(first - second) >= channel_info["T"]:
                bits += [first % 2, pixel_relation(first, second)]
        return bits[:bit_count], None
