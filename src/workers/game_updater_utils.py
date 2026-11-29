import platform
import subprocess
import sys
import time
import os
import requests
from pathlib import Path
import shutil
import hashlib

from constants import SONIC_RIDERS_SHA1, DOLPHIN_EXE, DOLPHIN_TOOL, DOLPHIN_EXE_PATH, DOLPHINTOOL_EXE_PATH, DOTNET_INSTALL_CHECK, DOTNET_URLS, TEMP_DIR

# For mac and linux, this helps explain that they need to manually install it for their system.
class CannotInstallDotNet(Exception):
    pass

def check_if_file_exists(path_to_check, success_txt="", error_txt="", ignore_error=None):
    try:
        open(path_to_check)
        print("Verified file: " + os.path.basename(path_to_check))
        if success_txt:
            print(success_txt)
        return True
    except FileNotFoundError:
        print("File not found: " + os.path.basename(path_to_check))
        if error_txt:
            print(error_txt)
        # if not ignore_error:
        #     sys.exit()
        return False

def validate_and_update_files(hash_file, hash_path, file_string):
    if check_if_file_exists(path_to_check=hash_path, ignore_error=True):
        with open(hash_path, 'r') as file:
            if file.read() == hash_file.text:
                print("\r" + file_string[1] + " matches server version. Skipping...\n")
                return
        pass
    if hash_file.status_code == 200 and hash_file.content:
        print("Downloading " + file_string[0] + ", writing to directory...")
        with open(hash_path, "wb") as hashJSON:
            hashJSON.write(hash_file.content)
        print(file_string[1] + " written to patcher. Verifying file...")
        check_if_file_exists(path_to_check=hash_path)
        print("")
    pass


# This should check for .NET 9 in the future. Currently .NET 7.
def dotnet_checker():
    # Run this command in cmd if not detected from dotnet list sdks
    ans = subprocess.run(DOTNET_INSTALL_CHECK, capture_output=True, text=True)

    # List of SDKs
    sdk_list = ans.stdout.splitlines()

    # Clean list here.
    # We only need the first digit from the versions, so we return those here.
    # SDK Version
    # sdk_list = [version[0].split(" [")[0] for version in sdk_list]

    # list runtimes version
    version_list = [version.split()[1] for version in sdk_list]

    # Get major versions, ensure we have 9
    major_version_list = [version.split(".")[0] for version in version_list]

    if ans.returncode == 0:
        # If this runs, we have a runtime. Check it here.
        if "9" in major_version_list:
            return True
        else:
            return False
    else:
        return False

def dotnet_installer():
    # Use requests to get proper runtime EXE, then run it locally.
    # Find platform machine type & OS.
    os_ver = platform.system()
    if platform.machine().endswith('64'):
        install_ver = "arm" if "arm" in platform.machine().lower() else "64"
    else:
        install_ver = "32"

    # Install correct executable
    # If windows, GET request exe and install so we don't have to dance around admin privileges.
    # This might occur still but just get it.
    request_url = DOTNET_URLS[install_ver]
    if os_ver.lower() == "windows":
        try:
            with requests.get(request_url) as net_response:
                # Ensure status does not fail us.
                net_response.raise_for_status()

                # Create local path to store using name of url.
                path_to_installer = Path(os.getcwd(), TEMP_DIR)
                os.makedirs(path_to_installer, exist_ok=True)

                installer_file_name = request_url.split("/")[-1]
                path_to_exe = Path(path_to_installer, installer_file_name)

                # Write data to exe.
                with open(path_to_exe, "wb") as executable:
                    executable.write(net_response.content)

                # Run exe.
                subprocess.run([path_to_exe, "/passive"], capture_output=True, text=True)

                # Clean up after ourselves here.
                shutil.rmtree(path_to_installer)
        except Exception as e:
            # Sends this exception to GUI to be seen.
            raise CannotInstallDotNet(e)
    # If Mac or Linux, unfortunately they will have to install it themselves.
    elif os_ver.lower() == "linux":
        raise CannotInstallDotNet("Linux detected. Please visit https://dotnet.microsoft.com/en-us/download/dotnet/9.0 and manually install .NET Runtime or .NET SDK, then restart the patcher.")
    elif os_ver.lower() == "darwin":
        raise CannotInstallDotNet("Mac detected. Please visit https://dotnet.microsoft.com/en-us/download/dotnet/9.0 and manually install .NET Runtime or .NET SDK, then restart the patcher.")
    else:
        raise CannotInstallDotNet("Unknown OS. Please visit https://dotnet.microsoft.com/en-us/download/dotnet/9.0 and manually install .NET Runtime or .NET SDK, then restart the patcher.")
    pass

def get_dolphin_directory():
    # This time it's embedded in the launcher, so we don't have to worry about different ones.
    pass

def run_dolphin_checksum(file_to_check, target_checksum):
    # Run SHA1 checksum.
    with open(file_to_check, "rb") as file:
        result = hashlib.file_digest(file, "sha1")
        if target_checksum in result.hexdigest():
            print("Success! Checksum matches a vanilla copy of Sonic Riders (GameCube, USA).\n")
            # Return true and a checksum copy.
            return True, result
        else:
            print("Checksum did not match the value of a vanilla copy of Sonic Riders (GameCube, USA).\n")
            # Return false and a checksum copy.
            return False, result

    # Dolphin can do this, but we don't need it.
    # Use path to dolphin, match checksum for game.
    # ans = subprocess.run([DOLPHINTOOL_EXE_PATH, "verify", "-i", file_to_check, "-a", "sha1"], capture_output=True, text=True)
    # if target_checksum in ans.stdout:
    #     print("Success! Checksum matches a vanilla copy of Sonic Riders (GameCube, USA).\n")
    #     # Return true and a checksum copy.
    #     return True, ans.stdout.strip()
    # else:
    #     print("Checksum did not match the value of a vanilla copy of Sonic Riders (GameCube, USA).\n")
    #     # Return false and a checksum copy.
    #     return False, ans.stdout.strip()

    # If checksum is not valid, this could still possibly be a valid file. Continue to check if conversions work.
    pass

def get_vanilla_iso_path(path_to_check):
    # The path to their vanilla ISO.

    # If not in config, have user select file first.
    # Run checksum
    #
    print()
    pass

def set_vanilla_iso_path():
    # Set a new path in the user's config to the vanilla ISO.
    pass

def convert_iso_from_format(path_to_iso):
    # Check the file type header instead of what the user named it.
    # A user has a high chance of renaming it just to "correct" the type, so we cover for that here.

    format_type = None

    # If RVZ, convert with dolphintool.exe
    # If NKIT, use sewer converter.
    # If CISO, use null converter.
    # If ISO, confirm this is vanilla first.
    match format_type:

        case _:
            pass

    pass