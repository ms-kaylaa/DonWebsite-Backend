import seasons

import uvicorn
import logging

from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from bs4 import BeautifulSoup

import json
import os

from pathlib import Path

PORT = 2444

server = FastAPI()

ASSETS = Path("./assets")
SITE = Path("./site")

@server.get("/shared/css/style.css")
def get_style():
    BASE_STYLE = (ASSETS / "css/style.css").read_text(encoding="utf-8")

    SEASONS_BASE = (ASSETS / "seasons/seasonsbase.css").read_text(encoding="utf-8")

    APPLYING = []
    for css in seasons.getseasondata()["css"]:
        APPLYING.append(
            (ASSETS / f"seasons/css/{css}").read_text(encoding="utf-8")
        )

    css = f"""{BASE_STYLE}

@layer seasonbase {{
    {SEASONS_BASE}
}}

@layer season {{
    {"\n".join(APPLYING)}
}}
"""

    return Response(css, media_type="text/css")

@server.get("/home")
def get_home_noslash():
    return RedirectResponse("/home/") 

@server.get("/home/")
def get_home():
    homepage = (SITE / "home/index.html").read_text(encoding="utf-8")

    soup = BeautifulSoup(homepage, "html.parser")
    fx = seasons.getseasondata()

    darcy = soup.find(id="darcy")
    if not darcy:
        return HTMLResponse(homepage)

    if "darcyImage" in fx:
        darcy["src"] = f"img/darcy/{fx["darcyImage"]}"

    if "overlayImage" in fx:
        overlay = soup.find(id="overlay")
        overlay["src"] = f"img/overlays/{fx["overlayImage"]}" # resolves to root/img????

    jingle = soup.new_tag("page-jingle")
    jingle["volume"] = 0.3
    if "jingleOverride" in fx:
        jingle["src"] = f"sound/{fx["jingleOverride"]}"
    else:
        jingle["src"] = f"sound/darcys-jingle.mp3"

    soup.body.append(jingle)

    return HTMLResponse(str(soup))

@server.get("/clipoftheweek/clip")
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
        baseyeardata |= json.load(f)

    clipdata = baseweekdata | baseyeardata

    with open("site/clipoftheweek/clip.html") as f:
        html = f.read()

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

server.mount("/", StaticFiles(directory="site", html=True), name="site")

uvicorn.run(
    server,
    host="0.0.0.0",
    port=PORT,
    log_level=logging.INFO
)