# Our TE update script, redone.
# from game_updater_utils import dotnet_checker, get_dolphin_directory, get_vanilla_iso_path, convert_iso_from_format
import io
import shutil
import os
import stat
import zipfile

from .game_updater_utils import *

# This does work, problem is pycharm does not read it as valid for some reason. Probably a pathing issue.
from constants import (SEWER_TOOL_EXE, SEWER_TOOL_DIR, SERVER_ENDPOINT, RELEASE_BUILD_PATH, ASSETS_FILE, PATCH_VER_FILE,
                       PATCH_NOTES_FILE, ISO_OUTPUT_NAME, OUTPUT_DIR, TEMP_DIR, PATCH_NOTES_URL)

import requests
from requests_futures.sessions import FuturesSession

# 1. Requirements detection
def get_requirements(app):
    # Instead of doing defined paths, we are going to have the user set a path to their iso in the settings.
    # Retrieve this first before doing anything else.
    # Get ISO absolute path from config file:
    try:
        if not os.path.isfile(app.path_to_selected_iso):
            raise Exception("Invalid path.")
    except Exception as e:
        # If no path found, direct the user to where they should set a path.
        raise Exception(e)

    # Check for dotnet for patcher reqs
    try:
        dotnet_checker()
    except Exception as e:
        # If the right dotnet build wasn't found, cancel this process. It should be installed by now.
        raise Exception(e)
    pass

# 3. Connect to server.
def server_test(session):
    # Attempt to ping server.
    # If not available, use backup servers as needed.

    # Start a session.
    # First, get the current patch path from the text file.
    # This text file gets the Linux path to the latest public patch
    # Add functionality to get dev_build_path.txt in the future.
    try:
        release_build_future = session.get(SERVER_ENDPOINT + RELEASE_BUILD_PATH)
        release_build_resp = release_build_future.result()
        assert release_build_resp.status_code == 200, release_build_resp.status_code

        # The result can be HTML if the files does NOT exist. Check this.
        if "<!doctype html>" in release_build_resp.text.lower():
            raise AssertionError("EXCEPTION: No current version found, or the server is down. "
                                 "Contact @kid.chameleon in the Sonic Riders Competitive discord server immediately.")
    except AssertionError as e:
        raise AssertionError(e)
    except Exception as e:
        raise Exception(e)

    # Use this path for the rest of the URLs.
    release_build_path = release_build_resp.text.strip()

    vers_resp = session.get(SERVER_ENDPOINT + release_build_path + PATCH_VER_FILE)
    assert vers_resp.result().status_code == 200, vers_resp.result().status_code

    return release_build_path, vers_resp.result().text.strip()

# 4. Retrieve content.
def retrieve_assets(session, release_path):
    # Get assets ZIP (better than individual files) and unzip.

    # Create future
    assets_future = session.get(SERVER_ENDPOINT + release_path + ASSETS_FILE)

    # Block for result.
    assets_resp = assets_future.result()

    # Assert for return success.
    assert assets_resp.status_code == 200, assets_resp.status_code

    # # Path to root in sewer tool dir, which will unzip to Assets folder.
    # path_to_assets = Path(SEWER_TOOL_DIR)
    #
    # # Write and unzip at the same time.
    # with zipfile.ZipFile(io.BytesIO(assets_resp.content)) as zf:
    #     zf.extractall(path_to_assets)
    return assets_resp

# 4a. Unzip what was just retrieved.
def unzip_assets(assets_resp):
    path_to_assets = Path(SEWER_TOOL_DIR)

    # Write and unzip at the same time.
    with zipfile.ZipFile(io.BytesIO(assets_resp.content)) as zf:
        zf.extractall(path_to_assets)

