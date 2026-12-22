from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from bs4 import BeautifulSoup
import json
from pathlib import Path

import subprocess
import time

router = APIRouter()

cacheddurations = {}

SITE = Path("./site")
ASSETS = Path("./assets")

@router.get("/clipoftheweek")
def get_cotw_noslash():
    return RedirectResponse("/clipoftheweek/")

@router.get("/clipoftheweek/")
def get_cotw():
    html = (SITE / "clipoftheweek/index.html").read_text(encoding="utf-8")

    soup = BeautifulSoup(html, "html.parser")

    baseweekdata = {}
    
    with open("./site/clipoftheweek/clips.json") as f:
        baseweekdata = json.load(f)

    cardcontainer = soup.find(id="cardcontainer")
    for clip in baseweekdata:
        data = baseweekdata[clip]

        card = soup.new_tag("video-card")
        card["thumbnail"] = data["thumbnail"]
        card["week"] = data["week"]
        card["title"] = data["title"]
        card["goesto"] = clip

        clippath = f"./site/clipoftheweek/videos/original/{clip}.mp4"

        shouldcache = clip not in cacheddurations or cacheddurations[clip]["expiresat"] < time.time()

        if shouldcache:
            cmd = [
                "ffprobe", "-v", "quiet", 
                "-show_format", "-print_format", "json", 
                clippath
            ]
            
            rawoutput = subprocess.check_output(cmd)
            output = json.loads(rawoutput)
            duration = output["format"]["duration"]

            cacheddurations[clip] = {
                "duration": duration,
                "expiresat": time.time() + 60*60*24 # give it a day
            }
        
        card["duration"] = cacheddurations[clip]["duration"]

        cardcontainer.append(card)

    return HTMLResponse(str(soup))

# clip page
def buildclippage(soup:BeautifulSoup, clip, clipdata, isyear):
    TITLE = soup.find(id="title")
    DESCRIPTION = soup.find(id="description")

    CLIP = soup.find(id="clip")

    WEBM_SOURCE = soup.find(id="webmsrc")
    MP4_SOURCE = soup.find(id="mp4src")
    ORIGINAL_SOURCE = soup.find(id="ogsrc")

    FEATURING = soup.find(id="ft")

    TIMEFRAME = soup.find(id="timeframe")
    TITLE_TIMEFRAME = soup.find(id="title-timeframe")
    WEEK = soup.find(id="week")

    # tag stuff
    def kaylatag():
        color = "#FF5B9F"

        TITLE["style"] = TITLE.get("style", "") + f"color: {color};"
        DESCRIPTION["style"] = DESCRIPTION.get("style", "") + f"color: {color};"
    TAG_EFFECTS = {
        "kayla": kaylatag
    }

    def processtags():
        for tag in clipdata["tags"]:
            if tag in TAG_EFFECTS:
                TAG_EFFECTS[tag]()

    WEBM_SOURCE["src"] = f"videos/webm/{clip}.webm"
    MP4_SOURCE["src"] = f"videos/mp4/{clip}.mp4"
    ORIGINAL_SOURCE["src"] = f"videos/original/{clip}.mp4"

    TITLE.string = clipdata["title"]
    deschtml = BeautifulSoup(clipdata["description"], "html.parser")
    DESCRIPTION.clear()
    DESCRIPTION.append(deschtml)

    if not isyear:
        WEEK.string = clipdata["week"]
    else:
        TITLE_TIMEFRAME.string = "YEAR"
        TIMEFRAME.string = "year"
        WEEK.string = clipdata["year"]

        TITLE_TIMEFRAME["class"] = TITLE_TIMEFRAME.get("class", []) + ["coty-gradient", "coty-title"]

    if "tags" in clipdata:
        processtags()

    if "featuring" in clipdata:
        for person in clipdata["featuring"]:
            pfpsrc = f"pfps/{person}.png"

            pfp = soup.new_tag("img")

            pfp["src"] = pfpsrc # wow!
            pfp["title"] = f"This clip features {person.capitalize()}"
            pfp["style"] = "image-rendering: pixelated"

            FEATURING.append(pfp)
    else:
        FEATURING.decompose()


@router.get("/clipoftheweek/clip")
def get_clip(
    request:Request,
    clip:str
):
    baseweekdata = {}
    baseyeardata = {}

    clipdata = {}
    with open("./site/clipoftheweek/clips.json") as f:
        baseweekdata = json.load(f)

    with open("./site/clipoftheweek/clipsoftheyears.json") as f:
        baseyeardata = json.load(f)

    clipdata = baseweekdata | baseyeardata

    html = (ASSETS / "pages/cotw/clip.html").read_text(encoding="utf-8")

    if not clip in clipdata:
        # don't even bother injecting just freaking give them the page
        notfoundhtml = (ASSETS / "pages/cotw/notfound.html").read_text(encoding="utf-8")
        return HTMLResponse(content=notfoundhtml)

    # otherwise, do the injecting
    thisclip = clipdata[clip]
    isyear = clip in baseyeardata
    
    soup = BeautifulSoup(html, "html.parser")

    clipmetadata = {
        "og:type": "video.other",

        "og:site_name": f"CLIP OF THE {"WEEK" if not isyear else "YEAR"}",
        "og:title": f"{thisclip["week"] if not isyear else thisclip["year"]} - {thisclip["title"]}",
        "og:description": thisclip["description"],

        "og:video": f"https://donaldani.org/clipoftheweek/videos/{clip}",
        "og:image": f"https://donaldani.org/clipoftheweek/thumbnails/{thisclip["thumbnail"]}",

        "theme-color": "#000000" if not isyear else "#ff0095"
    }

    def kaylatagmeta():
        clipmetadata["theme-color"] = "#ff5b9f"
    tagmetaeffects = {
        "kayla": kaylatagmeta
    }

    if "tags" in thisclip:
        for tag in thisclip["tags"]:
            if tag in tagmetaeffects:
                tagmetaeffects[tag]()

    for prop, value in clipmetadata.items():
        tag = soup.new_tag(
            "meta",

            property=prop,
            content=value
        )

        soup.head.append(tag)

    # inject actual content. whoa!
    buildclippage(soup, clip, thisclip, isyear)

    return HTMLResponse(
        content=str(soup)
    )