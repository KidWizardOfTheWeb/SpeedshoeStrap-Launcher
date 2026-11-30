# THIS FILE DEPRECATED FOR SETUP_PAGE.PY

from textual import on, work
from textual.app import ComposeResult
from textual.containers import ScrollableContainer
from textual.validation import Validator, ValidationResult
from textual.widget import Widget
from textual.widgets import Label, Input, Button, Rule, ContentSwitcher
from textual_fspicker import FileOpen, Filters
from pathlib import Path
# import tkinter as tk
# from tkinter import filedialog
import configparser

from modal_screen import WarnModalScreen
from workers import game_updater
from workers import game_updater_utils
from constants import SONIC_RIDERS_SHA1

class ValidISO(Validator):
    def validate(self, value: str) -> ValidationResult:
        # Check if valid ISO here.
        # Convert string to path.
        path_to_file = Path(value)

        # Run through ISO checks.
        # Use dolphin validators as well.
        checksum_ok, checksum_value = game_updater_utils.run_dolphin_checksum(path_to_file, SONIC_RIDERS_SHA1)

        if path_to_file.is_file(follow_symlinks=True) and checksum_ok:
            return self.success()
        else:
            # If NKIT/CISO/RVZ, notify this and ask to patch these to ISO.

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
                        validators=ValidISO(),
                        id="iso-path-input-check",
                        disabled=True) # This uses a custom rolled validator that checks for a valid ISO file.
            yield Label("[bold]Please select a valid ISO/NKIT ISO/CISO/RVZ with the \"Select\" button.\n[/]", markup=True, id="iso-status")
            yield Button("Select", id="select-iso-button")
            yield Button("Patch ISO", id="patch-iso-button", disabled=True)

            yield Rule() # Separator

        # Dolphin path is implicit since it's bound with the app now so, get that right. No input.

        # If mod manager installed, add path to modded ISO inputs here.

        # Radio button for launch game vs launch dolphin.

    def on_mount(self) -> None:
        # Using config, set up the inputs here with their data.
        config_obj = configparser.ConfigParser()
        pass

    @on(Button.Pressed, "#select-iso-button")
    @work
    async def select_iso(self) -> None:
        # Open file picker and get file
        if iso_path_to_use := await self.app.push_screen_wait(
                FileOpen(
                    location="C:/Users/smasi/Downloads/RidersDolphin3Windows/x64/Games/Place Vanilla Riders ISO here",
                    default_file="Sonic Riders (USA) (En,Ja,Fr,De,Es,It).iso",
                    must_exist=True,
                    filters=Filters(
                        ("ISO file", lambda p: p.suffix.lower() == ".iso"),
                        ("NKIT ISO", lambda p: p.suffix.lower() == ".nkit.iso"),
                        ("CISO", lambda p: p.suffix.lower() == ".ciso"),
                        ("RVZ", lambda p: p.suffix.lower() == ".rvz"),
                        ("All", lambda _: True),
                    )
                )
        ):

            # Input the value (auto runs validators here)
            self.query_one("#iso-path-input-check", Input).value = str(iso_path_to_use)

            # Run validators (checksums and such).
            iso_validity = self.query_one("#iso-path-input-check", Input).validate(
                self.query_one("#iso-path-input-check", Input).value)

            # Return success or fail based on file validation results.
            if iso_validity.is_valid:
                # Success text
                self.query_one("#patch-iso-button", Button).disabled = False
                self.query_one("#iso-status", Label).update("[bold]Status: OK! Press \"Patch ISO\" to patch your game.")
                # await self.app.push_screen_wait(WarnModalScreen())
                # self.app.refresh(recompose=True)
                # self.app.query_one(ContentSwitcher).current = "settings"
                # yield SettingsPage()
                # self.query_one(ScrollableContainer).current = "settings"
                # await self.app.push_screen(SettingsPage())
            else:
                # Text failure, disable patch-iso button until valid.
                self.query_one("#patch-iso-button", Button).disabled = True
                self.query_one("#iso-status", Label).update("[bold]Failure: this file is invalid. Please select another file.")

                # If invalid, attempt to patch NKIT/CISO/RVZ.
                pass
            # self.query_one(Label).update(str(opened))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            # case "patch-iso-button":
            #     # First, validate if this is even properly checked to patch.
            #     iso_existence = self.query_one("#iso-path-input-check", Input).validate(self.query_one("#iso-path-input-check", Input).value)
            #     if iso_existence.is_valid:
            #         game_updater.update_proc_handler(self.app)
            #     else:
            #         # Cannot patch! Attempt to patch other formats instead and replace original reference.
            #         # Add NKIT/RVZ/CISO support from sewertool, dolphintool, nulltool.
            #         # Retry this process and replace original path with newly generated ISO.
            #         pass
            #     pass
            case _:
                pass

        event.stop()