"""Build data/<block>.json for every news block: fetch, filter, rank, one block per headline, photos.

No AI here. Only title, link, medium, time and the photo address are published, never article text.
Run: python -m build.news
"""
from __future__ import annotations

import calendar
import hashlib
import html
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, quote, urljoin, urlsplit, urlunsplit

import feedparser
import requests

from . import edition

BLOCKS, CLAIM_ORDER, NOISE_SOURCES, STOCK_NOISE = (edition.src.BLOCKS, edition.src.CLAIM_ORDER, edition.src.NOISE_SOURCES,
                                                   edition.src.STOCK_NOISE)
NAMED = set(edition.src.COMPANIES + edition.src.MEDIATORS + edition.src.DSPS)
UA = "Mozilla/5.0 (compatible; sdk-news/1.0; daily feed reader; +https://github.com/pauquevedo/sdk-news)"
OUT = edition.DATA
NOW = datetime.now(timezone.utc)
MAX_AGE_H = 48  # house rule (Pau, 21 Dec 2026): no headline older than 2 days, in any section of either paper
HIGHLIGHTS = 5
FEED_MAX = 60
PER_SOURCE_FEED = 4
SUB_MIN = 12  # places in the feed kept for each sub-tab (blocks with title_first)
WORD = re.compile(r"[^\W_]+")
STOP = {"the", "and", "for", "with", "from", "that", "this", "into", "its", "are", "was", "will", "has", "have", "how",
        "why", "what", "new", "now", "after", "over", "more", "than", "you", "your", "our", "out", "about", "says"}


