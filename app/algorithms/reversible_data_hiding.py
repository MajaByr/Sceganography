"""Reversible data hiding by histogram shifting, Ni et al., 2006 (02_reversible_data_hiding)."""

import numpy as np

from algorithm_base import ChannelwiseAlgorithm


class ReversibleDataHiding(ChannelwiseAlgorithm):
    name = "Reversible Data Hiding (przesuwanie histogramu)"
    tab_title = "Reversible"

    def embed_channel(self, channel, bits):
        original = channel.ravel().astype(np.int16)  # int16 so ±1 shifts can't overflow uint8
        histogram = np.bincount(channel.ravel(), minlength=256)
        peak_point, minimum_point = int(np.argmax(histogram)), int(np.argmin(histogram))
        direction = 1 if minimum_point > peak_point else -1
        marked = original.copy()

        # shift pixels between peak and minimum
        lower, upper = sorted((peak_point, minimum_point))
        marked[(original > lower) & (original < upper)] += direction

        # embed the bits at the peak positions
        peak_positions = np.flatnonzero(original == peak_point)
        bit_count = min(len(bits), len(peak_positions))
        marked[peak_positions[:bit_count]] += direction * np.asarray(bits[:bit_count], dtype=np.int16)

        info = {
            "peak": peak_point,
            "min": minimum_point,
            "overhead": np.flatnonzero(original == minimum_point),
            "bit_count": bit_count,
        }
        return marked.astype(np.uint8).reshape(channel.shape), bit_count, info

    def extract_channel(self, marked_channel, channel_info):
        peak_point, minimum_point = channel_info["peak"], channel_info["min"]
        overhead = channel_info["overhead"]
        direction = 1 if minimum_point > peak_point else -1
        marked = marked_channel.ravel().astype(np.int16)

        is_data_pixel = (marked == peak_point) | (marked == peak_point + direction)
        is_data_pixel[overhead] = False
        data_positions = np.flatnonzero(is_data_pixel)[:channel_info["bit_count"]]
        bits = (marked[data_positions] == peak_point + direction).astype(np.uint8)

        is_shifted = ((marked - peak_point) * direction > 0) & ((marked - minimum_point) * direction <= 0)
        marked[is_shifted] -= direction
        marked[overhead] = minimum_point
        return bits.tolist(), marked.astype(np.uint8).reshape(marked_channel.shape)
