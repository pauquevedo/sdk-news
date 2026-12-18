"""Which paper is being built. EDITION=sdk (default): The Daily Fill Rate, data in data/.
EDITION=creative: The Daily Hook Rate for the creative team, data in data/creative/.
Every build step reads its sources and its output folder from here, so both papers share one engine."""
import importlib
import os
from pathlib import Path

NAME = os.environ.get("EDITION", "sdk")
DATA = Path("data") if NAME == "sdk" else Path("data") / NAME
PAGE = Path(".") if NAME == "sdk" else Path(NAME)  # folder of the page (index.html, feed.xml)
SITE = "https://pauquevedo.github.io/sdk-news/" + ("" if NAME == "sdk" else NAME + "/")
TITLE = {"sdk": "The Daily Fill Rate", "creative": "The Daily Hook Rate"}[NAME]
TEAM = {"sdk": "the SDK team", "creative": "the creative team"}[NAME]
src = importlib.import_module(".sources" if NAME == "sdk" else ".sources_" + NAME, __package__)
DATA.mkdir(parents=True, exist_ok=True)
