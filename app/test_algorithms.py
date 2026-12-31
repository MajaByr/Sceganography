"""Round-trip check of every algorithm. Run: python3 app/test_algorithms.py"""

import tempfile
from pathlib import Path

import numpy as np

from algorithm_base import CapacityError
from algorithms import ALGORITHMS
from export import load_export, save_export
from samples import SAMPLE_IMAGES, SAMPLE_TEXTS, load_sample


def check(algorithm, image_name, payload):
    cover = load_sample(image_name)
    parameters = {parameter.name: parameter.default for parameter in algorithm.parameters}
    try:
        embedding = algorithm.embed(cover, payload, **parameters)
    except CapacityError as error:
        print(f"  {image_name}: {error}")
        return
    extraction = algorithm.extract(embedding.stego, embedding.side_info)
    assert np.array_equal(extraction.payload, embedding.hidden_payload), (algorithm.tab_title, image_name)
    assert embedding.stego.shape == cover.shape and embedding.stego.dtype == np.uint8
    if extraction.restored_cover is not None:
        assert np.array_equal(extraction.restored_cover, cover), (algorithm.tab_title, image_name)


def check_export(algorithm, image_name):
    """An exported directory alone has to be enough to read the information."""
    cover = load_sample(image_name)
    payload = load_sample("camera") if algorithm.payload_kind == "image" else SAMPLE_TEXTS["Steganografia"].encode()
    parameters = {parameter.name: parameter.default for parameter in algorithm.parameters}
    embedding = algorithm.embed(cover, payload, **parameters)
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary) / "export"
        save_export(directory, algorithm.tab_title, embedding.stego, embedding.side_info)
        algorithm_name, stego, side_info = load_export(directory)
    assert algorithm_name == algorithm.tab_title
    extracted = algorithm.extract(stego, side_info).payload
    assert np.array_equal(extracted, embedding.hidden_payload), (algorithm_name, image_name)


if __name__ == "__main__":
    for algorithm in ALGORITHMS:
        for image_name in ("coffee", "astronaut", "camera"):
            check_export(algorithm, image_name)
    print("export OK")

    for algorithm in ALGORITHMS:
        print(algorithm.tab_title)
        for image_name in SAMPLE_IMAGES:
            if algorithm.payload_kind == "image":
                for secret_name in ("astronaut", "camera"):
                    check(algorithm, image_name, load_sample(secret_name))
            else:
                texts = SAMPLE_TEXTS.values() if image_name == "coffee" else [SAMPLE_TEXTS["Steganografia"]]
                for text in texts:
                    check(algorithm, image_name, text.encode())
    print("OK")
