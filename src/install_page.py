from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import Log, Input, ContentSwitcher
from textual import events, work, on
import asyncio
from requests_futures.sessions import FuturesSession
import datetime
from pathlib import Path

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
        log.disabled = True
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
            release_path, game_ver_str = game_updater.server_test(session)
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
            asset_retrieve_start_time = datetime.datetime.now()
            log.write_line(f"Retrieving Assets from game server started at: {asset_retrieve_start_time}.\nThis may take a while, please wait...")
            await asyncio.sleep(0.2)
            assets_resp = game_updater.retrieve_assets(session, release_path)
        except AssertionError as e:
            # If we cannot assert that we can write in this directory, this should throw an error.
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            return

        # Unzip assets.
        try:
            asset_retrieve_end_time = datetime.datetime.now()
            asset_retrieve_elapsed_time = str(asset_retrieve_end_time - asset_retrieve_start_time)
            log.write_line(f"Assets received in: {asset_retrieve_elapsed_time}\nUnzipping patcher files...")
            await asyncio.sleep(0.2)
            game_updater.unzip_assets(assets_resp)
        except AssertionError as e:
            # If we cannot assert that we can write in this directory, this should throw an error.
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            return

        # Run sewertool to patch
        try:
            log.write_line(f"Patcher files unzipped! Now patching vanilla Sonic Riders to the latest Tournament Edition build...")
            await asyncio.sleep(0.2)
            path_to_iso = Path(self.app.path_to_selected_iso)
            output_iso_path = game_updater.patch_iso(path_to_iso)
        except Exception as e:
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            return

        # Cleanup any leftover patch files to save space, if requested.
        try:
            log.write_line(f"Game is patched!!\nThe ISO is located in: {output_iso_path}\nCleaning up and deleting Asset files to clear space...")
            await asyncio.sleep(0.2)
            game_updater.cleanup()
        except Exception as e:
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            return

        log.write_line(f"Finished cleaning up. Enjoy your game!")
        await asyncio.sleep(0.2)
        connect_end = datetime.datetime.now()
        connect_diff = str(connect_end - connect_start)
        log.write_line(f"Patch process finished in: {connect_diff}")
        await asyncio.sleep(0.2)

        # Patch notes url
        try:
            url_path = game_updater.get_patchnotes_url(session, release_path)
            log.write_line(f"Patch notes can be found at: {url_path}")
            await asyncio.sleep(0.2)
        except Exception as e:
            log.write_line(f"{e}")
            await asyncio.sleep(0.2)
            self.notify(f"Exception: {e}")
            return

        log.write_line(f"You can now close the patcher completely.")
        await asyncio.sleep(0.2)

        # Jump to finishing page.
        # self.app.query_one(ContentSwitcher).current = "home"

