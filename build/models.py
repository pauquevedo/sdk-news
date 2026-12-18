"""Model radar for the creative paper: the newest generative AI models for video, image, audio and 3D.

Real catalogue data only, no AI and no guessing:
- fal.ai's public model catalogue (every endpoint has its lab, its family and the date it was listed). Endpoints of one
  model (text to video, image to video...) are folded into one row.
- OpenRouter's public lists of models that output images, audio or video, for the ones fal does not carry.
The date is the day the model appeared in that catalogue, which is usually launch day or a few days after.
Writes data/creative/radar.json. If both sources fail, the last file stays as it was.
Run: EDITION=creative python -m build.models
"""
import json
import re
from collections import Counter
from datetime import datetime, timezone

import requests

from . import edition

UA = {"User-Agent": "Mozilla/5.0 (compatible; sdk-news/1.0; model radar; +https://github.com/pauquevedo/sdk-news)"}
NOW = datetime.now(timezone.utc)
OUT = edition.DATA / "radar.json"
KIND = {"text-to-video": "Video", "image-to-video": "Video", "video-to-video": "Video", "audio-to-video": "Video",
        "text-to-image": "Image", "image-to-image": "Image",
        "text-to-audio": "Audio", "text-to-speech": "Audio", "audio-to-audio": "Audio", "speech-to-speech": "Audio",
        "video-to-audio": "Audio", "text-to-3d": "3D", "image-to-3d": "3D", "3d-to-3d": "3D", "worlds": "3D"}
KINDS = ["Video", "Image", "Audio", "3D"]
TASK = {"text-to-video": "text to video", "image-to-video": "image to video", "video-to-video": "video to video",
        "audio-to-video": "audio to video", "text-to-image": "text to image", "image-to-image": "image editing",
        "text-to-audio": "text to audio", "text-to-speech": "text to speech", "audio-to-audio": "audio to audio",
        "speech-to-speech": "voice to voice", "video-to-audio": "video to audio", "text-to-3d": "text to 3D",
        "image-to-3d": "image to 3D", "3d-to-3d": "3D to 3D", "worlds": "worlds"}
TAIL = re.compile(r"\s*(?:\b(?:text|image|video|audio|reference|draft|multi image|speech|voice|3d)\s+to\s+(?:video|image|audio|3d|speech|render)\b.*"
                  r"|\b(?:edit|continue video|extend video|upsample|texture|remix)\b.*)$", re.I)
NEW_DAYS = 14
PER_KIND = 40


def fal():
    items, page = [], 1
    while True:
        r = requests.get("https://fal.ai/api/models", params={"limit": 100, "page": page}, headers=UA, timeout=40)
        r.raise_for_status()
        j = r.json()
        items += j.get("items", [])
        if page >= j.get("pages", 1) or page >= 40:
            break
        page += 1
    groups = {}
    for it in items:
        if it.get("deprecated") or it.get("removed") or it.get("category") not in KIND:
            continue
        key = (it.get("group") or {}).get("key") or it["id"]
        groups.setdefault(key, []).append(it)
    rows = []
    for g in groups.values():
        g.sort(key=lambda i: (not i["category"].startswith("text-to"), i["id"]))
        first = g[0]
        dates = sorted(d[:10] for d in ((i.get("date") or i.get("publishedAt") or "") for i in g) if d)
        if not dates:
            continue
        titles = [" ".join(i["title"].split()) for i in g]
        name = common(titles) if len(titles) > 1 else titles[0]
        name = TAIL.sub("", name).strip(" -·") or TAIL.sub("", titles[0]).strip() or titles[0]
        d = first.get("discovery") or {}
        lab = d.get("lab") or first.get("modelLab") or first["id"].split("/")[0].replace("-ai", "").replace("-", " ").title()
        if lab.lower() in ("fal", "fal ai"):
            lab = "fal"
        kinds = Counter(KIND[i["category"]] for i in g)
        tasks = []
        for i in g:
            if TASK[i["category"]] not in tasks:
                tasks.append(TASK[i["category"]])
        rows.append({"name": name, "lab": lab, "kind": kinds.most_common(1)[0][0], "tasks": tasks[:4], "when": dates[0],
                     "link": "https://fal.ai/models/" + first["id"], "image": first.get("thumbnailUrl") or "",
                     "note": " ".join((first.get("shortDescription") or "").split())[:180], "source": "fal.ai"})
    return rows


