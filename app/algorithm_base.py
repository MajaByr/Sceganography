"""Common interface of all steganographic algorithms and helpers for image channels.

An image is a uint8 array: (height, width) for grayscale, (height, width, 3) for RGB.
"""

from dataclasses import dataclass

import numpy as np


class CapacityError(ValueError):
    """The payload does not fit into the cover image."""


@dataclass(frozen=True)
class Parameter:
    name: str
    label: str
    default: float
    minimum: float
    maximum: float
    kind: type = int


@dataclass
class Embedding:
    stego: np.ndarray
    side_info: dict            # everything needed for extraction, besides the stego image
    hidden_payload: object     # what a correct extraction has to return


@dataclass
class Extraction:
    payload: object                          # bytes (text) or an image
    restored_cover: np.ndarray | None = None # only reversible methods


class Algorithm:
    name: str                  # full name shown above the results
    tab_title: str
    parameters: tuple[Parameter, ...] = ()
    payload_kind = "text"      # "text": payload is bytes, "image": payload is an image

    def embed(self, cover, payload, **parameters) -> Embedding:
        raise NotImplementedError

    def extract(self, stego, side_info) -> Extraction:
        raise NotImplementedError


class ChannelwiseAlgorithm(Algorithm):
    """Fills the channels one after another (R, then G, then B), as much as each can hold."""

    def embed_channel(self, channel, bits, **parameters):
        """Hide a prefix of bits. Return (marked channel, hidden bit count, channel side info)."""
        raise NotImplementedError

    def extract_channel(self, marked_channel, channel_info):
        """Return (bits, restored channel or None)."""
        raise NotImplementedError

    def embed(self, cover, payload, **parameters):
        bits = bytes_to_bits(payload)
        channels = split_channels(cover)
        channel_infos = []
        embedded_count = 0
        for index, channel in enumerate(channels):
            if embedded_count == len(bits):
                break
            channels[index], count, info = self.embed_channel(channel, bits[embedded_count:], **parameters)
            embedded_count += count
            channel_infos.append(info)
        if embedded_count < len(bits):
            raise CapacityError(
                f"Tekst się nie mieści: potrzeba {len(bits)} bitów, "
                f"ten obraz pomieści {embedded_count} bitów."
            )
        return Embedding(join_channels(channels), {"kanały": channel_infos}, payload)

    def extract(self, stego, side_info):
        channels = split_channels(stego)
        bits = []
        restored_channels = list(channels)
        for index, info in enumerate(side_info["kanały"]):
            channel_bits, restored = self.extract_channel(channels[index], info)
            bits.extend(channel_bits)
            restored_channels[index] = restored
        is_reversible = all(channel is not None for channel in restored_channels)
        # channels without data were not modified, so they are already "restored"
        restored_cover = join_channels(restored_channels) if is_reversible else None
        return Extraction(bits_to_bytes(bits), restored_cover)


def split_channels(image):
    if image.ndim == 2:
        return [image.copy()]
    return [image[:, :, index].copy() for index in range(image.shape[2])]


def join_channels(channels):
    return channels[0] if len(channels) == 1 else np.stack(channels, axis=-1)


def bytes_to_bits(data):
    return np.unpackbits(np.frombuffer(data, dtype=np.uint8)).tolist()


def bits_to_bytes(bits):
    return np.packbits(np.asarray(bits, dtype=np.uint8)).tobytes()
