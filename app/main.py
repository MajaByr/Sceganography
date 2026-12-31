"""Sceganography desktop application. Run: python3 app/main.py"""

from pathlib import Path

from kivy.config import Config

# must be set before the window is created
Config.set("input", "mouse", "mouse,disable_multitouch")
Config.set("kivy", "exit_on_escape", "0")
Config.set("graphics", "width", "1600")
Config.set("graphics", "height", "960")
Config.set("graphics", "minimum_width", "1280")
Config.set("graphics", "minimum_height", "760")

from kivy.app import App
from kivy.core.window import Window
from kivy.factory import Factory
from kivy.lang import Builder
from kivy.uix.screenmanager import NoTransition, Screen

from algorithm_panel import AlgorithmPanel
from algorithms import ALGORITHMS
from export import load_export
from help_text import HELP_TEXT
from widgets import FileDialog


class SceganographyApp(App):
    title = "Steganografia i Cyfrowe Znaki Wodne"

    def build(self):
        Window.clearcolor = (1, 1, 1, 1)
        Builder.load_file(str(Path(__file__).with_name("app.kv")))
        root = Factory.RootLayout()
        screens = root.ids.screens
        screens.transition = NoTransition()

        for index, algorithm in enumerate(ALGORITHMS):
            screen = Screen(name=algorithm.tab_title)
            screen.add_widget(AlgorithmPanel(algorithm))
            screens.add_widget(screen)

            tab = Factory.TabButton(text=algorithm.tab_title, state="down" if index == 0 else "normal")
            tab.bind(on_release=lambda button: setattr(screens, "current", button.text))
            root.ids.tabs.add_widget(tab)
        return root

    def open_export(self):
        FileDialog(self._read_export, mode="directory").open()

    def _read_export(self, directory):
        screens = self.root.ids.screens
        try:
            algorithm_name, stego, side_info = load_export(directory)
            if algorithm_name not in screens.screen_names:
                raise ValueError(f"Nieznany algorytm: {algorithm_name}")
        except (OSError, ValueError) as error:
            screens.current_screen.children[0].ids.status.text = f"To nie jest poprawny eksport: {error}"
            return

        screens.current = algorithm_name
        for tab in self.root.ids.tabs.children:
            tab.state = "down" if tab.text == algorithm_name else "normal"
        screens.current_screen.children[0].show_import(stego, side_info, directory.name)

    def show_help(self):
        popup = Factory.HelpPopup()
        popup.ids.body.text = HELP_TEXT
        popup.open()


if __name__ == "__main__":
    SceganographyApp().run()
