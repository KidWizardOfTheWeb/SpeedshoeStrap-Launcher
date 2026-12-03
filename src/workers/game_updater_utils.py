import platform
import subprocess
import time
import os
import stat
import requests
from pathlib import Path
import shutil
import hashlib

from constants import SONIC_RIDERS_SHA1, TEMP_DIR, DOTNET_INSTALL_CHECK, DOTNET_URLS, DOTNET_SH_URL, DOTNET_INSTALL_CMD, \
    SEWER_TOOL_EXE, WIT_EXE_PATH, NKIT_RECOVER_EXE_PATH, NKIT_PROCESSED_PATH, DOLPHINTOOL_EXE_PATH, DOLPHIN_TOOL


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
    try:
        ans = subprocess.run(DOTNET_INSTALL_CHECK, capture_output=True, text=True)
    except Exception as e:
        return False

    # List of SDKs
    sdk_list = ans.stdout.splitlines()

    # Clean list here.
    # We only need the first digit from the versions, so we return those here.
    if platform.system().lower() == "win32":
        # list runtimes version
        version_list = [version.split()[1] for version in sdk_list]

        # Get major versions, ensure we have 9
        major_version_list = [version.split(".")[0] for version in version_list]
    else:
        # SDK Version (calling it major version list for simplicity's sake.)
        major_version_list = [version[0].split(" [")[0] for version in sdk_list]

    if ans.returncode == 0:
        # If this runs, we have a runtime. Check it here.
        if "9" in major_version_list:
            return True
        else:
            # Check $HOME/.dotnet on non-windows machines. Break if already checking $HOME/.dotnet
            if platform.system().lower() != "win32":
                return False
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
    if os_ver.lower() == "win32":
        try:
            request_url = DOTNET_URLS[install_ver]
            with requests.get(request_url) as net_response:
                # Ensure status does not fail us.
                net_response.raise_for_status()

                # Create local path to store using name of url.
                path_to_installer = TEMP_DIR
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
    # If Mac or Linux, use the shell script
    elif os_ver.lower() == "darwin" or os_ver.lower() == "linux":
        with requests.get(DOTNET_SH_URL) as net_response:
            # Ensure status does not fail us.
            net_response.raise_for_status()

            # Create local path to store using name of url.
            os.makedirs(TEMP_DIR, exist_ok=True)
            path_to_installer = TEMP_DIR
            os.makedirs(path_to_installer, exist_ok=True)

            path_to_sh = Path(path_to_installer, 'dotnet-install.sh')

            # Write data to exe.
            with open(path_to_sh, "wb") as executable:
                executable.write(net_response.content)

            # Get current file permissions
            current_permissions = os.stat(path_to_sh).st_mode

            # Add execute permissions for user, group, and others
            os.chmod(path_to_sh, current_permissions | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            # Run exe.
            subprocess.run([path_to_sh, "--channel", "9.0"], capture_output=True, text=True)

            # Clean up after ourselves here.
            shutil.rmtree(path_to_installer)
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

def nkit_conversion_proc(path_to_iso, output_path):
    # Sewer tool NKIT patching
    try:
        if platform.system().lower() != "win32":
            home_dir = os.path.expanduser("~")
            file_path = home_dir + "/.dotnet/dotnet"
            # Get current file permissions
            current_permissions = os.stat(SEWER_TOOL_EXE).st_mode

            # Add execute permissions for user, group, and others
            os.chmod(SEWER_TOOL_EXE, current_permissions | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

            ans = subprocess.run(
                [file_path, SEWER_TOOL_EXE, "ConvertNKit", "--src", path_to_iso, "--tgt", output_path], text=True)
        else:
            ans = subprocess.run(
                [SEWER_TOOL_EXE, "ConvertNKit", "--src", path_to_iso, "--tgt", output_path], text=True)
        # This will return as "\n".
        if ans:
            return output_path
            print("\nNKIT ISO converted to ISO. Running checksums now...")
        else:
            return None
            print("Something went wrong when converting the NKIT ISO to ISO. Please ensure you have write permissions "
                  "in this directory in order to allow patching to process,"
                  " or move the entire dolphin build folder to another directory.\n"
                  "Recommended actions: Move dolphin build folder to documents or downloads.\n"
                  "Do NOT move to the root or program files folders.")

    except subprocess.CalledProcessError as e:
        print(f"Command failed with return code {e.returncode}")
        return None
        print("Ensure that you have Sewer56.Patcher.Riders.Cli.exe.\n"
              "ERROR LEVEL: Unlikely.")
        time.sleep(5)
    pass

def rvz_conversion_proc(path_to_iso, output_path):
    # dolphin-tool.exe
    try:

        # If they're on linux we need to do a series of checks.
        if platform.system().lower() == "linux":

            # 1. Do they have flatpak installed? (SteamOS and new Manjaro installs have it by default but otherwise no). If not, ask them to install it since it needs sudo.
            try:
                subprocess.run(["flatpak", "--version"], text=True)
            except subprocess.CalledProcessError as e:
                print(f"Command failed with return code {e.returncode}")
                return "flatpak"
            # 2. Do they have official Dolphin or RD Ishiiruka? I will do checks for both. If neither exists, ask them to install it.

            ans = subprocess.run(["flatpak", "list", "--app", "--columns=application"], capture_output=True, text=True)
            if ans:
                app_list = ans.stdout.splitlines()
            else:
                return "dolphintool"

            if "org.RidersDolphiIshiiruka.dolphin-emu" in app_list:
                dolphintool_path = "org.RidersDolphiIshiiruka.dolphin-emu"
            elif "org.DolphinEmu.dolphin-emu" in app_list:
                dolphintool_path = "org.DolphinEmu.dolphin-emu"
            else:
                return "dolphintool"

            # After all of that is complete, we can move to converting the file.
            ans = subprocess.run(["flatpak", "run", DOLPHIN_TOOL, dolphintool_path, "convert", "-i", path_to_iso, "-o", output_path, "-f", "iso"], text=True)
        else:
            # Run the DolphinTool command to patch RVZs to ISOs here
            ans = subprocess.run(
                [DOLPHINTOOL_EXE_PATH, "convert", "-i", path_to_iso, "-o", output_path, "-f", "iso"], text=True)

        print(ans)
        return output_path
        if ans == "":
            return output_path
            print("RVZ converted to ISO. Running checksums now...")
        else:
            return None
            print("Something went wrong when converting the RVZ to ISO. Please ensure you have write permissions "
                  "in this directory in order to allow patching to process,"
                  " or move the entire dolphin build folder to another directory.\n"
                  "Recommended actions: Move dolphin build folder to documents or downloads.\n"
                  "Do NOT move to the root or program files folders.")
    except subprocess.CalledProcessError as e:
        print(f"Command failed with return code {e.returncode}")
        return None
        print("Ensure that you have DolphinTool.exe included with your Dolphin build. Closing now.\n"
              "ERROR LEVEL: Unlikely.")

def ciso_conversion_proc(path_to_iso, output_path):
    # null tool
    # TODO: Bat file has a few steps, either convert them to run in python or run it and handle inputs/outputs before and after script run.

    # Perform WIT conversion
    try:
        ans = subprocess.run(
            [WIT_EXE_PATH, "COPY", path_to_iso, "--iso", "--dest", output_path, "--psel", "ALL", "--section", "--long", "--progress"], text=True)
    except subprocess.CalledProcessError as e:
        print(f"Command failed with return code {e.returncode}")
        return None

    # Fix NKit step
    try:
        ans = subprocess.run(
            [NKIT_RECOVER_EXE_PATH, output_path], text=True)
    except subprocess.CalledProcessError as e:
        print(f"Command failed with return code {e.returncode}")
        return None

    return output_path
    pass

def convert_iso_from_format(path_to_iso, format_type):
    # Check the file type header instead of what the user named it.
    # A user has a high chance of renaming it just to "correct" the type, so we cover for that here.
    new_iso_path = None
    output_temp_folder = TEMP_DIR

    # Generate temp. We'll clean this folder later on from here.
    # CISO instead stores it in a different folder before running its BAT file.
    os.makedirs(TEMP_DIR, exist_ok=True)

    # Generate temp folder
    output_path = Path(output_temp_folder, path_to_iso.stem).with_suffix(".iso")
    # Output path should be in temp folder of some sort locally.
    # If RVZ, convert with dolphintool.exe. Have user select a dolphin build to do this.
    # If NKIT, use sewer converter.
    # If CISO, use null converter.
    # If ISO, confirm this is vanilla first.
    match format_type:
        case ".nkit.iso":
            # Sewer tool.
            new_iso_path = nkit_conversion_proc(path_to_iso, output_path)
        # case ".ciso":
            # Null tool.
            # new_iso_path = ciso_conversion_proc(path_to_iso, output_path)
        case ".rvz":
            new_iso_path = rvz_conversion_proc(path_to_iso, output_path)
            # Dolphin tool.
        case _:
            pass

    return new_iso_path
