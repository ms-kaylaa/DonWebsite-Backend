from fastapi import APIRouter, Response

from pathlib import Path

import seasons

ASSETS = Path("./assets")

router = APIRouter()

@router.get("/shared/css/style.css")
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