# This is our main frontend window. Things branch from here.
from textual.app import App, ComposeResult
from textual.containers import Horizontal, ScrollableContainer
from textual.widgets import Button, Label, Header, Footer, ContentSwitcher, Checkbox
from textual.reactive import reactive

# Our imports
from packages_page import Packages
from home_page import HomePage
from gamedata_page import GameData
from settings_page import SettingsPage
from setup_page import SetupPage
from install_page import InstallPage

# Add buttons here.
# (subtitle, id)
CONTENT_SWITCH_BUTTONS = [
    ("Home", "home"),
    # ("Packages", "packages"),
    # ("Game Data", "game-data"),
    # ("Riders Network", "riders-network"),
    # ("Settings", "settings"),
    ("Setup", "setup"),
    ("Install", "install"),

]

class SSMainApp(App):
    path_to_selected_iso = reactive(0)
    CSS_PATH = "frontend/tcss/content_switcher.tcss"

    def compose(self) -> ComposeResult:
        # Header isn't wide enough for 3 digits + AM/PM, figure that out
        yield Header(show_clock=True, time_format="%I:%M %p")

        # Loop all labels to add here from our constants.
        with Horizontal(id="buttons"):
            for label, ID in CONTENT_SWITCH_BUTTONS:
                yield Button(label, id=ID)

        with ContentSwitcher(initial="home", id="top-bar"):
            with ScrollableContainer(id="home"):
                # Home page.
                # Display... something.
                # Like what needs to be here, news? Something? Idk.
                yield HomePage()
            with ScrollableContainer(id="packages"):
                # Packages brought to you by SpeedshoeStrap.
                # Can install/update/manage services here.
                yield Packages()
            with ScrollableContainer(id="game-data"):
                # Game history and player data.
                # Uses RidersPyTools to record data.
                yield GameData()
            with ScrollableContainer(id="riders-network"):
                # Uses Sonic Riders Network to matchmake, report scores, etc.
                # This is gonna be a lot of work.
                yield Label("Must have a SRN account to access.")
            with ScrollableContainer(id="settings"):
                # Launcher settings.
                yield SettingsPage()
            with ScrollableContainer(id="setup"):
                # Set up dependencies, ISO.
                yield SetupPage()
            with ScrollableContainer(id="install") as install_container:
                # Install log page that does installation.
                install_container.disabled = True
                yield InstallPage()

        yield Footer()

    def on_mount(self) -> None:
        # On startup, essentially.
        self.title = "SpeedshoeStrap"
        self.sub_title = "Home"

    def on_button_pressed(self, event: Button.Pressed) -> None:
        try:
            # Hack to check for install page being enabled or disabled.
            # THIS SHOULD ONLY BE ENABLED IF SETUP IS COMPLETED, ADD CHECKS FOR THAT.
            if event.button.id == "install":
                if self.query_one(ContentSwitcher).children[6].is_disabled:
                    self.notify(message="Please finish all requirements on the Setup tab first!", title="ERROR")
                    return
                else:
                    self.app.clear_notifications()

            # FORCE THE "I AGREE" CHECKBOX TO BE CHECKED. Users MUST read. No exceptions.
            checkbox_state = self.query_one("#i-agree-txt", Checkbox).value

            # If box is not checked, or if it is checked and they try to go back, don't.
            if not checkbox_state:
                self.notify(message="Please check the box to show you have read the terms and conditions!", title="ERROR")
                return

            if event.button.id == "home" and checkbox_state:
                return

            # Set current content to the event button's ID.
            self.query_one(ContentSwitcher).current = event.button.id
        except Exception as e:
            # If another module uses on_button_pressed, it will enter here. So don't let it.
            print(e)
            return

        # Switch subtitle to whatever button in content switcher was pressed
        # Possibly here, init whatever else needs to happen when these are open? Or find some way of doing that.
        self.sub_title = event.button.id.title()

        # async def on_key(self) -> None:
    #     await self.mount(Welcome())
    #     self.query_one(Button).label = "YES!"

    # def on_button_pressed(self) -> None:
    #     self.exit()

    # def on_ready(self) -> None:
    #     self.update_clock()
    #     self.set_interval(1, self.update_clock)
    #
    # def update_clock(self) -> None:
    #     clock = datetime.now().time()
    #     self.query_one(Digits).update(f"{clock:%T}")


if __name__ == "__main__":
    app = SSMainApp()
    app.run()