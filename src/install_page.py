from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import Log
from textual import events, work, on
import asyncio
from requests_futures.sessions import FuturesSession
import datetime

from workers import game_updater

# This page runs the final installation log. There is NOTHING ELSE HERE (for now).
class InstallPage(Widget):
    def compose(self) -> ComposeResult:
        # self.tooltip = "Must finish setup in the \"Setup\" Tab!"
        yield Log(id="updater-log", auto_scroll=True)

    def on_mount(self) -> None:
        log = self.query_one(Log)
        log.write_line(f"Click here to start the download, install, and game patching process.")

    @on(events.Click, "#updater-log")
    @work(exclusive=True)
    async def start_log_update(self) -> None:
        log = self.query_one(Log)
        connect_start = datetime.datetime.now()
        log.write_line(f"Patch process started at: {connect_start}")
        await asyncio.sleep(0.2)

        # Checks for if ISO is vanilla and if dotnet 9.0 is installed.
        # Our homebrewed SRN-Dolphin should be installed locally as well, so no need to check that.
        try:
            log.write_line("Checking for requirements...")
            await asyncio.sleep(0.2)

            game_updater.get_requirements(self.app)

            log.write_line("Requirements OK!")
            await asyncio.sleep(0.2)
        except AssertionError as e:
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            print(e)
            return
        except Exception as e:
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            print(e)
            return

        # Start a network session for asset retrieval.
        session = FuturesSession()

        # Attempt to ping the endpoints for the server.
        try:
            game_ver_str = game_updater.server_test(session)
            log.write_line(f"Server game version is: {game_ver_str}")
            await asyncio.sleep(0.2)
        except AssertionError as e:
            # Connecting to server failed somehow. Ask to retry or quit.
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            print(e)
            return

        # Download assets from server to correct place
        try:
            game_updater.retrieve_assets(session)
        except AssertionError as e:
            # If we cannot assert that we can write in this directory, this should throw an error.
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            return

        # Run sewertool to patch
        try:
            pass
            # game_updater.patch_iso("")
        except Exception as e:
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            return

        # Cleanup any leftover patch files to save space, if requested.

        try:
            game_updater.cleanup()
        except Exception as e:
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            return

        connect_end = datetime.datetime.now()
        connect_diff = str(connect_end - connect_start)
        log.write_line(f"Patch process finished in: {connect_diff}")
        await asyncio.sleep(0.2)

