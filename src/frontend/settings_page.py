from textual import on
from textual.app import ComposeResult
from textual.containers import ScrollableContainer
from textual.validation import Validator, ValidationResult
from textual.widget import Widget
from textual.widgets import Label, Input, Button, Rule
from pathlib import Path
import tkinter as tk
from tkinter import filedialog
import configparser

class ValidISO(Validator):
    def validate(self, value: str) -> ValidationResult:
        # Check if valid ISO here.
        # Convert string to path.
        path_to_file = Path(value)

        # Run through ISO checks.
        # Use dolphin validators as well.
        if path_to_file.is_file(follow_symlinks=True):
            return self.success()
        else:
            return self.failure("Not a valid ISO!")

class SettingsPage(Widget):
    # TODO: Give this class some CSS to look better.
    def compose(self) -> ComposeResult:
        # Inputs required for:
        # Path to ISO file.
        # At some point, convert this to a file directory opener and return the string into the input.
        with ScrollableContainer(id="settings"):
            yield Label("[underline][bold]Sonic Riders ISO file[/][/]", markup=True)
            yield Label("[italic]The path to a NTSC Sonic Riders ISO.[/]", markup=True)
            yield Input(placeholder="Absolute file path to ISO goes here.",
                        validators=ValidISO(), id="iso-path-input-check") # This uses a custom rolled validator that checks for a valid ISO file.
            yield Button("Select", id="select-iso-button")

            yield Rule() # Separator

        # Dolphin path is implicit since it's bound with the app now so, get that right. No input.

        # If mod manager installed, add path to modded ISO inputs here.

        # Radio button for launch game vs launch dolphin.

    def on_mount(self) -> None:
        # Using config, set up the inputs here with their data.
        config_obj = configparser.ConfigParser()

        pass

    # @on(Button.Pressed, "#select-iso-button")
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "select-iso-button":
            # Get new ISO from here.
            tk.Tk().withdraw()
            iso_path_to_use = filedialog.askopenfilename()

            # Input into the input box
            self.query_one("#iso-path-input-check", Input).value = iso_path_to_use

            # Show window/popup/toast that indicates success or failure.
            # Return to settings page without triggering more button checks.
            event.stop()
        pass