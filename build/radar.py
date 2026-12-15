"""Version radar: Android from Maven repositories (version and date), iOS from Swift Package Manager tags,
Unity/Flutter/React Native wrappers from GitHub tags, pub.dev and npm. Writes data/radar.json and keeps
data/radar_state.json to know when each version was first seen."""
import json
import os
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests

from .sources import MAVEN, SPM, WRAPPERS

UA = "Mozilla/5.0 (compatible; sdk-news/1.0; version radar)"
NOW = datetime.now(timezone.utc)
TODAY = NOW.strftime("%Y-%m-%d")
OUT = Path("data")
VER = re.compile(r"^v?(\d+(?:\.\d+){1,3})$")


def get(url):
    for attempt in range(3):
        r = requests.get(url, headers={"User-Agent": UA}, timeout=20)
        if r.status_code != 429:
            r.raise_for_status()
            return r
        time.sleep(4 + 4 * attempt)
    r.raise_for_status()


def maven(row):
    name, coord, repo, med = row
    g, a = coord.split(":")
    try:
        t = get(f"{repo}{g.replace('.', '/')}/{a}/maven-metadata.xml").text
    except Exception as e:
        return {"name": name, "platform": "Android", "error": type(e).__name__}
    stable = [v for v in re.findall(r"<version>([^<]+)</version>", t) if VER.match(v)]
    latest = (re.search(r"<release>([^<]+)<", t) or [None, ""])[1]
    if not VER.match(latest or "") and stable:
        latest = stable[-1]
    upd = re.search(r"<lastUpdated>(\d{4})(\d{2})(\d{2})", t)
    return {"name": name, "platform": "Android", "version": latest, "date": f"{upd[1]}-{upd[2]}-{upd[3]}" if upd else "",
            "source": "Maven", "mediation": med, "link": f"{repo}{g.replace('.', '/')}/{a}/"}


def vkey(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def git_tags(repo):
    p = subprocess.run(["git", "ls-remote", "--tags", "--refs", f"https://github.com/{repo}"], capture_output=True,
                       timeout=60, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    tags = []
    for line in p.stdout.decode().splitlines():
        tag = line.split("refs/tags/")[-1]
        m = re.search(r"(\d+(?:[._]\d+){1,3})$", tag)
        if m and not re.search(r"(beta|alpha|rc|test|doc)", tag, re.I):
            tags.append((vkey(m.group(1).replace("_", ".")), m.group(1).replace("_", ".")))
    return max(tags)[1] if tags else ""


def spm(row):
    name, repo = row
    try:
        v = git_tags(repo)
    except Exception as e:
        return {"name": name, "platform": "iOS", "error": type(e).__name__}
    return {"name": name, "platform": "iOS", "version": v, "date": "", "source": "Swift Package Manager",
            "link": f"https://github.com/{repo}/tags"}


def wrapper(row):
    name, plat, kind, ref = row
    try:
        if kind == "git":
            v, d, link = git_tags(ref), "", f"https://github.com/{ref}/tags"
        elif kind == "pub":
            j = get(f"https://pub.dev/api/packages/{ref}").json()["latest"]
            v, d, link = j["version"], j.get("published", "")[:10], f"https://pub.dev/packages/{ref}/changelog"
        else:
            j = get(f"https://registry.npmjs.org/{ref}").json()
            v = j["dist-tags"]["latest"]
            d, link = j.get("time", {}).get(v, "")[:10], f"https://www.npmjs.com/package/{ref}"
    except Exception as e:
        return {"name": name, "platform": plat, "error": type(e).__name__}
    return {"name": name, "platform": plat, "version": v, "date": d, "source": kind, "link": link}


def main():
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as ex:
        rows = list(ex.map(maven, MAVEN))
    for r in SPM:  # one at a time: git transfers are rate limited
        rows.append(spm(r))
    for r in WRAPPERS:
        rows.append(wrapper(r))
    sp = OUT / "radar_state.json"
    state = json.loads(sp.read_text()) if sp.exists() else {}
    first_run = not state
    for r in rows:
        if not r.get("version"):
            continue
        k = f"{r['name']}|{r['platform']}|{r['version']}"
        if k not in state:
            state[k] = r.get("date") or ("" if first_run else TODAY)
        r["seen"] = state[k]
        r["when"] = r.get("date") or r["seen"]
    sp.write_text(json.dumps(state, indent=0, sort_keys=True))
    news = sorted([r for r in rows if r.get("when") and (NOW - datetime.fromisoformat(r["when"]).replace(tzinfo=timezone.utc)).days <= 7],
                  key=lambda r: r["when"], reverse=True)
    doc = {"generated": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "news": news, "rows": rows,
           "note": "CocoaPods trunk is read-only since 2 Dec 2026, so iOS versions come from Swift Package Manager tags."}
    (OUT / "radar.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    print(f"radar: {len(rows)} rows, {sum(1 for r in rows if r.get('error'))} errors, {len(news)} new in 7 days")


if __name__ == "__main__":
    main()
