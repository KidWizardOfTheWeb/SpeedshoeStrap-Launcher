import asyncio

from textual import on, work
from textual.app import ComposeResult
from textual.containers import ScrollableContainer
from textual.validation import Validator, ValidationResult
from textual.widget import Widget
from textual.widgets import Label, Input, Button, Rule, ContentSwitcher
from textual_fspicker import FileOpen, Filters
from pathlib import Path
import configparser

from workers import game_updater_utils
from constants import SONIC_RIDERS_SHA1, ISO_INVALID_MESSAGE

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
            path_obj = Path(value)
            is_nkit = set(path_obj.suffixes) == {".nkit", ".iso"}
            is_ciso = path_obj.suffix.lower() == ".ciso"
            is_rvz = path_obj.suffix.lower() == ".rvz"

            # Check for valid types.
            # With nkit or just renamed ISOs, they could trip the "iso" check so we get really specific with these checks being individual.
            # This should hopefully solve the renamed ISOs check, hopefully.
            if is_nkit or is_ciso or is_rvz:
                return self.failure(f"{"".join(path_obj.suffixes)}")
            else:
                return self.failure(ISO_INVALID_MESSAGE)

class SetupPage(Widget):
    # TODO: Give this class some CSS to look better.
    def compose(self) -> ComposeResult:
        # Inputs required for:
        # Path to ISO file.
        # At some point, convert this to a file directory opener and return the string into the input.
        with ScrollableContainer(id="setup"):
            # Check for NET 9
            yield Label("[underline][bold].NET 9.0 check[/][/]", markup=True)
            yield Label("[italic]Prerequisite for using the patcher.\n[/]", markup=True)
            yield Label("[bold]Press the button to check your installation (installs NET 9 if not detected).[/]",
                        markup=True,
                        id="net-status")
            yield Button("Install", id="install-net-button")
            yield Rule()  # Separator

            yield Label("[underline][bold]Sonic Riders ISO file[/][/]", markup=True)
            yield Label("[italic]The path to a Vanilla NTSC Sonic Riders ISO (GameCube).\n"
                        "NKIT/CISO/RVZ will be automatically converted (takes a short time to convert on selection).[/]", markup=True)
            yield Input(placeholder="Absolute file path to ISO goes here.",
                        validators=ValidISO(),
                        id="iso-path-input-check",
                        disabled=True) # This uses a custom rolled validator that checks for a valid ISO file.
            yield Label("[bold]Please select a valid ISO/NKIT ISO/CISO/RVZ with the \"Select\" button.\n[/]",
                        markup=True,
                        id="iso-status")
            yield Button("Select",
                         id="select-iso-button",
                         disabled=True,
                         tooltip="Cannot use until NET 9.0 install button is pressed.")
            yield Rule() # Separator

        # Dolphin path is implicit since it's bound with the app now so, get that right. No input.

        # If mod manager installed, add path to modded ISO inputs here.

        # Radio button for launch game vs launch dolphin.

    def on_mount(self) -> None:
        # Using config, set up the inputs here with their data.
        config_obj = configparser.ConfigParser()
        pass

    @on(Input.Changed, "#iso-path-input-check")
    def update_reactive_path_in_memory(self) -> None:
        if self.query_one("#iso-path-input-check", Input).is_valid:
            self.app.path_to_selected_iso = Path(self.query_one("#iso-path-input-check", Input).value)
        pass

    @on(Button.Pressed, "#install-net-button")
    @work
    async def check_net_install(self) -> None:
        # Unlock ISO select when this has been approved.
        net_install_OK = False
        self.notify(f"Checking for NET 9 being installed...")
        await asyncio.sleep(0.2)

        # TEST FORCE INSTALL.
        # try:
        #     game_updater_utils.dotnet_installer()
        # except Exception as e:
        #     self.query_one("#net-status", Label).update(
        #         f"[bold]Status: {e}")
        #     print(e)
        #     self.query_one("#install-net-button", Button).disabled = True
        #     return

        # Check for dotnet 9 first. Pass if it exists.
        if game_updater_utils.dotnet_checker():
            self.query_one("#net-status", Label).update(
                "[bold]Status: OK!")
            # Lock off button to prevent re-install or checks.
            self.query_one("#install-net-button", Button).disabled = True
            net_install_OK = True

            # Notify.
            self.app.clear_notifications()
            self.notify(f"NET 9 detected! Select an ISO file next.")
        else:
            self.notify(f"Status: Failure. Installing NET 9.0 for you...")
            self.query_one("#net-status", Label).update(
                "[bold]Status: Failure. Installing NET 9.0 for you...")
            # Install NET 9.0 for them. Possibly restart to get the program into the path.
            try:
                game_updater_utils.dotnet_installer()
                # Run restart?
            except Exception as e:
                self.query_one("#net-status", Label).update(
                    f"[bold]Status: {e}")
                self.query_one("#install-net-button", Button).disabled = True
                self.notify(f"Status: {e}")
                print(e)

        if net_install_OK:
            self.query_one("#select-iso-button", Button).disabled = False
            self.query_one("#select-iso-button", Button).tooltip = None
        pass

    @work
    async def update_patch_iso_buttons(self, iso_is_valid) -> None:
        if iso_is_valid:
            self.app.query_one("#top-bar", ContentSwitcher).children[6].disabled = False
            self.query_one("#iso-status", Label).update("[bold]Status: OK! Go to the Install tab to download and install patcher files.")
            self.notify(f"[bold]Status: OK! Go to the Install tab to download and install patcher files.")
        else:
            # Else, validity check entirely fails.
            self.query_one("#iso-status", Label).update(
                "[bold]Failure: this file is invalid. Please select a valid NTSC Sonic Riders (GameCube) copy.")
            self.notify(f"[bold]Failure: this file is invalid. Please select a valid NTSC Sonic Riders (GameCube) copy.")
        pass

    @on(Button.Pressed, "#select-iso-button")
    @work
    async def select_iso(self) -> None:
        self.app.clear_notifications()
        # Open file picker, user selects file.
        if iso_path_to_use := await self.app.push_screen_wait(
                FileOpen(
                    location=".",
                    default_file="Sonic Riders (USA) (En,Ja,Fr,De,Es,It).iso",
                    must_exist=True,
                    filters=Filters(
                        ("ISO file", lambda p: p.suffix.lower() == ".iso" and set(p.suffixes) != {".nkit", ".iso"}),
                        ("NKIT ISO", lambda p: set(p.suffixes) == {".nkit", ".iso"}),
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
                self.update_patch_iso_buttons(True)
            elif ISO_INVALID_MESSAGE not in iso_validity.failure_descriptions:
                # If not a completely invalid ISO, attempt to patch NKIT/CISO/RVZ.
                # Use correct tool.

                # TEMPORARY: If CISO, direct users to CISO tool in externals instead.
                if iso_validity.failure_descriptions[0] == ".ciso":
                    self.query_one("#iso-status", Label).update(
                        "[bold]CISOs are currently not automatically convertible. "
                        "Use GC_CISO_Converter_Win in the externals folder to create an ISO, then use that ISO for this step.")
                    return
                new_iso_path = game_updater_utils.convert_iso_from_format(iso_path_to_use, iso_validity.failure_descriptions[0])

                # Error handling for if this never gets converted.
                if new_iso_path is None:
                    self.query_one("#iso-status", Label).update("[bold]Failure: This file could not be converted for some reason.")
                    return
                elif new_iso_path == "flatpak":
                    self.query_one("#iso-status", Label).update(
                        "[bold]Failure: flatpak is not installed. Please install it using your package manager and try again.")
                    return
                elif new_iso_path == "dolphintool":
                    self.query_one("#iso-status", Label).update(
                        "[bold]Failure: Dolphin is not installed. Please install either the official Dolphin Emulator or Riders Dolphin Ishiiruka with flatpak, then try again.")
                    return

                # Once ISO created, try to validate again.
                self.query_one("#iso-path-input-check", Input).value = str(new_iso_path)
                iso_validity = self.query_one("#iso-path-input-check", Input).is_valid

                self.update_patch_iso_buttons(iso_validity)
            else:
                self.update_patch_iso_buttons(False)
                pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            # case "patch-iso-button":
            #     # First, validate if this is even properly checked to patch.
            #     iso_existence = self.query_one("#iso-path-input-check", Input).is_valid
            #     if iso_existence:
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