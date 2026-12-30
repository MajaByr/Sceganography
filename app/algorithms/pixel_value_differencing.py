"""Pixel-value differencing with LSB replacement, Wu et al., 2004 (03_pixel_value_differencing)."""

from algorithm_base import ChannelwiseAlgorithm

DIVISION = 15  # difference threshold between smooth and edge blocks
RANGE_TABLE = ((0, 7), (8, 15), (16, 31), (32, 63), (64, 127), (128, 255))


def split_into_pairs(channel):
    flat = channel.ravel()
    return flat[:len(flat) // 2 * 2].reshape(-1, 2).tolist()


def find_range(difference):
    for lower_bound, upper_bound in RANGE_TABLE:
        if lower_bound <= difference <= upper_bound:
            return lower_bound, upper_bound


def count_hidden_bits(difference):
    if difference <= DIVISION:
        return 6
    lower_bound, upper_bound = find_range(difference)
    return (upper_bound - lower_bound + 1).bit_length() - 1


def bits_to_integer(bits):
    return int("".join(map(str, bits)), 2)


def integer_to_bits(value, bit_count):
    return [int(bit) for bit in format(value, f"0{bit_count}b")]


def embed_pair(first, second, bits):
    difference = abs(first - second)

    if difference <= DIVISION:
        # smooth block: replace 3 LSBs of each pixel
        new_first = (first & ~7) | bits_to_integer(bits[:3])
        new_second = (second & ~7) | bits_to_integer(bits[3:])
        # if the difference grew into the edge level, bring pixels back together
        if abs(new_first - new_second) > DIVISION:
            shift = 8 if new_first < new_second else -8
            new_first += shift
            new_second -= shift
        return new_first, new_second

    # edge block: move the difference to lower bound + secret number, inside the same range
    lower_bound, _ = find_range(difference)
    new_difference = lower_bound + bits_to_integer(bits)
    change = abs(new_difference - difference)
    rounded_up, rounded_down = (change + 1) // 2, change // 2
    is_first_larger = first >= second
    difference_grows = new_difference > difference

    if is_first_larger and difference_grows:
        return first + rounded_up, second - rounded_down
    if difference_grows:
        return first - rounded_down, second + rounded_up
    if is_first_larger:
        return first - rounded_up, second + rounded_down
    return first + rounded_up, second - rounded_down


def extract_pair(first, second):
    difference = abs(first - second)
    if difference <= DIVISION:
        return integer_to_bits(first & 7, 3) + integer_to_bits(second & 7, 3)
    lower_bound, _ = find_range(difference)
    return integer_to_bits(difference - lower_bound, count_hidden_bits(difference))


class PixelValueDifferencing(ChannelwiseAlgorithm):
    name = "Pixel-Value Differencing + LSB (PVD)"
    tab_title = "PVD"

    def embed_channel(self, channel, bits):
        marked = channel.ravel().copy()
        skipped_pairs = []
        embedded_count = 0

        for pair_index, (first, second) in enumerate(split_into_pairs(channel)):
            if embedded_count >= len(bits):
                break
            capacity = count_hidden_bits(abs(first - second))
            block_bits = list(bits[embedded_count:embedded_count + capacity])
            block_bits += [0] * (capacity - len(block_bits))
            new_first, new_second = embed_pair(first, second, block_bits)

            if 0 <= new_first <= 255 and 0 <= new_second <= 255:
                marked[2 * pair_index:2 * pair_index + 2] = new_first, new_second
                embedded_count += capacity
            else:
                skipped_pairs.append(pair_index)

        bit_count = min(embedded_count, len(bits))
        info = {"skipped": skipped_pairs, "bit_count": bit_count}
        return marked.reshape(channel.shape), bit_count, info

    def extract_channel(self, marked_channel, channel_info):
        skipped_pairs = set(channel_info["skipped"])
        bit_count = channel_info["bit_count"]
        bits = []
        for pair_index, (first, second) in enumerate(split_into_pairs(marked_channel)):
            if len(bits) >= bit_count:
                break
            if pair_index not in skipped_pairs:
                bits += extract_pair(first, second)
        return bits[:bit_count], None
