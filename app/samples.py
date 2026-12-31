"""Built-in images and texts, plus loading of user images."""

import numpy as np
from matplotlib import cbook
from PIL import Image, ImageOps
from skimage import data


def to_app_image(array):
    """RGB whose three channels are identical is treated as grayscale."""
    if array.ndim == 3 and np.array_equal(array[..., 0], array[..., 1]) and np.array_equal(array[..., 1], array[..., 2]):
        return array[..., 0].copy()
    return array


def to_uint8(array):
    """Library samples also come as booleans, floats in 0..1 and RGBA."""
    if array.dtype == bool:
        return array.astype(np.uint8) * 255
    if array.dtype.kind == "f":
        return np.round(np.clip(array, 0, 1) * 255).astype(np.uint8)
    if array.ndim == 3:
        return array[..., :3]  # transparency is ignored
    return array


def checkerboard():
    return (data.checkerboard() > 127).astype(np.uint8) * 255


def matplotlib_picture(file_name):
    with Image.open(cbook.get_sample_data(file_name, asfileobj=False)) as image:
        return np.array(image.convert("RGB"))


def magnetic_resonance():
    raw = cbook.get_sample_data("s1045.ima.gz").read()
    return np.frombuffer(raw, dtype=">u2").reshape(256, 256).astype(np.uint8)


# all of them are installed with the libraries, nothing is downloaded
SAMPLE_IMAGES = {
    "checkerboard": checkerboard,
    "coffee": data.coffee,
    "cat": data.cat,
    "astronaut": data.astronaut,
    "camera": data.camera,
    "rocket": data.rocket,
    "moon": data.moon,
    "coins": data.coins,
    "immunohistochemistry": data.immunohistochemistry,
    "hubble_deep_field": data.hubble_deep_field,
    "face (25x25)": lambda: data.lfw_subset()[0],
    "microaneurysms": data.microaneurysms,
    "minduka_icon": lambda: matplotlib_picture("Minduka_Present_Blue_Pack.png"),
    "matplotlib_logo": lambda: matplotlib_picture("logo2.png"),
    "text": data.text,
    "page": data.page,
    "clock": data.clock,
    "mri": magnetic_resonance,
    "horse": data.horse,
    "colorwheel": data.colorwheel,
    "shepp_logan_phantom": data.shepp_logan_phantom,
    "grace_hopper": lambda: matplotlib_picture("grace_hopper.jpg"),
    "cell": data.cell,
    "scikit_image_logo": data.logo,
    "brick": data.brick,
    "grass": data.grass,
    "gravel": data.gravel,
    "binary_blobs": data.binary_blobs,
    "motorcycle": lambda: data.stereo_motorcycle()[0],
    "retina": data.retina,
}


def load_sample(name):
    return to_app_image(to_uint8(SAMPLE_IMAGES[name]()))


def load_image(path):
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image)
        if image.mode not in ("L", "RGB"):
            image = image.convert("RGB")
        return to_app_image(np.array(image))


SAMPLE_TEXTS = {
    "Steganografia": (
        "Steganorafia to nauka o komunikacji w taki sposób, by obecność komunikatu nie mogła zostać "
        "wykryta. W odróżnieniu od kryptografii (gdzie obecność komunikatu nie jest negowana, natomiast "
        "jego treść jest niejawna) steganografia próbuje ukryć fakt prowadzenia komunikacji."
    ),
    "Pan Tadeusz - inwokacja": (
        "Litwo! Ojczyzno moja! ty jesteś jak zdrowie;\n"
        "Ile cię trzeba cenić, ten tylko się dowie,\n"
        "Kto cię stracił. Dziś piękność twą w całej ozdobie\n"
        "Widzę i opisuję, bo tęsknię po tobie."
    ),
    "Lorem ipsum": (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor "
        "incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud "
        "exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat."
    ),
    "Hamlet - To be or not to be": (
        "To be, or not to be, that is the question:\n"
        "Whether 'tis nobler in the mind to suffer\n"
        "The slings and arrows of outrageous fortune,\n"
        "Or to take arms against a sea of troubles\n"
        "And by opposing end them."
    ),
    "Stepy akermańskie": (
        "Wpłynąłem na suchego przestwór oceanu,\n"
        "Wóz nurza się w zieloność i jak łódka brodzi,\n"
        "Śród fali łąk szumiących, śród kwiatów powodzi,\n"
        "Omijam koralowe ostrowy burzanu."
    ),
    "Yerba mate": (
        "Yerba mate - Ilex paraguariensis, is a plant species of the holly genus native to South America. "
        "The leaves of the plant can be steeped in hot water to make a beverage known as mate. Brewed cold, "
        "it is used to make tereré. Both the plant and the beverage contain caffeine."
    ),
    "Hello world (hex)": "48 65 6c 6c 6f 20 77 6f 72 6c 64",
    "Deklaracja niepodległości USA": (
        "We hold these truths to be self-evident, that all men are created equal, that they "
        "are endowed by their Creator with certain unalienable Rights, that among these are "
        "Life, Liberty and the pursuit of Happiness."
    ),
    "Godło AGH": (
        "Godło Akademii Górniczo-Hutniczej stanowi stylizowany orzeł z koroną i tarczą, na której "
        "umieszczone są perlik i żelazo (godło górnicze) oraz inicjały AGH. Obecna wersja godła została "
        "zaprojektowana na podstawie rysunku wykonanego w 1925 roku przez docenta krakowskiej ASP "
        "Bogdana Tretera oraz graficznej aplikacji rysunku zachowanej na dyplomie przyznanym Ignacemu "
        "Mościckiemu w 1934 r."
    ),
    "Długi tekst": "Steganografia ukrywa sam fakt przekazywania informacji. " * 400,
}
