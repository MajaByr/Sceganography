"""Export directory with everything needed to read the hidden information:

    stego.png               image with the hidden information
    parameters.txt          algorithm name and scalar values, one name=value per line
    channel1_overhead.txt   one file per index list, numbers separated by spaces
"""

import numpy as np
from PIL import Image

STEGO_FILE = "stego.png"
PARAMETERS_FILE = "parameters.txt"
LIST_NAMES = ("overhead", "skipped")


def save_export(directory, algorithm_name, stego, side_info):
    """Create the directory; an existing one is never overwritten."""
    directory.mkdir()
    Image.fromarray(stego).save(directory / STEGO_FILE)

    lines = [f"algorithm={algorithm_name}"]
    channel_infos = side_info.get("kanały")
    if channel_infos is None:
        lines += [f"{name}={value}" for name, value in side_info.items()]
    else:
        lines.append(f"channels={len(channel_infos)}")
        for number, info in enumerate(channel_infos, start=1):
            for name, value in info.items():
                if name in LIST_NAMES:
                    text = " ".join(str(int(item)) for item in value)
                    (directory / f"channel{number}_{name}.txt").write_text(text, encoding="utf-8")
                else:
                    lines.append(f"channel{number}.{name}={value}")
    (directory / PARAMETERS_FILE).write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_export(directory):
    """Return (algorithm name, stego image, side info). Raises OSError or ValueError."""
    text = (directory / PARAMETERS_FILE).read_text(encoding="utf-8")
    values = dict(line.split("=", 1) for line in text.splitlines() if line.strip())
    algorithm_name = values.pop("algorithm", None)
    if algorithm_name is None:
        raise ValueError(f"Brak nazwy algorytmu w {PARAMETERS_FILE}.")

    # not converted to grayscale like user covers: the channel count must stay as saved
    with Image.open(directory / STEGO_FILE) as image:
        stego = np.array(image)

    channel_count = values.pop("channels", None)
    if channel_count is None:
        return algorithm_name, stego, {name: _number(value) for name, value in values.items()}

    channel_infos = []
    for number in range(1, int(channel_count) + 1):
        prefix = f"channel{number}."
        info = {name.removeprefix(prefix): _number(value)
                for name, value in values.items() if name.startswith(prefix)}
        for name in LIST_NAMES:
            path = directory / f"channel{number}_{name}.txt"
            if path.exists():
                info[name] = np.array(path.read_text(encoding="utf-8").split(), dtype=np.int64)
        channel_infos.append(info)
    return algorithm_name, stego, {"kanały": channel_infos}


def _number(text):
    return float(text) if "." in text else int(text)
