"""data/meta.json (edition date, counts) and feed.xml (RSS of today's highlights)."""
import json
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

from . import edition

BLOCKS = edition.src.BLOCKS

NOW = datetime.now(timezone.utc)
SITE = edition.SITE


def main():
    data = edition.DATA
    blocks = {b: json.loads((data / f"{b}.json").read_text()) for b in BLOCKS if (data / f"{b}.json").exists()}
    urls = {s[2] for cfg in BLOCKS.values() for s in cfg["sources"]}
    meta = {"edition": NOW.astimezone(ZoneInfo("Europe/Berlin")).strftime("%Y-%m-%d"),
            "generated": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "sources": len(urls),
            "blocks": {b: {"highlights": len(d["highlights"]), "feed": len(d["feed"])} for b, d in blocks.items()}}
    (data / "meta.json").write_text(json.dumps(meta, indent=1))
    items = []
    for b, d in blocks.items():
        for it in d["highlights"]:
            items.append(f"<item><title>{escape('[' + d['title'] + '] ' + it['title'])}</title><link>{escape(it['url'])}</link>"
                         f"<guid isPermaLink=\"false\">{it['id']}</guid><source url=\"{SITE}\">{escape(it['source'])}</source>"
                         f"<pubDate>{format_datetime(datetime.fromisoformat(it['published'].replace('Z', '+00:00')))}</pubDate></item>")
    rss = ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>' + edition.TITLE + "</title>"
           f"<link>{SITE}</link><description>Daily highlights for {edition.TEAM}</description>"
           f"<lastBuildDate>{format_datetime(NOW)}</lastBuildDate>" + "".join(items) + "</channel></rss>")
    (edition.PAGE / "feed.xml").write_text(rss)
    print(f"meta: edition {meta['edition']}, {len(items)} items in feed.xml")


if __name__ == "__main__":
    main()
