"""LSB Matching Revisited, J. Mielikainen, 2006 (01_lsb_matching_revisited)."""

import numpy as np

from algorithm_base import ChannelwiseAlgorithm, Parameter


def pixel_relation(first, second):
    """f(a, b) = LSB(floor(a / 2) + b); works on numbers and arrays."""
    return ((first >> 1) + second) & 1


def pixel_pairs(pixel_count, key):
    """Pseudo-random pixel order (key = seed) split into disjoint pairs."""
    order = np.random.default_rng(key).permutation(pixel_count)
    pair_count = pixel_count // 2
    return order[0:2 * pair_count:2], order[1:2 * pair_count:2]


class LsbMatchingRevisited(ChannelwiseAlgorithm):
    name = "LSB Matching Revisited (LSBMR)"
    tab_title = "LSBMR"
    parameters = (Parameter("key", "Klucz", default=123, minimum=0, maximum=999999),)

    def embed_channel(self, channel, bits, key):
        pixels = channel.ravel().astype(np.int16)  # int16 so that ±1 does not wrap uint8
        first_indices, second_indices = pixel_pairs(pixels.size, key)
        bit_count = min(len(bits), 2 * len(first_indices))
        padded_bits = list(bits[:bit_count]) + [0] * (bit_count % 2)

        marked = pixels.copy()
        balance = {0: 0, 1: 0}  # sum of changes in the regions of even and odd values

        def step(value):
            """Direction ±1 that reduces |balance| of the value's region."""
            if value == 0:
                return 1
            if value == 255:
                return -1
            return 1 if balance[value & 1] <= 0 else -1

        for pair_index in range(len(padded_bits) // 2):
            i, j = first_indices[pair_index], second_indices[pair_index]
            first, second = int(pixels[i]), int(pixels[j])
            first_bit, second_bit = padded_bits[2 * pair_index:2 * pair_index + 2]
            new_first, new_second = first, second

            if (first & 1) != first_bit:
                # first ± 1 gives the right LSB, the choice of direction sets the relation
                candidates = [value for value in (first - 1, first + 1) if 0 <= value <= 255]
                matching = [value for value in candidates if pixel_relation(value, second) == second_bit]
                if matching:
                    new_first = matching[0]
                else:  # range edge: also adjust the second pixel
                    new_first = candidates[0]
                    new_second = second + step(second)
            elif pixel_relation(first, second) != second_bit:
                new_second = second + step(second)  # any change by 1 flips the relation

            marked[i], marked[j] = new_first, new_second
            balance[first & 1] += new_first - first
            balance[second & 1] += new_second - second

        info = {"key": key, "bit_count": bit_count}
        return marked.reshape(channel.shape).astype(np.uint8), bit_count, info

    def extract_channel(self, marked_channel, channel_info):
        pixels = marked_channel.ravel().astype(np.int16)
        first_indices, second_indices = pixel_pairs(pixels.size, channel_info["key"])
        pair_count = (channel_info["bit_count"] + 1) // 2
        first, second = pixels[first_indices[:pair_count]], pixels[second_indices[:pair_count]]
        bits = np.empty(2 * pair_count, dtype=np.uint8)
        bits[0::2], bits[1::2] = first & 1, pixel_relation(first, second)
        return bits[:channel_info["bit_count"]].tolist(), None
