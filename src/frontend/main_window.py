# This is our main frontend window. Things branch from here.

from datetime import datetime

from textual.app import App, ComposeResult
from textual.containers import Horizontal, VerticalScroll, ScrollableContainer
from textual.widgets import Digits, Welcome, Button, Collapsible, Label, Header, Footer, ContentSwitcher, DataTable, Markdown
from textual import events

# Our imports
from packages_page import Packages
from home_page import HomePage
from gamedata_page import GameData
from settings_page import SettingsPage

# Add buttons here.
# NOTE: You must add the subtitle yourself.
CONTENT_SWITCH_BUTTONS = [
    ("Home", "home"),
    ("Packages", "packages"),
    ("Game Data", "game-data"),
    ("Riders Network", "riders-network"),
    ("Settings", "settings")
]

class SSMainApp(App):
    CSS_PATH = "tcss/content_switcher.tcss"

    def compose(self) -> ComposeResult:
        # Header isn't wide enough for 3 digits + AM/PM, figure that out
        yield Header(show_clock=True, time_format="%I:%M %p")

        # Loop all labels to add here from our constants.
        with Horizontal(id="buttons"):
            for label, ID in CONTENT_SWITCH_BUTTONS:
                yield Button(label, id=ID)

        with ContentSwitcher(initial="home"):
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


        yield Footer()

    def on_mount(self) -> None:
        # On startup, essentially.
        self.title = "SpeedshoeStrap"
        self.sub_title = "Home"

    def on_button_pressed(self, event: Button.Pressed) -> None:
        try:
            self.query_one(ContentSwitcher).current = event.button.id
        except Exception as e:
            # If another module uses on_button_pressed, it will enter here. So don't let it.
            print(e)
            return

        # Switch subtitle to whatever button in content switcher was pressed
        # Possibly here, init whatever else needs to happen when these are open? Or find some way of doing that.
        match event.button.id:
            case "home":
                self.sub_title = "Home"
            case "packages":
                self.sub_title = "Package Manager"
            case "game-data":
                self.sub_title = "Game Data"
            case "riders-network":
                self.sub_title = "Riders Network"
            case "settings":
                self.sub_title = "Settings"
            case _:
                pass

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