def common(titles):
    """Longest run of leading words shared by every title of a model's endpoints."""
    parts = [t.split() for t in titles]
    out = []
    for ws in zip(*parts):
        if len({w.lower() for w in ws}) != 1:
            break
        out.append(ws[0])
    return " ".join(out) if len(out) >= 2 or (out and len(out[0]) > 3) else titles[0]


def key(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def openrouter(have):
    rows = []
    for url, forced in (("https://openrouter.ai/api/v1/models", None), ("https://openrouter.ai/api/v1/videos/models", "Video")):
        try:
            data = requests.get(url, headers=UA, timeout=30).json().get("data", [])
        except Exception as e:
            print("radar: OpenRouter list failed", type(e).__name__)
            continue
        for m in data:
            if ":" in m["id"] or m["id"].startswith("openrouter/") or not m.get("created"):
                continue
            outs = (m.get("architecture") or {}).get("output_modalities") or []
            kind = forced or ("Video" if "video" in outs else "Image" if "image" in outs else "Audio" if "audio" in outs else None)
            if not kind:
                continue
            lab, _, name = m["name"].partition(": ")
            if not name:
                lab, name = m["id"].split("/")[0].title(), m["name"]
            name = re.sub(r"\s*\((?:[^)]*)\)\s*$", "", name).strip()
            k = key(name)
            if any(k in h or h in k for h in have if len(h) >= 5):
                continue
            have.add(k)
            rows.append({"name": name, "lab": lab, "kind": kind, "tasks": [], "when": datetime.fromtimestamp(m["created"], timezone.utc).strftime("%Y-%m-%d"),
                         "link": "https://openrouter.ai/" + m["id"], "image": "",
                         "note": " ".join((m.get("description") or "").split())[:180], "source": "OpenRouter"})
    return rows


def main():
    rows = []
    try:
        rows = fal()
    except Exception as e:
        print("radar: fal.ai failed", type(e).__name__)
    rows += openrouter({key(r["name"]) for r in rows})
    if not rows:
        print("radar: no data, the last radar stays")
        return
    rows.sort(key=lambda r: (r["when"], r["source"] == "fal.ai"), reverse=True)
    age = lambda r: (NOW - datetime.fromisoformat(r["when"]).replace(tzinfo=timezone.utc)).days
    news = [r for r in rows if age(r) <= NEW_DAYS][:40]
    kept = [r for k in KINDS for r in [x for x in rows if x["kind"] == k][:PER_KIND]]
    labs = {}
    for r in rows:  # newest first: the first model seen per lab and kind is its latest
        if r["lab"] and r["lab"] != "fal":
            labs.setdefault(r["lab"], {}).setdefault(r["kind"], {"name": r["name"], "when": r["when"], "link": r["link"]})
    table = sorted(({"lab": l, **v, "_last": max(x["when"] for x in v.values())} for l, v in labs.items()),
                   key=lambda x: x["_last"], reverse=True)[:30]
    for t in table:
        t.pop("_last")
    doc = {"generated": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "new_days": NEW_DAYS, "news": news, "rows": kept, "labs": table,
           "counts": dict(Counter(r["kind"] for r in rows)),
           "note": "Dates are the day each model was listed in fal.ai's or OpenRouter's public catalogue."}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    print(f"radar: {len(rows)} models, {len(news)} new in {NEW_DAYS} days, {len(table)} labs")


if __name__ == "__main__":
    main()
