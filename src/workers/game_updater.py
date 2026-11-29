import subprocess
import sys
import time
from pathlib import Path
# Our TE update script, redone.
# from game_updater_utils import dotnet_checker, get_dolphin_directory, get_vanilla_iso_path, convert_iso_from_format
from textual.widgets import Input
from .game_updater_utils import *

# This does work, problem is pycharm does not read it as valid for some reason. Probably a pathing issue
from constants import SONIC_RIDERS_SHA1, DOLPHIN_EXE, DOLPHIN_TOOL, DOLPHIN_EXE_PATH, DOLPHINTOOL_EXE_PATH


import requests
from requests_futures.sessions import FuturesSession

# 1. Requirements detection
def get_requirements(app):
    # Instead of doing defined paths, we are going to have the user set a path to their iso in the settings.
    # Retrieve this first before doing anything else.
    # Get ISO absolute path from config file:
    try:
        path_to_check = app.query_one("#iso-path-input-check", Input).value

        # Use this to get the current item in the bar/in the config files
        get_vanilla_iso_path(path_to_check)

        # Use dolphintool and get a checksum (already done when adding a valid game).
        # game_updater_utils.run_dolphin_checksum(path_to_check, SONIC_RIDERS_SHA1)
    except Exception as e:
        # If no path found, direct the user to where they should set a path.
        print(e)
        pass

    # Check for dotnet for patcher reqs
    try:
        dotnet_checker()
    except Exception as e:
        # If the right dotnet build wasn't found, install it for them, no questions asked this time.
        print(e)
        # Restart the process after for a clean subprocess.
        pass

    pass

# 2. Set up ISO for conversion.
# DEPRECATED STEP.
# def convert_iso_to_base():
#     # Get dolphin build + dolphintool.exe
#     # Use that to convert ISO to base, if not already.
#
#     # convert_iso_from_format(Path())
#     pass

# 3. Connect to server.
def server_test(session):
    # Attempt to ping server.
    # If not available, use backup servers as needed.

    # Store time start
    connect_start = time.time()

    # Start a session.
    vers_resp = session.get("https://lilggamegenius.net/srte-testing/patchver.txt")
    assert vers_resp.result().status_code == 200, vers_resp.result().status_code

    # Store time for end of session.
    connect_end = time.time()
    connect_diff = connect_end - connect_start
    pass

# 4. Retrieve content.
def retrieve_assets(session):
    # Get assets ZIP (better than individual files) and unzip.
    #

    pass

# 5. Patch ISO.
def patch_iso():
    # Use sewer's patcher and subproc patching.
    pass

# 6. Any extra processes post-update should be done here.
def cleanup():
    # Set config newly created ISO to the default ISO used after this is done.
    # Delete asset files once finished.
    pass

# Launch all processes from here.
# Pass in the current app for signalling needs with post message and threading.
def update_proc_handler(app):
    # Checks for if ISO is vanilla and if dotnet 9.0 is installed.
    # Our homebrewed SRN-Dolphin should be installed locally as well, so no need to check that.
    try:
        get_requirements(app)
    except AssertionError as e:
        print(e)
        return
    except Exception as e:
        print(e)
        pass
    # Deprecated step
    # convert_iso_to_base()

    # Start a network session for asset retrieval.
    session = FuturesSession()

    # Attempt to ping the endpoints for the server.
    try:
        server_test(session)
    except AssertionError as e:
        # Connecting to server failed somehow. Ask to retry or quit.
        print(e)
        return

    # Download assets from server to correct place
    try:
        retrieve_assets(session)
    except AssertionError as e:
        # If we cannot assert that we can write in this directory, this should throw an error.
        print(e)
        return

    # Run sewertool to patch
    patch_iso()

    # Cleanup any leftover patch files to save space, if requested.
    cleanup()
    pass