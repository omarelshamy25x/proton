"""Basic Proton example: opens login.html, talks to it, then navigates to second.html.

Run from the repository root:  python examples/basic/main.py
"""

import os
from time import sleep

from proton import Proton

HERE = os.path.dirname(os.path.abspath(__file__))


class Gui:
    def __init__(self):
        self.proton = Proton(
            os.path.join(HERE, "login.html"),
            init_size=(320, 400),
            init_position=(150, 100),
            hide_cmd=False,
        )
        # Called (in a thread) when the page sends {"action": "login", ...}
        self.proton.signal("login", self.on_login)

        # Opens the window, runs self.run in a thread and blocks until it closes.
        self.proton.start(self.run)
        print("window closed")

    def run(self):
        self.proton.set_text_by_id("texto2", "Hello from Python!")
        sleep(2)

        self.proton.new_page(os.path.join(HERE, "second.html"))

        print("texto1   :", self.proton.get_text_by_id("texto1"))
        print("usuario  :", self.proton.get_value_by_id("usuario"))

        self.proton.set_value_by_id("senha", "secret")
        self.proton.set_value_by_id("cars", "mercedes")
        print("cars     :", self.proton.get_value_by_id("cars"))

        print("scales   :", self.proton.is_checked_id("scales"))
        self.proton.check_id("horns", True)
        self.proton.check_id("scales", False)

        print("form     :", self.proton.get_form_data("form"))
        print("placehold:", self.proton.get_object("senha", "placeholder"))
        self.proton.set_object("senha", "password...", "placeholder")

        self.proton.set_radio_checked("fav_language", "CSS")
        print("radio    :", self.proton.get_radio_checked("fav_language"))

    def on_login(self, data):
        print("login received:", data)
        self.proton.set_text_by_id("texto1", "Logged in as " + data["user"])


if __name__ == "__main__":
    Gui()