# 5. Patch ISO.
def patch_iso(output_path):
    # Use sewer's patcher and subproc patching.
    try:

        if platform.system().lower() != "win32":
            home_dir = os.path.expanduser("~")
            file_path = home_dir + "/.dotnet/dotnet"
            # Get current file permissions
            current_permissions = os.stat(SEWER_TOOL_EXE).st_mode

            # Add execute permissions for user, group, and others
            os.chmod(SEWER_TOOL_EXE, current_permissions | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

            ans = subprocess.run(
                [file_path, SEWER_TOOL_EXE, "PatchGame", "--rom", output_path], text=True)
        else:
            # Run the Sewer56Patcher CLI command to patch ROMs to TE here
            ans = subprocess.run(
            [SEWER_TOOL_EXE, "PatchGame", "--rom", output_path], text=True)

        # Locate the output file, move it from temp to output.
        if ans:
            # Path of where output would be
            new_iso_file = Path(output_path.parent.resolve(), ISO_OUTPUT_NAME)

            # Handles all ISOs generated in temp so we can delete them later to save space.
            # if "temp" in output_path.parts:
            # Move to "output" folder.
            # If folder exists, delete the contents, then remake the folder.
            if os.path.isdir(OUTPUT_DIR):
                shutil.rmtree(OUTPUT_DIR)
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            shutil.move(new_iso_file, OUTPUT_DIR)
            return Path(OUTPUT_DIR, ISO_OUTPUT_NAME)
            # else:
            #     # Base case to return the output instead.
            #     return new_iso_file
        elif not ans:
            raise Exception("Sewer patcher failed to run. Please check with our discord server for more.")
        # if ans:
        #     print("\nGame is fully done patching!!")
        # else:
        #     print("Something went wrong when patching to TE. Please ensure you have write permissions "
        #           "in this directory, or move the entire dolphin build folder to another directory. You also might not have installed dotnet 7 runtime.\n"
        #           "Recommended actions: Move dolphin build folder to documents or downloads, or download and install dotnet 7 runtime.\n"
        #           "Do NOT move to the root or program files folders."
        #           "ERROR LEVEL: Extremely unlikely.")
    except subprocess.CalledProcessError as e:
        print(f"Command failed with return code {e.returncode}")
        print("Ensure that you have Sewer56.Patcher.Riders.Cli.exe included with your Dolphin build. Closing now."
              "ERROR LEVEL: Unlikely.")
    pass

# 6. Any extra processes post-update should be done here.
def cleanup():
    # Delete asset files once finished.
    path_to_assets = Path(SEWER_TOOL_DIR, "Assets")
    shutil.rmtree(path_to_assets)

    # For nkits
    path_to_processed = Path(SEWER_TOOL_DIR, "Processed")
    if path_to_processed.is_dir():
        shutil.rmtree(path_to_processed)

    # Temp folder clearing
    if TEMP_DIR.is_dir():
        shutil.rmtree(TEMP_DIR)
    pass

def get_patchnotes_url(session, release_path):
    # Get patch notes URL.
    patch_url_future = session.get(SERVER_ENDPOINT + release_path + PATCH_NOTES_URL)

    # Block for result.
    patch_url_resp = patch_url_future.result()

    # Assert for return success.
    assert patch_url_resp.status_code == 200, patch_url_resp.status_code

    return patch_url_resp.text.strip()

# Launch all processes from here.
# Pass in the current app for signalling needs with post message and threading.

# DEPRECATED, for now.
# async def update_proc_handler(app):
#     # Checks for if ISO is vanilla and if dotnet 9.0 is installed.
#     # Our homebrewed SRN-Dolphin should be installed locally as well, so no need to check that.
#     log_window = app.query_one("#updater-log", Log)
#     try:
#         log_window.write_line("Checking for requirements...")
#         await asyncio.sleep(0.2)
#         get_requirements(app)
#         await asyncio.sleep(0.2)
#         log_window.write_line("Requirements OK!")
#     except AssertionError as e:
#         print(e)
#         return
#     except Exception as e:
#         print(e)
#         pass
#     # Deprecated step
#     # convert_iso_to_base()
#
#     # Start a network session for asset retrieval.
#     session = FuturesSession()
#
#     # Attempt to ping the endpoints for the server.
#     try:
#         server_test(session)
#     except AssertionError as e:
#         # Connecting to server failed somehow. Ask to retry or quit.
#         print(e)
#         return
#
#     # Download assets from server to correct place
#     try:
#         retrieve_assets(session)
#     except AssertionError as e:
#         # If we cannot assert that we can write in this directory, this should throw an error.
#         print(e)
#         return
#
#     # Run sewertool to patch
#     patch_iso()
#
#     # Cleanup any leftover patch files to save space, if requested.
#     cleanup()
#     pass
