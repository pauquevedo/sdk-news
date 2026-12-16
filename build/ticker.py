"""Tech ticker for the top of the page, like a stock exchange tape.

Real numbers only:
- Memory spot prices from DRAMeXchange's public homepage (DRAM chips update daily; modules, GDDR and NAND wafers weekly).
  The change shown is the one DRAMeXchange publishes for that item (session change or weekly average change).
- Chip and AI stocks from Yahoo Finance's public chart endpoint: last close and change versus the previous close.
- "AI index": the plain average of the daily changes of eight AI stocks, computed here. It is our own toy index, not a market index.
If a source fails, the last good values stay, marked with their date.
"""
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import requests

OUT = Path("data/ticker.json")
UA = {"User-Agent": "Mozilla/5.0 (compatible; sdk-news/1.0; +https://github.com/pauquevedo/sdk-news)"}

# (label on the tape, exact item name on DRAMeXchange, unit, how often the source updates it)
MEMORY = [
    ("RAM · DDR5 16Gb chip", "DDR5 16Gb (2Gx8) 4800/5600", "day"),
    ("RAM · DDR4 16Gb chip", "DDR4 16Gb (2Gx8) 3200", "day"),
    ("RAM · DDR3 4Gb chip (vintage)", "4Gb 512Mx8 1600/1866", "day"),
    ("RAM · DDR5 16GB stick", "DDR5 UDIMM 16GB 4800/5600", "week"),
    ("Server RAM · DDR5 32GB RDIMM", "DDR5 RDIMM 32GB 4800/5600", "week"),
    ("GPU memory · GDDR6 8Gb", "GDDR6  8Gb", "week"),
    ("SSD · 512Gb TLC wafer", "512Gb TLC", "week"),
]
STOCKS = [
    ("NVDA", "GPU overlord"),
    ("AMD", "CPU + GPU"),
    ("INTC", "CPU"),
    ("MU", "RAM maker"),
    ("TSM", "makes everyone's chips"),
    ("AAPL", "iOS lobby"),
    ("GOOGL", "Android lobby"),
]
AI_BASKET = ["NVDA", "MSFT", "GOOGL", "META", "AMZN", "AVGO", "TSM", "AMD"]


def memory():
    r = requests.get("https://www.dramexchange.com/", headers=UA, timeout=30)
    r.raise_for_status()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", r.text, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "|", t))
    cells = [c.strip() for c in t.split("|") if c.strip()]
    updates = [i for i, c in enumerate(cells) if c.startswith("Last Update")]
    out = []
    for label, item, every in MEMORY:
        if item not in cells:
            continue
        i = cells.index(item)
        row = cells[i + 1:i + 7]  # high, low, session high, session low, average, change
        try:
            avg = float(row[4])
            chg = float(row[5].replace("%", "").strip())
        except (ValueError, IndexError):
            continue
        upd = [cells[u] for u in updates if u < i]
        asof = upd[-1].split(":", 1)[1].strip() if upd else ""
        out.append({"label": label, "price": avg, "unit": "USD", "chg": chg, "period": "1W" if every == "week" else "1D",
                    "asof": asof, "src": "DRAMeXchange spot"})
    return out


def closes(sym):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1mo&interval=1d",
                     headers=UA, timeout=25)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    pts = [(ts, c) for ts, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"]) if c is not None]
    # Yahoo often leaves the latest session's close empty in the series but gives it in meta.
    m = res.get("meta", {})
    last_t, last_p = m.get("regularMarketTime"), m.get("regularMarketPrice")
    if last_t and last_p and pts and last_t - pts[-1][0] > 20 * 3600:
        pts.append((last_t, last_p))
    return pts


def stocks():
    out, ai = [], []
    cache = {}
    for sym in {s for s, _ in STOCKS} | set(AI_BASKET):
        try:
            cache[sym] = closes(sym)
        except Exception as e:  # one bad symbol never stops the tape
            print("ticker: no data for", sym, e)
    for sym, note in STOCKS:
        p = cache.get(sym)
        if not p or len(p) < 2:
            continue
        last, prev = p[-1][1], p[-2][1]
        wk = p[-6][1] if len(p) >= 6 else None
        out.append({"label": f"${sym}", "note": note, "price": round(last, 2), "unit": "USD",
                    "chg": round((last / prev - 1) * 100, 2),
                    "chg_w": round((last / wk - 1) * 100, 2) if wk else None, "period": "1D",
                    "asof": datetime.fromtimestamp(p[-1][0], timezone.utc).strftime("%b %d"), "src": "Yahoo Finance"})
    for sym in AI_BASKET:
        p = cache.get(sym)
        if p and len(p) >= 2:
            ai.append((p[-1][1] / p[-2][1] - 1) * 100)
    idx = None
    if len(ai) >= 6:
        idx = {"label": "AI HYPE INDEX", "note": "average of " + ", ".join(AI_BASKET), "price": None,
               "chg": round(sum(ai) / len(ai), 2), "period": "1D", "src": "our average of Yahoo Finance closes",
               "n": len(ai)}
    return out, idx


def main():
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    data = {"generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    try:
        data["memory"] = memory()
    except Exception as e:
        print("ticker: memory failed", e)
    if not data.get("memory"):
        data["memory"] = old.get("memory", [])
    try:
        data["stocks"], data["ai"] = stocks()
    except Exception as e:
        print("ticker: stocks failed", e)
    if not data.get("stocks"):
        data["stocks"] = old.get("stocks", [])
    if not data.get("ai"):
        data["ai"] = old.get("ai")
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    print("ticker:", len(data["memory"]), "memory,", len(data["stocks"]), "stocks, ai", bool(data["ai"]))


if __name__ == "__main__":
    main()
