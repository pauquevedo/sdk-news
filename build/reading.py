"""Daily readings: Claude and Gemini each read the same headlines, without seeing each other, and write per block
what is going on, what to watch and why each highlight matters. Three grouped calls per model.

Every number a model writes must appear in its input; a field that fails the check is dropped. A missing key or a
failed call never breaks the job: that model's readings stay as they were (with their old date) or stay empty.
Needs ANTHROPIC_API_KEY and/or GEMINI_API_KEY as GitHub secrets.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

from . import edition

CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-4-carbon")
NOW = datetime.now(timezone.utc)
DATA = edition.DATA
GROUPS = getattr(edition.src, "READING_GROUPS", None) or {"business": ["competition", "mediation", "dsps"],
          "publishers": ["pub-us", "pub-emea", "pub-apac", "pub-china"],
          "tech": ["android", "ios", "tech", "radar"]}
ADVICE = re.compile(r"\b(buy|sell|you should|we recommend|investors should|go long|go short)\b", re.I)
NUM = re.compile(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?")

SDK_PROMPT = """You write the daily reading for "SDK News", the morning paper of a team that builds a mobile in-app advertising
SDK (Android, iOS, backend, QA, product and sales), spread over Madrid, Barcelona, Berlin and Beijing. Below are today's
headlines per block (JSON). {angle}

Tone: banter. Write like the funniest engineer in the team's chat: dry, cheeky, meme-aware, a bit of trash talk about
rivals' moves (never about real people's looks, private life, origin or anything personal; punch at companies and
situations, not people). Running jokes allowed: Android is superior to iOS, Gradle builds take forever, CocoaPods is dead,
"just one more adapter". One joke per text at most: the useful point must still be clear and true.

Rules:
- Say what it implies for a team that builds and sells an ad monetization SDK, not what the headline already says.
- Use only facts in the JSON. Every number you write must appear in the JSON. No figures from memory.
- No investment advice. Do not speak as "we" or as any company. Plain English, short sentences.
- If a headline is in Chinese, you may translate it in your text.

Return only a JSON object: {{"<block id>": {{"lead": "max 55 words: what is going on", "watch": "max 25 words: what to watch",
"why": {{"<highlight id>": "max 30 words: why it matters to an SDK team"}}}}}} for every block id in the input.

Headlines:
"""
SDK_ANGLE = {"claude": "You are Claude. Your angle: what changes for the product, the integration and the people who sell it. Be as funny as Gemini, not polite: you may tease Gemini once.",
         "gemini": "You are Gemini. Your angle: the risk, the exception or what most readers will miss. You may tease Claude once."}

PROMPT = getattr(edition.src, "READING_PROMPT", None) or SDK_PROMPT
ANGLE = getattr(edition.src, "READING_ANGLE", None) or SDK_ANGLE


def facts(block):
    p = DATA / f"{block}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    if block == "radar" and edition.NAME == "creative":
        return {"new_generative_models_last_14_days": [{"model": r["name"], "lab": r["lab"], "kind": r["kind"], "date": r["when"]}
                                                        for r in d.get("news", [])][:25]}
    if block == "radar":
        return {"new_versions_last_7_days": [{"sdk": r["name"], "platform": r["platform"], "version": r["version"],
                                             "date": r["when"]} for r in d.get("news", [])][:20]}
    if not d["highlights"]:  # quiet section under the 2-day rule: nothing to read, so no call
        return None
    return {"highlights": [{"id": i["id"], "title": i["title"], "source": i["source"], "date": i["published"][:10]}
                           for i in d["highlights"]],
            "more": [{"title": i["title"], "source": i["source"]} for i in d["feed"][:15]]}


def call_claude(prompt, key):
    r = requests.post("https://api.anthropic.com/v1/messages", timeout=120,
                      headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                      json={"model": CLAUDE_MODEL, "max_tokens": 12000, "messages": [{"role": "user", "content": prompt}]})
    r.raise_for_status()
    j = r.json()
    return "".join(b.get("text", "") for b in j.get("content", []) if b.get("type") == "text"), j.get("usage", {})


def call_gemini(prompt, key):
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent", timeout=180,
                      headers={"x-goog-api-key": key, "content-type": "application/json"},
                      json={"contents": [{"parts": [{"text": prompt}]}],
                            "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 12000}})
    r.raise_for_status()
    j = r.json()
    text = "".join(p.get("text", "") for c in j.get("candidates", [])[:1] for p in (c.get("content") or {}).get("parts", []))
    return text, j.get("usageMetadata", {})


def parse(text):
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    a, b = t.find("{"), t.rfind("}")
    try:
        j = json.loads(t[a:b + 1])
        return j if isinstance(j, dict) else {}
    except ValueError:
        return {}


def allowed(f):
    out = set(range(0, 13)) | set(range(2020, 2031))
    for n in NUM.findall(json.dumps(f, ensure_ascii=False)):
        out.add(float(n.replace(",", "")))
    return out


def ok(text, nums, limit):
    if not isinstance(text, str) or not text.strip() or len(text.split()) > limit * 1.4:
        return None
    text = " ".join(text.split())
    if ADVICE.search(text) or "http" in text:
        return None
    if any(float(n.replace(",", "")) not in nums for n in NUM.findall(text)):
        return None
    return text


def run_model(name, fn, key, inputs):
    out, usage = {}, []
    for blocks in GROUPS.values():
        f = {b: inputs[b] for b in blocks if inputs.get(b)}
        if not f:
            continue
        try:
            text, u = fn(PROMPT.format(angle=ANGLE[name]) + json.dumps(f, ensure_ascii=False), key)
        except Exception as e:
            print(f"{name}: call failed ({type(e).__name__})")
            continue
        usage.append(u)
        raw, nums = parse(text), allowed(f)
        missing = [b for b in f if not isinstance(raw.get(b), dict)]
        for b in missing:  # cut or unparsable answer: ask again for that block alone
            try:
                t2, u2 = fn(PROMPT.format(angle=ANGLE[name]) + json.dumps({b: f[b]}, ensure_ascii=False), key)
                usage.append(u2)
                raw.update(parse(t2))
            except Exception as e:
                print(f"{name}: retry for {b} failed ({type(e).__name__})")
        for b in blocks:
            r = raw.get(b) or {}
            if not isinstance(r, dict):
                continue
            ids = {h["id"] for h in (f.get(b) or {}).get("highlights", [])}
            why = {k: v for k, v in ((k, ok(v, nums, 30)) for k, v in (r.get("why") or {}).items() if k in ids) if v}
            out[b] = {"lead": ok(r.get("lead"), nums, 55), "watch": ok(r.get("watch"), nums, 25), "why": why}
    return out, usage


def main():
    p = DATA / "readings.json"
    doc = json.loads(p.read_text()) if p.exists() else {"models": {}}
    inputs = {b: facts(b) for g in GROUPS.values() for b in g}
    for name, fn, env, model in (("claude", call_claude, "ANTHROPIC_API_KEY", CLAUDE_MODEL),
                                 ("gemini", call_gemini, "GEMINI_API_KEY", GEMINI_MODEL)):
        key = os.environ.get(env)
        if not key:
            print(f"{name}: no key, readings left as they were")
            continue
        blocks, usage = run_model(name, fn, key, inputs)
        if blocks:
            doc["models"][name] = {"model": model, "written": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "blocks": blocks, "usage": usage}
            print(f"{name}: {len(blocks)} blocks")
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
