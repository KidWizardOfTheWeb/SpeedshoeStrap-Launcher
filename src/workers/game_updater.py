import subprocess
import sys
import time
from pathlib import Path
# Our TE update script, redone.

from game_updater_utils import dotnet_checker, get_dolphin_directory, get_vanilla_iso_path, convert_iso_from_format

# We use textual, so we send signals back from here to display on frontend.


# 1. Requirements detection
def get_requirements():
    # Instead of doing defined paths, we are going to have the user set a path to their iso in the settings.
    # Retrieve this first before doing anything else.
    # Get ISO absolute path from config file:
    try:
        get_vanilla_iso_path()
    except Exception as e:
        # If no path found, direct the user to where they should set a path.
        print(e)
        pass

    # They also need a path to SRN-Dolphin installed by the program so get wherever that's set.
    get_dolphin_directory()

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
def convert_iso_to_base():
    # Get dolphin build + dolphintool.exe
    # Use that to convert ISO to base, if not already.

    convert_iso_from_format(Path())
    pass

# 3. Connect to server.
def server_test():
    # Attempt to ping server.
    # If not available, use backup servers as needed.
    pass

# 4. Retrieve content.
def retrieve_assets():
    # Get assets ZIP (better than individual files) and unzip.
    pass

# 5. Patch ISO.
def patch_iso():
    # Use sewer's patcher and subproc patching.
    pass

# 6. Any extra processes post-update should be done here.
def cleanup():
    # Set config newly created ISO to the default ISO used after this is done.

    pass

# Launch all processes from here.
# Pass in the current app for signalling needs with post message and threading.
def update_proc_handler(app):
    get_requirements()
    convert_iso_to_base()
    server_test()
    retrieve_assets()
    patch_iso()
    cleanup()
    pass