"""Fetch SVT headlines and SMHI warnings for Stockholm into data.json."""
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

UA = {"User-Agent": "morgonkoll (github.com/johans90/morgonkoll)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def news():
    root = ET.fromstring(get("https://www.svt.se/nyheter/rss.xml"))
    out = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if title and link.startswith("http"):
            out.append({"title": title, "link": link})
        if len(out) >= 8:
            break
    return out


def warnings():
    data = json.loads(get("https://opendata-download-warnings.smhi.se/ibww/api/version/1/warning.json"))
    out = []
    for w in data:
        event = (w.get("event") or {}).get("sv", "")
        for a in w.get("warningAreas", []):
            areas = a.get("affectedAreas") or []
            if not any(x.get("id") == 1 or "Stockholm" in (x.get("sv") or "") for x in areas):
                continue
            descs = [d.get("text", {}).get("sv", "") for d in a.get("descriptions", [])]
            out.append({
                "event": event,
                "level": (a.get("warningLevel") or {}).get("code", ""),
                "levelText": (a.get("warningLevel") or {}).get("sv", ""),
                "area": (a.get("areaName") or {}).get("sv", ""),
                "what": (a.get("eventDescription") or {}).get("sv", ""),
                "start": a.get("approximateStart"),
                "end": a.get("approximateEnd"),
                "text": " ".join(t for t in descs if t)[:400],
            })
    return out


result = {"updated": datetime.now(timezone.utc).isoformat()}
for key, fn in (("news", news), ("warnings", warnings)):
    try:
        result[key] = fn()
    except Exception as e:  # keep the other part if one source fails
        print(f"{key} failed: {e}")
        result[key] = None

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print(json.dumps(result, ensure_ascii=False)[:1500])
