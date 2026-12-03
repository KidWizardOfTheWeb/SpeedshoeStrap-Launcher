import os
from pathlib import Path
from sys import platform
import sys

# SHA1 checksums
SONIC_RIDERS_SHA1 = "ce0cecf57034bef8bab7d6f588ce92c85a849613"
SONIC_RIDERS_ZG_SHA1 = ""

# ISO name
ISO_OUTPUT_NAME = "Sonic Riders TE.iso"

# Paths for Speedshoe Strap to use.
# TODO: Change these to not be hardcoded
DOLPHIN_ROOT_PATH = Path()

DOTNET_URLS = {
    "64": "https://builds.dotnet.microsoft.com/dotnet/WindowsDesktop/9.0.23/windowsdesktop-runtime-9.0.23-win-x64.exe",
    "32": "https://builds.dotnet.microsoft.com/dotnet/WindowsDesktop/9.0.23/windowsdesktop-runtime-9.0.23-win-x86.exe",
    "arm": "https://builds.dotnet.microsoft.com/dotnet/WindowsDesktop/9.0.23/windowsdesktop-runtime-9.0.23-win-arm64.exe"
}

DOTNET_SH_URL = "https://dot.net/v1/dotnet-install.sh"

if platform == "win32": #Windows
    DOLPHIN_EXE = "dolphin.exe"
    DOLPHIN_TOOL = "DolphinTool.exe"
    # DOTNET_INSTALL_CMD = [".\dotnet-install.ps1", "-Runtime", "windowsdesktop", "-Channel", "9.0"]
    DOTNET_INSTALL_CHECK = ["dotnet", "--list-runtimes"] # This should be the same for all OSes.

elif platform == "darwin": #MacOS
    home_dir = os.path.expanduser("~")
    DOTNET_PATH = home_dir + "/.dotnet/dotnet"
    DOLPHIN_EXE = "Dolphin.app/Contents/MacOS/Dolphin"
    DOLPHIN_TOOL = "dolphin-tool"
    DOTNET_INSTALL_CMD = ["dotnet-install.sh", "--channel", "9.0"]
    DOTNET_INSTALL_CHECK = [DOTNET_PATH, "--list-sdks"] # This should be the same for all OSes.
elif platform == "linux": #Linux
    home_dir = os.path.expanduser("~")
    DOTNET_PATH = home_dir + "/.dotnet/dotnet"
    DOLPHIN_EXE = "org.DolphinEmu.dolphin-emu"
    DOLPHIN_TOOL = "--command=dolphin-tool"
    DOTNET_INSTALL_CMD = ["dotnet-install.sh", "--channel", "9.0"]
    DOTNET_INSTALL_CHECK = [DOTNET_PATH, "--list-sdks"] # This should be the same for all OSes.
else:
    DOLPHIN_EXE = "dolphin.exe"
    DOLPHIN_TOOL = "dolphintool.exe"
    # DOTNET_INSTALL_CMD = [".\dotnet-install.ps1", "-Runtime", "windowsdesktop", "-Channel", "9.0"]
    DOTNET_INSTALL_CHECK = ["dotnet", "--list-runtimes"]

# Directory constants
PY_REL_PATH = Path(sys.argv[0]).parent.resolve() # Gets location of main script as a root.

TEMP_DIR = Path(PY_REL_PATH, "temp") # Working, can be created or destroyed at any point
EXTERNALS_DIR = Path(PY_REL_PATH, "externals") # Contains our tools for ISO handling, mostly. Other tools may go here.
OUTPUT_DIR = Path(PY_REL_PATH, "output") # Moves ISO to this location from temp

# RVZ tool
DOLPHINTOOL_EXE_PATH = Path(EXTERNALS_DIR, DOLPHIN_TOOL)

# Patching/NKit tool
SEWER_TOOL_DIR = Path(EXTERNALS_DIR, "Sewer56.Patcher.Riders.Cli")
if platform == "win32":
    SEWER_TOOL_EXE = Path(SEWER_TOOL_DIR, "Sewer56.Patcher.Riders.Cli.exe")
else:
    SEWER_TOOL_EXE = Path(SEWER_TOOL_DIR, "Sewer56.Patcher.Riders.Cli.dll")

# CISO tool
NULL_TOOL_DIR = Path(EXTERNALS_DIR, "GC_CISO_Converter_Win")
WIT_EXE_PATH = Path(NULL_TOOL_DIR, "wit-tools", "wit.exe")
NKIT_RECOVER_EXE_PATH = Path(NULL_TOOL_DIR, "NKit", "RecoverToISO.exe")
NKIT_PROCESSED_PATH = Path(NULL_TOOL_DIR, "NKit", "Processed", "GameCube", "Sonic Riders (USA) (En,Ja,Fr,De,Es,It).iso")

# Unused.
DOLPHIN_EXE_PATH = Path(DOLPHIN_ROOT_PATH, DOLPHIN_EXE)

# Messages & signaling.
ISO_INVALID_MESSAGE = "Not a valid ISO!"

# Server URLs
SERVER_ENDPOINT = "https://lilggamegenius.net/srte-testing/"
RELEASE_BUILD_PATH = "release_build_path.txt"
ASSETS_FILE = "Assets.zip"
PATCH_VER_FILE = "patchver.txt"
PATCH_NOTES_FILE = "patchnotes.txt"
PATCH_NOTES_URL = "patchurl.txt"