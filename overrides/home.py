from fastapi import APIRouter
from fastapi.responses import HTMLResponse, RedirectResponse

from bs4 import BeautifulSoup
from pathlib import Path

import seasons

router = APIRouter()

SITE = Path("./site")

@router.get("/home")
def get_home_noslash():
    return RedirectResponse("/home/") 

@router.get("/home/")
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