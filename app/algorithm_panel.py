"""One tab of the application, built from the description of an algorithm."""

import threading

import numpy as np
from kivy.clock import Clock
from kivy.factory import Factory
from kivy.logger import Logger
from kivy.uix.boxlayout import BoxLayout
from skimage.metrics import peak_signal_noise_ratio

import samples
from export import save_export
from widgets import FileDialog, ZoomableImage


class AlgorithmPanel(BoxLayout):
    def __init__(self, algorithm, **kwargs):
        super().__init__(**kwargs)
        self.algorithm = algorithm
        self.hides_image = algorithm.payload_kind == "image"
        self.cover = None
        self.secret = None
        self.stego = None
        self.parameter_inputs = {}
        self.shows_import = False  # viewers hold an imported result, not the selected inputs
        self.viewers = {}

        self.ids.algorithm_name.text = algorithm.name
        self._build_viewers()
        self._build_payload_input()
        self._build_parameter_inputs()

        self._add_image_picker(self.ids.cover_picker, "coffee", self._set_cover)
        self._clear_results()

    # --- building -----------------------------------------------------------

    def _build_payload_input(self):
        if self.hides_image:
            self.ids.payload_title.text = "Tajny obraz"
            picker = Factory.ImagePicker()
            self.ids.payload_box.add_widget(picker)
            self._add_image_picker(picker, "astronaut", self._set_secret)
            # the picker is short: keep it at the top, the free space goes below
            self.ids.payload_box.add_widget(Factory.Widget())
            return

        spinner = Factory.ThemedSpinner(values=list(samples.SAMPLE_TEXTS))
        self.text_input = Factory.TextBox(hint_text="Wpisz własny tekst...")
        spinner.bind(text=lambda _, name: setattr(self.text_input, "text", samples.SAMPLE_TEXTS[name]))
        self.text_input.bind(text=lambda *_: self._clear_results())
        self.ids.payload_box.add_widget(spinner)
        self.ids.payload_box.add_widget(self.text_input)
        spinner.text = next(iter(samples.SAMPLE_TEXTS))

    def _add_image_picker(self, picker, initial_name, on_image):
        spinner, button = picker.ids.spinner, picker.ids.load_button
        spinner.values = list(samples.SAMPLE_IMAGES)
        loaded_paths = {}

        def select(_, name):
            try:
                if name in loaded_paths:
                    on_image(samples.load_image(loaded_paths[name]))
                else:
                    on_image(samples.load_sample(name))
            except (OSError, ValueError) as error:
                self._show_error(f"Nie można wczytać obrazu: {error}")

        def add_file(path):
            name = path.name
            loaded_paths[name] = path
            if name not in spinner.values:
                spinner.values = [*spinner.values, name]
            if spinner.text == name:
                select(spinner, name)
            else:
                spinner.text = name

        spinner.bind(text=select)
        button.bind(on_release=lambda _: FileDialog(add_file).open())
        spinner.text = initial_name

    def _build_parameter_inputs(self):
        if not self.algorithm.parameters:
            self.ids.parameters_box.add_widget(Factory.Hint(text="Brak - dobierane automatycznie."))
        for parameter in self.algorithm.parameters:
            row = Factory.ParameterRow()
            row.ids.label.text = f"{parameter.label} ({parameter.minimum}-{parameter.maximum})"
            row.ids.value.text = str(parameter.default)
            row.ids.value.bind(text=lambda *_: self._clear_results())
            self.parameter_inputs[parameter.name] = row.ids.value
            self.ids.parameters_box.add_widget(row)

    def _build_viewers(self):
        titles = {"cover": "Obraz wejściowy", "stego": "Z osadzoną informacją"}
        if self.hides_image:
            titles |= {"secret": "Tajny obraz (po dopasowaniu)", "recovered": "Odczytany obraz"}
        for name, title in titles.items():
            card = Factory.ImageCard()
            viewer = ZoomableImage()
            card.ids.title.text = title
            card.ids.holder.add_widget(viewer)
            card.viewer = viewer
            self.viewers[name] = viewer
            self.ids.viewers.add_widget(card)
        if self.hides_image:
            self.ids.results.remove_widget(self.ids.text_result)

    # --- state --------------------------------------------------------------

    def _set_cover(self, image):
        self.cover = image
        self.viewers["cover"].show(image)
        self._clear_results()

    def _set_secret(self, image):
        self.secret = image
        self._clear_results()
        self.viewers["secret"].show(image)

    def _clear_results(self):
        if self.shows_import:
            self.shows_import = False
            self.viewers["cover"].show(self.cover)
            if self.hides_image:
                self.viewers["secret"].show(self.secret)
        self.stego = None
        self.side_info = None
        for name in ("stego", "recovered"):
            if name in self.viewers:
                self.viewers[name].show(None)
        self.ids.psnr.text = "PSNR: -"
        self.ids.side_info.text = ""
        self.ids.verdict.text = ""
        if not self.hides_image:  # the image tab has no text field
            self.ids.extracted_text.text = ""
            self.ids.extracted_text.background_color = self.ids.extracted_text.neutral_color
        self.ids.export_button.disabled = True
        self.ids.status.text = ""

    def _show_error(self, message):
        self.ids.status.text = message

    # --- actions ------------------------------------------------------------

    def _read_parameters(self):
        values = {}
        for parameter in self.algorithm.parameters:
            text = self.parameter_inputs[parameter.name].text.strip().replace(",", ".")
            try:
                value = parameter.kind(text)
            except ValueError:
                raise ValueError(f"{parameter.label}: podaj liczbę.") from None
            if not parameter.minimum <= value <= parameter.maximum:
                raise ValueError(f"{parameter.label}: zakres {parameter.minimum}-{parameter.maximum}.")
            values[parameter.name] = value
        return values

    def hide(self):
        self._clear_results()
        try:
            parameters = self._read_parameters()
            payload = self.secret if self.hides_image else self.text_input.text.encode()
            if payload is None or len(payload) == 0:
                raise ValueError("Brak informacji do ukrycia.")
            if self.cover is None:
                raise ValueError("Wybierz obraz.")
        except ValueError as error:
            self._show_error(str(error))
            return

        self.ids.hide_button.disabled = True
        self.ids.status.text = "Przetwarzanie..."
        threading.Thread(target=self._process, args=(self.cover, payload, parameters), daemon=True).start()

    def _process(self, cover, payload, parameters):
        """Runs in a background thread so that the window stays responsive."""
        try:
            embedding = self.algorithm.embed(cover, payload, **parameters)
            extraction = self.algorithm.extract(embedding.stego, embedding.side_info)
        except Exception as error:  # a thread must not die silently
            if not isinstance(error, ValueError):
                Logger.exception("Sceganography: embedding failed")
            message = str(error)
            Clock.schedule_once(lambda _: self._finish_with_error(message))
            return
        Clock.schedule_once(lambda _: self._show_results(cover, embedding, extraction))

    def _finish_with_error(self, message):
        self.ids.hide_button.disabled = False
        self._show_error(message)

    def _show_results(self, cover, embedding, extraction):
        self.ids.hide_button.disabled = False
        if cover is not self.cover:  # the input changed in the meantime
            self.ids.status.text = ""
            return

        self._show_stego(embedding.stego, embedding.side_info)
        self._show_psnr(cover)

        matches = np.array_equal(extraction.payload, embedding.hidden_payload)
        verdict = "Odczyt zgodny z oryginałem" if matches else "Odczyt RÓŻNI SIĘ od oryginału"
        if extraction.restored_cover is not None:
            restored = np.array_equal(extraction.restored_cover, cover)
            verdict += " · obraz wejściowy odtworzony" if restored else " · obraz wejściowy NIE odtworzony"
        self.ids.verdict.text = verdict
        self.ids.verdict.matches = matches
        self.ids.status.text = ""

        if self.hides_image:
            self.viewers["secret"].show(embedding.hidden_payload)
            self.viewers["recovered"].show(extraction.payload)
        else:
            box = self.ids.extracted_text
            box.text = extraction.payload.decode(errors="replace")
            box.background_color = box.match_color if matches else box.mismatch_color

    def _show_stego(self, stego, side_info):
        self.stego, self.side_info = stego, side_info
        self.viewers["stego"].show(stego)
        self.ids.side_info.text = describe_side_info(side_info)
        self.ids.export_button.disabled = False

    def _show_psnr(self, cover):
        identical = np.array_equal(cover, self.stego)
        value = "∞" if identical else f"{peak_signal_noise_ratio(cover, self.stego):.2f} dB"
        self.ids.psnr.text = f"PSNR: {value}"

    def export(self):
        if self.stego is None:
            return
        stego, side_info = self.stego, self.side_info

        def save(directory):
            try:
                save_export(directory, self.algorithm.tab_title, stego, side_info)
                self.ids.status.text = f"Wyeksportowano do: {directory}"
            except FileExistsError:
                self._show_error(f"{directory.name} już istnieje - wybierz inną nazwę.")
            except OSError as error:
                self._show_error(f"Nie można zapisać: {error}")

        name = f"{self.algorithm.tab_title.lower()}_export"
        FileDialog(save, mode="new", default_name=name).open()

    def show_import(self, stego, side_info, source_name):
        """Read the information from an exported image; there is no original to compare with."""
        self._clear_results()
        try:
            extraction = self.algorithm.extract(stego, side_info)
            self._show_stego(stego, side_info)
        except Exception as error:  # the files may be edited or damaged in any way
            Logger.exception("Sceganography: cannot read the export")
            self._show_error(f"Nie można odczytać eksportu {source_name}: {error!r}")
            return

        self.shows_import = True
        self.viewers["cover"].show(extraction.restored_cover)
        verdict = f"Odczytano z {source_name} (brak oryginału do porównania)"
        if extraction.restored_cover is not None:
            self._show_psnr(extraction.restored_cover)
            verdict += " · obraz wejściowy odtworzony"
        self.ids.verdict.matches = True
        self.ids.verdict.text = verdict

        if self.hides_image:
            self.viewers["secret"].show(None)
            self.viewers["recovered"].show(extraction.payload)
        else:
            self.ids.extracted_text.text = extraction.payload.decode(errors="replace")


def describe_side_info(side_info):
    """Human readable form of the data needed for extraction; long index lists are only counted."""
    labels = {
        "key": "klucz", "alpha0": "α0", "k": "k", "secret_channels": "kanały tajnego obrazu",
        "bit_count": "liczba bitów", "T": "próg T", "peak": "szczyt", "min": "minimum",
        "overhead": "pozycje pikseli minimum", "skipped": "pominięte pary",
    }

    def describe(info):
        return ", ".join(
            f"{labels[name]}: {f'{len(value)} indeksów' if hasattr(value, '__len__') else value}"
            for name, value in info.items()
        )

    if "kanały" not in side_info:
        return describe(side_info)
    return "\n".join(
        f"kanał {index + 1} - {describe(info)}" for index, info in enumerate(side_info["kanały"])
    )
