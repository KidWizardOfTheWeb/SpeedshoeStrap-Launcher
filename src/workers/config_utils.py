import sys
import os
import configparser
from pathlib import Path

def generate_settings_ini(settings_ini):
    # Learned about configparser here, so I'm using it since I can append easily:
    # https://stackoverflow.com/questions/8884188/how-to-read-and-write-ini-file-with-python3
    config_data = configparser.ConfigParser()

    if sys.platform == "linux":
        config_data['GameSettings'] = {
            "ISODir": "",
            "SaveAndPlayBehavior": "0",
        }
    else:
        config_data['GameSettings'] = {
            "ISODir": "",
            "SaveAndPlayBehavior": "0",
        }

    config_data['GhostSettings'] = {
        "RootGhostFolder": "",
        "EnableNetplayReplays": "0"
    }

    config_data['AppSettings'] = {
        "Language": "English",
        "ShowRankOnHomepage": "",
        "EnableAutoUpdates": "1",
        "Theme": "Basic"
    }

    # Additional add-ons have their own configs most likely.

    # GameID: GameTitle
    config_data['GameList'] = {}

    with open(os.path.join(settings_ini), 'w') as f:
        config_data.write(f)
    pass