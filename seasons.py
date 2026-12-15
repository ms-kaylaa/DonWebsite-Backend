from datetime import datetime
from pathlib import Path

import json
SEASON_DATA = {}
with open("assets/seasons/seasondata.json") as f:
    SEASON_DATA = json.load(f)

"""
    Summer 
    June 22nd-September 22nd

    Fall 
    September 23rd-November 30th

    Winter
    December 1st-March 19th

    Spring
    March 20th-June 21st
"""

def getseason():
    now = datetime.now()

    winterstart = datetime(now.year, 11, 30)
    springstart = datetime(now.year, 3, 20)
    summerstart = datetime(now.year, 6, 22)
    autumnstart = datetime(now.year, 9, 23)

    birthdaystart = datetime(now.year, 10, 7)
    birthdayend   = datetime(now.year, 10, 14)

    # check birthday first because it overrides everything else
    if birthdaystart <= now <= birthdayend:
        return "birthday"

    if springstart <= now < summerstart:
        return "spring"
    if summerstart <= now < autumnstart:
        return "summer"
    if autumnstart <= now < winterstart:
        return "fall"

    return "winter"

def getseasondata():
    curseason = getseason()
    return SEASON_DATA["seasonEffects"][curseason]