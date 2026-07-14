import sys
import os
import configparser
from pathlib import Path

# MUST BE CONNECTED TO SRN TO PERFORM THESE FUNCTIONS.
def generate_SRN_player_data_API():
    # Generic to apply to a given game:
    game_info = {
        "TitleRank": "D",
        "Wins": 0,
        "Loss": 0,
        "SetCount": 0,
        "MMRVal": 0,
        "ELO": 0,
        "GameHours": 0,
        "FavoriteChar": "",
        "FavoriteGear": "",
        "FavoriteStage": ""
    }

    # We want a data section per game for our DB.
    player_data = {
        "SonicRidersTournamentEdition": game_info,
        "SonicRidersFuture": game_info,
        "SonicRidersPlus": game_info
    }

    # Make the API call to DB, store new player.
    pass