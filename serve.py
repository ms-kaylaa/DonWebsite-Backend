import uvicorn
import logging

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import json
import os

PORT = 2444

server = FastAPI()
templates = Jinja2Templates(directory="templates")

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

    if clip in clipdata:
        thisclip = clipdata[clip]
        isyear = clip in baseyeardata

        return templates.TemplateResponse(
            request=request,
            name="clip.html",
            context={
                "clip": clip,

                "week": thisclip["week"] if not isyear else thisclip["year"],
                "title": thisclip["title"],
                "thumbnail": thisclip["thumbnail"],
                "timeframe": "WEEK" if not isyear else "YEAR"
            }
        )
    else:
        return templates.TemplateResponse(
            request=request,
            name="clipnotfound.html"
        )

server.mount("/", StaticFiles(directory="site", html=True), name="site")

uvicorn.run(
    server,
    host="0.0.0.0",
    port=PORT,
    log_level=logging.INFO
)