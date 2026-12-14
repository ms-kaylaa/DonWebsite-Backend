import uvicorn
import logging

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from bs4 import BeautifulSoup
import httpx

import json
import os

PORT = 2444

server = FastAPI()

# TODO: make request to site/clipoftheweek/clip.html and inject into head tags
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