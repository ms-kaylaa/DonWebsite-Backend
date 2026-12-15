from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from bs4 import BeautifulSoup
import json
from pathlib import Path

router = APIRouter()

SITE = Path("./site")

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

        cardcontainer.append(card)

    return HTMLResponse(str(soup))

# clip page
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

    html = (SITE / "clipoftheweek/clip.html").read_text(encoding="utf-8")

    if not clip in clipdata:
        # don't even bother injecting just freaking give them the page
        
        return HTMLResponse(content=html)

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

    def kaylatag():
        clipmetadata["theme-color"] = "#ff5b9f"
    tageffects = {
        "kayla": kaylatag
    }

    if "tags" in thisclip:
        for tag in thisclip["tags"]:
            if tag in tageffects:
                tageffects[tag]()

    for prop, value in clipmetadata.items():
        tag = soup.new_tag(
            "meta",

            property=prop,
            content=value
        )

        soup.head.append(tag)

    return HTMLResponse(
        content=str(soup)
    )