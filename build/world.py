"""Weather (Open-Meteo, no key) and public holidays (Nager.Date, no key) for the team's four cities."""
import json
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

from . import edition

CITIES = getattr(edition.src, "CITIES", None) or [
    {"id": "madrid", "name": "Madrid", "country": "ES", "county": "ES-MD", "lat": 40.4168, "lon": -3.7038, "tz": "Europe/Madrid"},
    {"id": "barcelona", "name": "Barcelona", "country": "ES", "county": "ES-CT", "lat": 41.3874, "lon": 2.1686, "tz": "Europe/Madrid"},
    {"id": "berlin", "name": "Berlin", "country": "DE", "county": "DE-BE", "lat": 52.52, "lon": 13.405, "tz": "Europe/Berlin"},
    {"id": "beijing", "name": "Beijing", "country": "CN", "county": None, "lat": 39.9042, "lon": 116.4074, "tz": "Asia/Shanghai"},
]
UA = {"User-Agent": "sdk-news/1.0 (+https://github.com/pauquevedo/sdk-news)"}


def weather_all(cities):
    """One request for all cities (Open-Meteo rate-limits busy IPs), with retries."""
    url = ("https://api.open-meteo.com/v1/forecast?latitude=" + ",".join(str(c["lat"]) for c in cities)
           + "&longitude=" + ",".join(str(c["lon"]) for c in cities)
           + "&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m,is_day"
           "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&forecast_days=3&timezone=auto")
    for attempt in range(4):
        r = requests.get(url, headers=UA, timeout=25)
        if r.ok:
            j = r.json()
            return j if isinstance(j, list) else [j]
        time.sleep(5 * (attempt + 1))
    r.raise_for_status()


def shape(j):
    cur, d = j["current"], j["daily"]
    return {"temp": round(cur["temperature_2m"]), "feels": round(cur["apparent_temperature"]), "code": cur["weather_code"],
            "wind": round(cur["wind_speed_10m"]), "is_day": cur["is_day"],
            "days": [{"date": d["time"][i], "code": d["weather_code"][i], "max": round(d["temperature_2m_max"][i]),
                      "min": round(d["temperature_2m_min"][i]), "rain": d["precipitation_probability_max"][i]} for i in range(len(d["time"]))]}


def holidays(country, years):
    out = []
    for y in years:
        r = requests.get(f"https://date.nager.at/api/v3/PublicHolidays/{y}/{country}", headers=UA, timeout=20)
        if r.ok:
            out += r.json()
    return out


def main():
    today = date.today()
    horizon = today + timedelta(days=60)
    years = sorted({today.year, horizon.year})
    cache, cities, events = {}, [], []
    old = {}
    p = edition.DATA / "world.json"
    if p.exists():
        old = {c["id"]: c.get("weather") for c in json.loads(p.read_text()).get("cities", [])}
    try:
        ws = [shape(j) for j in weather_all(CITIES)]
    except Exception as e:
        print(f"weather failed ({type(e).__name__}), keeping the last values")
        ws = [old.get(c["id"]) or {"error": type(e).__name__} for c in CITIES]
    for c, w in zip(CITIES, ws):
        cities.append(dict(c, weather=w))
        if c["country"] not in cache:
            try:
                cache[c["country"]] = holidays(c["country"], years)
            except Exception:
                cache[c["country"]] = []
        for h in cache[c["country"]]:
            d = date.fromisoformat(h["date"])
            if not (today - timedelta(days=1) <= d <= horizon):
                continue
            counties = h.get("counties")
            if counties and c["county"] not in counties:
                continue
            events.append({"date": h["date"], "city": c["name"], "name": h.get("name") or h.get("localName"),
                           "local": h.get("localName"), "national": not counties})
    events.sort(key=lambda e: (e["date"], e["city"]))
    doc = {"generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "cities": cities, "holidays": events}
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    print(f"world: {len(cities)} cities, {len(events)} holidays in the next 60 days")


if __name__ == "__main__":
    main()
