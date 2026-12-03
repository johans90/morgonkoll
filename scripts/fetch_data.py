"""Fetch SVT headlines and SMHI warnings for Stockholm into data.json."""
import json
import urllib.parse
import uuid
import re
import html
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "sv-SE,sv;q=0.9"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


ATOM = "{http://www.w3.org/2005/Atom}"


def feed(url, n=8):
    root = ET.fromstring(get(url))
    out = []
    for item in list(root.iter("item")) or list(root.iter(ATOM + "entry")):
        title = (item.findtext("title") or item.findtext(ATOM + "title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not link:
            el = item.find(ATOM + "link")
            link = el.get("href", "") if el is not None else ""
        if title and link.startswith("http"):
            out.append({"title": title, "link": link})
        if len(out) >= n:
            break
    return out


def news():
    return feed("https://www.svt.se/nyheter/rss.xml")


def tech():
    # Swedish IT press first; fall back to Ars Technica if it fails.
    for url in ("https://computersweden.se/feed/", "https://feeds.arstechnica.com/arstechnica/index"):
        try:
            items = feed(url)
            if items:
                return {"source": "Computer Sweden" if "computersweden" in url else "Ars Technica", "items": items}
        except Exception as e:
            print(f"tech feed {url} failed: {e}")
    return None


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


PRODUCT = re.compile(
    r'"url":"(/se/[^"]+)","displayName":"((?:[^"\\]|\\.)+)".{0,6000}?'
    r'"brand":"((?:[^"\\]|\\.)*)".{0,6000}?'
    r'"price":\{"current":\{"inclVat":([\d.]+).{0,120}?"regular":\{"inclVat":([\d.]+)', re.S)


def outnorth(url, pages=12):
    seen, items = set(), []
    for page in range(1, pages + 1):
        body = get(f"{url}?page={page}").decode("utf-8", "replace")
        found = PRODUCT.findall(body)
        new = [f for f in found if f[0] not in seen]
        if not new:
            break
        for path, name, brand, cur, reg in new:
            seen.add(path)
            name = html.unescape(name.replace("\\'", "'").replace('\\"', '"'))
            items.append({"name": name, "brand": brand, "price": float(cur), "regular": float(reg),
                          "link": "https://www.outnorth.com" + path})
    return items


def xxl(query, any_of=(), exclude=()):
    """XXL's product search runs on Voyado Elevate's public storefront API."""
    key = str(uuid.uuid4())
    items, skip = [], 0
    while skip < 600:
        q = urllib.parse.urlencode({"market": "SE", "locale": "sv-SE", "customerKey": key, "sessionKey": key,
                                    "touchpoint": "desktop", "q": query, "limit": 100, "skip": skip})
        data = json.loads(get("https://wae24fd27.elevate-api.cloud/api/storefront/v3/queries/search-page?" + q))
        groups = (data.get("primaryList") or {}).get("productGroups") or []
        prods = [p for g in groups for p in g.get("products", [])[:1]]
        if not prods:
            break
        for p in prods:
            title = p.get("title") or ""
            t = title.lower()
            if not p.get("inStock") or (any_of and not any(m in t for m in any_of)) \
                    or any(re.search(r"\b" + x, t) for x in exclude):
                continue
            sell = (p.get("sellingPrice") or {}).get("min")
            lst = (p.get("listPrice") or {}).get("max") or sell
            if sell:
                items.append({"name": f"{p.get('brand', '')} {title}".strip(), "brand": p.get("brand", ""),
                              "price": float(sell), "regular": float(lst), "link": "https://www.xxl.se" + p.get("link", "")})
        skip += 100
    return items


def deals():
    with open("wishlist.json", encoding="utf-8") as f:
        wishes = json.load(f)
    out = []
    for w in wishes:
        items, failed, checked = [], [], 0
        for src in w.get("sources", []):
            try:
                got = outnorth(src["url"]) if "url" in src else xxl(src["query"], [m.lower() for m in src.get("anyOf", [])], [x.lower() for x in src.get("exclude", [])])
                checked += len(got)
                items += [{**it, "store": src["store"]} for it in got]
            except Exception as e:
                print(f"deals {w['name']} / {src.get('store')} failed: {e}")
                failed.append(src.get("store", "?"))
        hits, keys = [], set()
        for it in items:
            if it["regular"] <= 0:
                continue
            off = round(100 * (1 - it["price"] / it["regular"]))
            if it["price"] > w.get("maxPrice", 1e9) or off < w.get("minDiscount", 0):
                continue
            # one entry per model and store: colour variants share name start and price
            key = (it["store"], it["brand"], " ".join(it["name"].split()[:5]), it["price"])
            if key in keys:
                continue
            keys.add(key)
            hits.append({**it, "off": off})
        hits.sort(key=lambda x: (-x["off"], x["price"]))
        # best 3 from each store first, then fill up with the overall best
        picked = []
        for store in dict.fromkeys(h["store"] for h in hits):
            picked += [h for h in hits if h["store"] == store][:3]
        picked += [h for h in hits if h not in picked]
        hits = sorted(picked[:8], key=lambda x: (-x["off"], x["price"]))
        out.append({"name": w["name"], "maxPrice": w.get("maxPrice"), "checked": checked, "failed": failed,
                    "items": hits[:8] if checked or not failed else None})
    return out


MONTHS = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti",
          "september", "oktober", "november", "december"]


def theme_days():
    """Today's and tomorrow's theme days from temadagar.se."""
    today = datetime.now(ZoneInfo("Europe/Stockholm")).date()
    out = {}
    for d in (today, today + timedelta(days=1)):
        url = f"https://temadagar.se/{d.day}-{MONTHS[d.month - 1]}/"
        body = get(url).decode("utf-8", "replace")
        lst = re.search(r'<ul class="td-datelist">(.*?)</ul>', body, re.S)
        items = []
        for href, name in re.findall(r'<a href="(/[^"]+)">(.*?)<span', lst.group(1) if lst else "", re.S):
            items.append({"name": html.unescape(re.sub(r"<[^>]+>", "", name)).strip(),
                          "link": "https://temadagar.se" + href})
        out[d.isoformat()] = {"url": url, "items": items}
    return out


result = {"updated": datetime.now(timezone.utc).isoformat()}
for key, fn in (("news", news), ("tech", tech), ("warnings", warnings), ("deals", deals), ("days", theme_days)):
    try:
        result[key] = fn()
    except Exception as e:  # keep the other part if one source fails
        print(f"{key} failed: {e}")
        result[key] = None

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print(json.dumps(result, ensure_ascii=False)[:1500])
