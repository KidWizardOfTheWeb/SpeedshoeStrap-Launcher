import subprocess
import sys
import time
import os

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
    ans = subprocess.Popen(["dotnet", "--list-sdks"], stderr=sys.stderr, stdout=sys.stdout)
    output, error = ans.communicate()  # Makes subprocess a blocking call
    cmd_line_output = str(output)
    if ans.returncode == 0:
        # If this runs, we have a runtime. Check it here.
        if cmd_line_output.find("Microsoft.NETCore.App 7"):
            print("\n.NET 7.0 located. Proceeding...")
        else:
            print(
                "\n.NET 7.0 not located. Please go download it here or by googling it: https://dotnet.microsoft.com/en-us/download/dotnet/7.0")
    else:
        print(
            "Cannot open command line or run this command in particular.\nCheck if you have the proper permissions in this directory, or by running this application as an admin. Closing in 5 seconds...")
        time.sleep(5)
        sys.exit()
    time.sleep(1)
    pass

def get_dolphin_directory():
    # This time it's embedded in the launcher, so we don't have to worry about different ones.

    pass

def get_vanilla_iso_path():
    # The path to their vanilla ISO.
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