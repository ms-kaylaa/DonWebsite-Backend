import uvicorn
import logging

from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from bs4 import BeautifulSoup

import json
import os
from urllib.parse import urljoin, urlsplit, urlunsplit

from pathlib import Path

PORT = 2444
SITE = Path("./site")

server = FastAPI(openapi_url=None)

# grab all the stuff
import importlib, os
print(os.listdir("./overrides"))
for module in os.listdir("./overrides"):
    module = module[:-3]
    if module.startswith("_"):
        continue
    print(f"loading overrides.{module}")
    modulepath = f"overrides.{module}"

    imported = importlib.import_module(modulepath)

    if hasattr(imported, "router"):
        server.include_router(imported.router)
    if hasattr(imported, "dowithserver"):
        imported.dowithserver(server)

# the goal is to expand all the scripts and css so it's loaded instantly
# higher bandwidth but it should probably be fine + looks/feels better
"""
@server.middleware("http")
async def preprocessor(request:Request, call_next):
    res = await call_next(request)
    if not "text/html" in res.headers.get("content-type", ""):
        return res

    body_chunks = [chunk async for chunk in res.body_iterator]
    raw_html = b"".join(body_chunks).decode("utf-8")

    # print(raw_html)

    headers = dict(res.headers)
    headers.pop("content-length", None)

    soup = BeautifulSoup(raw_html, "html.parser")

    baseurl = str(request.url)

    scripts = soup.find_all("script", src=True)
    print(scripts)
    for script in soup.find_all("script", src=True):
        print(script)
        if "//" in script["src"]:
            print("skipping")
            continue

        src = urljoin(baseurl, script["src"])
        srcparts = urlsplit(src)
        src = urlunsplit(srcparts._replace(scheme="", netloc=""))

        script.decompose()

        scriptcontent = (SITE / src[1:].replace("\\", "/").split("?")[0]).read_text(encoding="utf-8")
        # print(scriptcontent)

        newscript = soup.new_tag("script")
        newscript.string = scriptcontent

        soup.body.append(newscript)

    # stylesheets = soup.select("link[rel=\"stylesheet\"]")
    # print(stylesheets)
    # for stylesheet in stylesheets:
    #     href = urljoin(baseurl, stylesheet["href"])
    #     hrefparts = urlsplit(href)
    #     href = urlunsplit(hrefparts._replace(scheme="", netloc=""))

    #     stylesheet.decompose()

    #     stylecontent = (SITE / href[1:].split("?")[0]).read_text(encoding="utf-8")
    #     print(stylecontent)

    #     newstyle = soup.new_tag("style")
    #     newstyle.string = stylecontent

    #     soup.head.append(stylecontent)



    return Response(
        content=str(soup),
        status_code=res.status_code,
        headers=headers,
        media_type="text/html"
    )
"""

server.mount("/", StaticFiles(directory="site", html=True), name="site")

uvicorn.run(
    server,
    host="0.0.0.0",
    port=PORT,
    log_level=logging.INFO
)