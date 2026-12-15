"""Latest podcast episodes with their audio file, from each show's public feed."""
import calendar
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import feedparser
import requests

from .sources import PODCASTS

UA = "Mozilla/5.0 (compatible; sdk-news/1.0; podcast reader)"
NOW = datetime.now(timezone.utc)


def show(row):
    name, url = row
    try:
        d = feedparser.parse(requests.get(url, headers={"User-Agent": UA}, timeout=25).content)
    except Exception:
        return []
    img = (d.feed.get("image") or {}).get("href") or (d.feed.get("itunes_image") or {}).get("href") or ""
    out = []
    for e in d.entries[:4]:
        t = e.get("published_parsed")
        audio = next((x.get("href") for x in e.get("enclosures", []) if str(x.get("type", "")).startswith("audio")), "")
        if not t or not audio:
            continue
        when = datetime.fromtimestamp(calendar.timegm(t), timezone.utc)
        if (NOW - when).days > 30:
            continue
        ep_img = (e.get("image") or {}).get("href") if isinstance(e.get("image"), dict) else ""
        summary = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", e.get("summary") or "")).split())
        out.append({"show": name, "title": " ".join((e.get("title") or "").split()), "published": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "duration": e.get("itunes_duration", ""), "audio": audio.replace("http://", "https://", 1),
                    "link": e.get("link") or "", "image": (ep_img or img or "").replace("http://", "https://", 1),
                    "summary": summary[:220]})
    return out


def main():
    with ThreadPoolExecutor(max_workers=8) as ex:
        eps = [e for lst in ex.map(show, PODCASTS) for e in lst]
    eps.sort(key=lambda e: e["published"], reverse=True)
    Path("data").mkdir(exist_ok=True)
    Path("data/podcasts.json").write_text(json.dumps({"generated": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "episodes": eps[:80]},
                                                     ensure_ascii=False, indent=1))
    print(f"podcasts: {len(eps)} episodes from {len({e['show'] for e in eps})} shows")


if __name__ == "__main__":
    main()
