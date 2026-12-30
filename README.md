# :confetti_ball: Sceganography :confetti_ball:

*Practical implementations of steganographic and watermarking algorithms in Python.*

## Prerequisites

### Uv

Verify if `uv` is installed in your environment, eg. by:

```bash
uv --version
```

If `uv` is not installed, you may install it with `pip`:

```bash
pip3 install uv
```

or with your system:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Set up

Set up the environment with:

```bash
uv sync
```

## Desktop application

Kivy application that runs all six algorithms on built-in or your own images. Full help is under the `Help` button.

```bash
uv run python app/main.py
```

or, with the virtual environment activated, `python3 app/main.py`.

*Note: The interface supports only Polish language.*

### Usage

1. Pick a tab with an algorithm.
2. Choose a cover image: one of 10 samples, or your own file (`Z pliku`).
3. Choose one of 10 sample texts or type your own. In the `KSX-LSB` tab you choose a secret image instead.
4. Adjust the parameters if needed and click `Ukryj informację` (hide information).
5. Compare the original and marked images (zoom with the mouse wheel), check the PSNR, the data needed for extraction and the text read back (green: matches, red: differs).
6. `Eksportuj` saves a new directory with `stego.png`, `parameters.txt` and, for some algorithms, position lists. The key is stored in plain text.
7. `Odczytaj z eksportu` reads the information back from such a directory.

Self-check of the algorithms (takes a few minutes): `uv run python app/test_algorithms.py`

## Implemented Algorithms

* [LSB Matching Revisited, 2006](01_lsb_matching_revisited/lsb_matching_revisited_en.ipynb)
* [Reversible data hiding, 2006](02_reversible_data_hiding/reversible_data_hiding.ipynb)
* [An Image Steganographic Scheme Based on Pixel-Value Differencing and LSB Replacement Methods, 2004](03_pixel_value_differencing/pixel_value_differencing.ipynb)
* [Principle and applications of BPCS-Steganography, 1998](04_bpcs_steganography/bpcs_steganography_en.ipynb)
* [Edge Adaptive Image Steganography Based on LSB Matching Revisited, 2010](05_edge_adaptive_lsb/edge_adaptive_image_lsb.ipynb)
* [KSX-LSB (Key-Scrambled XOR LSB), image hidden inside an image](06_KSX-LSB/06_KSX_LSB.ipynb) (notebook in Polish)