def get(url: str, timeout: int = 30) -> bytes:
    r = requests.get(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, text/html;q=0.8, */*;q=0.5"},
                     timeout=timeout)
    r.raise_for_status()
    return r.content[:5_000_000]


def clean(text: str | None) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    return " ".join(text.split())


def unwrap(link: str) -> str:
    p = urlsplit(link)
    if p.netloc.endswith("bing.com") and p.path.lower() == "/news/apiclick.aspx":
        u = parse_qs(p.query).get("url")
        if u:
            return u[0]
    return link


def norm(url: str) -> str:
    p = urlsplit(url)
    q = "&".join(x for x in p.query.split("&") if x and not x.lower().startswith(("utm_", "ref=", "src=", "ocid=")))
    return urlunsplit(("https", p.netloc.lower().removeprefix("www."), p.path.rstrip("/"), q, ""))


def https(url: str | None) -> str:
    if not url:
        return ""
    url = url.strip()
    if url.startswith("//"):
        url = "https:" + url
    if url.startswith("http://"):
        url = "https://" + url[7:]
    return url if url.startswith("https://") and len(url) < 1000 else ""


def entry_image(e) -> str:
    cands = []
    for m in (e.get("media_content") or []) + (e.get("media_thumbnail") or []):
        cands.append(m.get("url"))
    for enc in e.get("enclosures") or []:
        if str(enc.get("type", "")).startswith("image"):
            cands.append(enc.get("href") or enc.get("url"))
    cands.append(e.get("news_image"))
    blob = (e.get("summary") or "") + "".join(c.get("value", "") for c in e.get("content") or [])
    m = re.search(r"<img[^>]+src=[\"']([^\"']+)", blob)
    if m:
        cands.append(html.unescape(m.group(1)))
    for c in cands:
        u = https(c)
        if u and not re.search(r"(feedburner|pixel\.|tracking|gravatar|1x1|spacer|emoji|-mCmVQQTHNyY)", u, re.I):
            return u
    return ""


def parse(content: bytes, src) -> list[dict]:
    sid, name, url, weight, filtered = src[:5]
    sub = src[5] if len(src) > 5 else ""
    out = []
    for e in feedparser.parse(content).entries[:150]:
        t = e.get("published_parsed") or e.get("updated_parsed")
        if not t:
            continue
        published = datetime.fromtimestamp(calendar.timegm(t), timezone.utc)
        if published > NOW.replace(microsecond=0) and (published - NOW).total_seconds() > 3600:
            continue
        title = clean(e.get("title"))
        link = unwrap(e.get("link") or "")
        if not title or not link.startswith("http") or len(title) < 12:
            continue
        medium = clean(e.get("news_source")) if e.get("news_source") else name
        gsrc = e.get("source") if isinstance(e.get("source"), dict) else None
        if sid.startswith("gn-") and gsrc and gsrc.get("title"):
            medium = clean(gsrc["title"])
            if title.endswith(" - " + medium):
                title = title[: -len(" - " + medium)].strip()
        out.append({"title": title, "url": link, "source": medium, "source_id": sid, "feed": name, "weight": weight,
                    "filtered": filtered, "sub": sub, "published": published, "image": entry_image(e),
                    "match": (title + " " + clean(e.get("summary"))[:600]).lower(), "aggregator": sid.startswith(("bing", "bt-", "gn-"))})
    return out


def hits(text: str, kws) -> int:
    return sum(1 for k in kws if re.search(r"(?<![\w])" + re.escape(k.lower()) + r"(?![\w])", text) or
               (not k.isascii() and k in text))


def latin(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    return not letters or sum(1 for c in letters if c < "ɐ") / len(letters) >= 0.7


def words(t: str) -> set[str]:
    return {w for w in WORD.findall(t.lower()) if len(w) >= 3 and w not in STOP}


def same(a: set, b: set) -> bool:
    s = len(a & b)
    return s >= 4 or (s >= 3 and s / max(1, len(a | b)) >= 0.5)


CAPS = re.compile(r"(?<!^)\b([A-Z][A-Za-z0-9]{2,})")


def same_story(a: dict, b: dict) -> bool:
    """Looser test for highlights: two headlines about one thing (same name and another shared word)."""
    ca = {w.lower() for w in CAPS.findall(a["title"])} | {a["title"].split()[0].lower()}
    cb = {w.lower() for w in CAPS.findall(b["title"])} | {b["title"].split()[0].lower()}
    return bool((ca & cb) - STOP) and len(a["_w"] & b["_w"]) >= 2


def recent(items: list[dict]) -> list[dict]:
    """The 2-day rule. Applied before duplicates are merged, so an old copy never replaces a fresh one."""
    return [i for i in items if (NOW - i["published"]).total_seconds() <= MAX_AGE_H * 3600]


def block_items(bid: str, cfg: dict, pool: dict) -> list[dict]:
    items = []
    for src in cfg["sources"]:
        for it in pool.get(src[2], []):
            it = dict(it, source_id=src[0], weight=src[3], filtered=src[4], sub=src[5] if len(src) > 5 else "")
            if src[0].startswith("bing-") and src[1] == "Bing News" and src[0][5:] in NAMED:
                if not hits(it["title"].lower(), [src[0][5:].lower()]):  # a company search must name it in the title
                    continue
            if src[0].startswith(("gn-", "bt-")):  # topic searches: the title itself must carry a block keyword
                if not hits(it["title"].lower(), cfg["keywords"]) and not (cfg.get("allow_cjk") and not latin(it["title"])):
                    continue
            if it["filtered"] and cfg.get("strict") and not hits(it["title"].lower(), cfg["strict"]) \
                    and not (cfg.get("allow_cjk") and not latin(it["title"])):
                continue
            if it["filtered"]:
                t_hits = hits(it["title"].lower(), cfg["keywords"])
                if not t_hits and hits(it["match"], cfg["keywords"]) < 2:
                    continue
            med = it["source"].lower()
            if med in NOISE_SOURCES or any(n in med for n in NOISE_SOURCES if len(n) > 4) or hits(it["title"].lower(), STOCK_NOISE):
                continue
            if not cfg.get("allow_cjk") and not latin(it["title"]):
                continue
            if cfg.get("subs") and (not it["sub"] or cfg.get("title_first")):  # sub-tab by the words in the title, first match wins
                # title_first: the title beats the label of the search it came from, which is only the fallback
                it["sub"] = next((name for name, kws in cfg["subs"].items() if hits(it["title"].lower(), kws)), it["sub"])
            items.append(it)
    return items


def score(it: dict, cfg: dict) -> float:
    age_h = max(0.0, (NOW - it["published"]).total_seconds() / 3600)
    boost = 1 + 0.2 * min(hits(it["match"], cfg.get("boost", [])), 3) + 0.15 * min(hits(it["match"], cfg["keywords"]), 3)
    photo = 1.1 if it["image"] else 1.0
    cov = 1 + 0.3 * (len(it.get("also", [])))
    return it["weight"] * 0.5 ** (age_h / cfg["half_life"]) * boost * photo * cov


def dedupe(items: list[dict]) -> list[dict]:
    kept: list[dict] = []
    for it in sorted(items, key=lambda i: (-i["weight"], not i["image"], -i["published"].timestamp())):
        w, n = words(it["title"]), norm(it["url"])
        for k in kept:
            if n == k["_n"] or same(w, k["_w"]):
                if it["source"] != k["source"] and it["source"] not in k["also"]:
                    k["also"].append(it["source"])
                if not k["image"] and it["image"]:
                    k["image"] = it["image"]
                break
        else:
            kept.append(dict(it, _n=n, _w=w, also=[]))
    return kept


def og_image(url: str) -> str:
    if urlsplit(url).netloc == "news.google.com":  # its page only offers the Google News logo
        return ""
    try:
        page = get(url, timeout=12)[:600_000].decode("utf-8", "replace")
    except Exception:
        return ""
    for key in ("og:image:secure_url", "og:image", "twitter:image", "twitter:image:src"):
        m = re.search(r"<meta[^>]+(?:property|name)=[\"']" + re.escape(key) + r"[\"'][^>]*content=[\"']([^\"']+)", page, re.I) \
            or re.search(r"<meta[^>]+content=[\"']([^\"']+)[\"'][^>]*(?:property|name)=[\"']" + re.escape(key) + r"[\"']", page, re.I)
        if m:
            u = https(urljoin(url, html.unescape(m.group(1))))
            if u:
                return u
    return ""


def bing_thumb(u: str) -> bool:
    return "bing.com/th" in u


def add_photos(items: list[dict]) -> None:
    def one(it):
        if not it["image"] or bing_thumb(it["image"]):
            better = og_image(it["url"])
            if better:
                it["image"] = better
    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(one, items))
    for it in items:
        if it["image"] and bing_thumb(it["image"]):
            it["image"] = it["image"].split("&")[0] + "&w=640&h=360&c=14"


def public(it: dict) -> dict:
    return {"id": hashlib.sha1(norm(it["url"]).encode()).hexdigest()[:12], "title": it["title"], "url": it["url"],
            "source": it["source"], "published": it["published"].strftime("%Y-%m-%dT%H:%M:%SZ"), "image": it["image"],
            "also": it.get("also", [])[:3], "sub": it.get("sub", "")}


def main() -> int:
    OUT.mkdir(exist_ok=True)
    urls = {s[2]: s for cfg in BLOCKS.values() for s in cfg["sources"]}
    pool, failed = {}, {}

    def fetch(u):
        for attempt in range(3):
            try:
                return u, parse(get(u), urls[u]), None
            except requests.HTTPError as e:
                if e.response is not None and e.response.status_code in (429, 503) and attempt < 2:
                    time.sleep(4 * (attempt + 1))
                    continue
                return u, [], type(e).__name__
            except Exception as e:
                return u, [], type(e).__name__
    t0 = time.time()
    google = [u for u in urls if "news.google.com" in u]
    other = [u for u in urls if u not in google]
    with ThreadPoolExecutor(max_workers=12) as ex, ThreadPoolExecutor(max_workers=3) as gx:
        results = list(ex.map(fetch, other)) + list(gx.map(fetch, google))
    for u, items, err in results:
        pool[u] = items
        if err:
            failed[u] = err
    print(f"fetched {len(urls)} feeds in {time.time() - t0:.0f}s, {len(failed)} failed", flush=True)

    claimed: set[str] = set()
    claimed_words: list[set] = []
    result = {}
    for bid in CLAIM_ORDER:
        cfg = BLOCKS[bid]
        items = dedupe(recent(block_items(bid, cfg, pool)))
        items = [i for i in items if i["_n"] not in claimed and not any(same(i["_w"], w) for w in claimed_words)]
        ranked = sorted(items, key=lambda i: score(i, cfg), reverse=True)
        top, per = [], {}
        for it in ranked:  # highlights: one per medium and one per story
            if len(top) < HIGHLIGHTS and it["source"] not in per and not any(same_story(it, t) for t in top):
                top.append(it); per[it["source"]] = 1
        for it in ranked:
            if len(top) < HIGHLIGHTS and it not in top and not any(same_story(it, t) for t in top):
                top.append(it)
        feed_pool = [i for i in items if i not in top]
        feed, cnt, per_sub = [], {}, {}
        newest = sorted(feed_pool, key=lambda i: i["published"], reverse=True)
        first = []
        for it in newest if cfg.get("title_first") else []:  # every sub-tab keeps its newest ones when the feed is full
            if it["sub"] and per_sub.get(it["sub"], 0) < SUB_MIN:
                per_sub[it["sub"]] = per_sub.get(it["sub"], 0) + 1
                first.append(it)
        for it in first + [i for i in newest if i not in first]:
            if cnt.get(it["source"], 0) >= PER_SOURCE_FEED or any(same(it["_w"], w) for w in claimed_words):
                continue
            cnt[it["source"]] = cnt.get(it["source"], 0) + 1
            feed.append(it)
            if len(feed) >= FEED_MAX:
                break
        feed.sort(key=lambda i: i["published"], reverse=True)
        for it in top + feed:
            claimed.add(it["_n"])
            claimed_words.append(it["_w"])
        leads = [i for s in cfg.get("subs", {}) for i in [x for x in feed if x["sub"] == s][:3]]  # a sub-tab may open with these
        add_photos(top + feed[:15] + [i for i in leads if i not in feed[:15]])
        fails = sorted({s[1] for s in cfg["sources"] if s[2] in failed})
        result[bid] = {"id": bid, "title": cfg["title"], "generated": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "max_age_h": MAX_AGE_H,
                       "highlights": [public(i) for i in top], "feed": [public(i) for i in feed],
                       "sources": len(cfg["sources"]), "sources_failed": fails}
        print(f"{bid:12} top={len(top)} feed={len(feed)} photos_top={sum(1 for i in top if i['image'])}/{len(top)} failed={len(fails)}", flush=True)
    for bid, doc in result.items():
        (OUT / f"{bid}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
