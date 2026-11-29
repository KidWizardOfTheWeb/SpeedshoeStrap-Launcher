from pathlib import Path
from sys import platform

# SHA1 checksums
SONIC_RIDERS_SHA1 = "ce0cecf57034bef8bab7d6f588ce92c85a849613"
SONIC_RIDERS_ZG_SHA1 = ""

# Paths for SSS to use.
# TODO: Change these to not be hardcoded
DOLPHIN_ROOT_PATH = Path("C:/Users/smasi/Downloads/RidersDolphin3Windows/x64")

DOTNET_URLS = {
    "64": "https://builds.dotnet.microsoft.com/dotnet/WindowsDesktop/9.0.23/windowsdesktop-runtime-9.0.23-win-x64.exe",
    "32": "https://builds.dotnet.microsoft.com/dotnet/WindowsDesktop/9.0.23/windowsdesktop-runtime-9.0.23-win-x86.exe",
    "arm": "https://builds.dotnet.microsoft.com/dotnet/WindowsDesktop/9.0.23/windowsdesktop-runtime-9.0.23-win-arm64.exe"
}

if platform == "win32": #Windows
    DOLPHIN_EXE = "dolphin.exe"
    DOLPHIN_TOOL = "dolphintool.exe"
    DOTNET_INSTALL_CMD = [".\dotnet-install.ps1", "-Runtime", "windowsdesktop", "-Channel", "9.0"]
    DOTNET_INSTALL_CHECK = ["dotnet", "--list-runtimes"] # This should be the same for all OSes.
elif platform == "darwin": #MacOS
    DOLPHIN_EXE = "Dolphin.app/Contents/MacOS/Dolphin"
    DOLPHIN_TOOL = "dolphin-tool"
    DOTNET_INSTALL_CMD = [".\dotnet-install.ps1", "-Runtime", "windowsdesktop", "-Channel", "9.0"]
    DOTNET_INSTALL_CHECK = ["dotnet", "--list-runtimes"] # This should be the same for all OSes.
elif platform == "linux": #Linux
    DOLPHIN_EXE = "org.DolphinEmu.dolphin-emu"
    DOLPHIN_TOOL = "--command=dolphin-tool"
    DOTNET_INSTALL_CMD = [".\dotnet-install.ps1", "-Runtime", "windowsdesktop", "-Channel", "9.0"]
    DOTNET_INSTALL_CHECK = ["dotnet", "--list-runtimes"] # This should be the same for all OSes.
else:
    DOLPHIN_EXE = "dolphin.exe"
    DOLPHIN_TOOL = "dolphintool.exe"
    DOTNET_INSTALL_CMD = [".\dotnet-install.ps1", "-Runtime", "windowsdesktop", "-Channel", "9.0"]
    DOTNET_INSTALL_CHECK = ["dotnet", "--list-runtimes"]

# Directory constants
DOLPHIN_EXE_PATH = Path(DOLPHIN_ROOT_PATH, DOLPHIN_EXE)
DOLPHINTOOL_EXE_PATH = Path(DOLPHIN_ROOT_PATH, DOLPHIN_TOOL)
TEMP_DIR = "temp"