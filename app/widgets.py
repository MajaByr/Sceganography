"""Reusable widgets: zoomable image preview and file dialog."""

from pathlib import Path

import numpy as np
from kivy.factory import Factory
from kivy.graphics.texture import Texture
from kivy.graphics.transformation import Matrix
from kivy.uix.image import Image
from kivy.uix.modalview import ModalView
from kivy.uix.scatter import Scatter
from kivy.uix.stencilview import StencilView

IMAGE_SUFFIXES = {".png", ".bmp", ".jpg", ".jpeg", ".tif", ".tiff", ".gif", ".webp"}
ZOOM_STEP = 1.25
MAX_ZOOM = 60


def to_texture(image):
    if image.ndim == 2:
        image = np.stack([image] * 3, axis=-1)
    texture = Texture.create(size=(image.shape[1], image.shape[0]), colorfmt="rgb")
    texture.blit_buffer(np.flipud(image).tobytes(), colorfmt="rgb", bufferfmt="ubyte")
    texture.mag_filter = "nearest"  # show sharp pixels when zoomed
    return texture


class ZoomableImage(StencilView):
    """Mouse wheel zooms, dragging moves, double click resets."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.scatter = Scatter(do_rotation=False, do_scale=False, size_hint=(None, None),
                               auto_bring_to_front=False)
        self.picture = Image(fit_mode="contain", opacity=0)
        self.scatter.add_widget(self.picture)
        self.add_widget(self.scatter)
        self.bind(pos=self.reset, size=self.reset)

    def show(self, image):
        self.picture.texture = None if image is None else to_texture(image)
        self.picture.opacity = 0 if image is None else 1
        self.reset()

    def reset(self, *_):
        self.scatter.transform = Matrix()
        self.scatter.size = self.size
        self.scatter.pos = self.pos
        self.picture.size = self.size

    def zoom(self, factor, anchor=None):
        new_scale = min(MAX_ZOOM, self.scatter.scale * factor)
        if new_scale <= 1:
            self.reset()
            return
        factor = new_scale / self.scatter.scale
        self.scatter.apply_transform(Matrix().scale(factor, factor, factor), anchor=anchor or self.center)

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False
        if touch.is_mouse_scrolling:
            if touch.button in ("scrolldown", "scrollup"):
                self.zoom(ZOOM_STEP if touch.button == "scrolldown" else 1 / ZOOM_STEP, touch.pos)
            return True
        if touch.is_double_tap:
            self.reset()
            return True
        return super().on_touch_down(touch)


class FileDialog(ModalView):
    """Themed file browser. Modes:

    "image"      choose an image file
    "directory"  choose an existing directory
    "new"        name a new directory
    """

    def __init__(self, on_choose, mode="image", default_name="", **kwargs):
        super().__init__(**kwargs)
        self.on_choose = on_choose
        self.mode = mode
        self.content = Factory.FileDialogContent()
        self.content.dialog = self
        titles = {"image": "Wybierz obraz", "directory": "Wejdź do katalogu z eksportem",
                  "new": "Eksport: nazwa nowego katalogu"}
        self.content.ids.title.text = titles[mode]
        confirm_row = self.content.ids.confirm_row
        if mode == "image":
            self.content.remove_widget(confirm_row)
        elif mode == "directory":
            confirm_row.remove_widget(self.content.ids.filename)
            self.content.ids.confirm_button.text = "Odczytaj ten katalog"
            self.content.ids.confirm_button.size_hint_x = 1
        else:
            self.content.ids.filename.text = default_name
        self.add_widget(self.content)
        self.open_directory(Path.home())

    def open_directory(self, directory):
        try:
            entries = sorted(directory.iterdir(), key=lambda path: (not path.is_dir(), path.name.lower()))
        except OSError as error:
            self.content.ids.path.text = f"Brak dostępu: {error.filename}"
            return
        self.directory = directory
        self.content.ids.path.text = str(directory)
        self.content.ids.files.data = [
            {"text": path.name + ("/" if path.is_dir() else ""),
             "on_release": lambda path=path: self.select(path)}
            for path in entries
            if not path.name.startswith(".")
            and (path.is_dir() or (self.mode == "image" and path.suffix.lower() in IMAGE_SUFFIXES))
        ]
        self.content.ids.files.scroll_y = 1

    def go_up(self):
        self.open_directory(self.directory.parent)

    def select(self, path):
        if path.is_dir():
            self.open_directory(path)
        else:
            self.dismiss()
            self.on_choose(path)

    def confirm(self):
        if self.mode == "directory":
            self.dismiss()
            self.on_choose(self.directory)
            return
        name = self.content.ids.filename.text.strip()
        if name:
            self.dismiss()
            self.on_choose(self.directory / name)
