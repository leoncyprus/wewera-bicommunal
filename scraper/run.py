"""Daily data collection. A source that fails keeps its last file and is reported; nothing is invented."""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OSM = {"n": "node", "w": "way", "r": "relation", "node": "n", "way": "w", "relation": "r"}
LANGS = ("tr", "en", "el")

def now(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
def today(): return datetime.now(timezone(timedelta(hours=2))).date().isoformat()
def load(name): return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))
def day(v): return str(v)[:10]

def get(url, token=None, form=None):
    head = {"User-Agent": "wewera-bicommunal (+https://wewera.com)"}
    if token: head["Authorization"] = f"Bearer {token}"
    body = urllib.parse.urlencode(form).encode() if form else None
    for wait in (5, 20, 60, None):                        # free services answer 429 when many people share an address
        try:
            with urllib.request.urlopen(urllib.request.Request(url, body, head), timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if wait is None or e.code not in (429, 500, 502, 503, 504): raise
            time.sleep(wait)

def weather(cfg):
    towns = cfg["weather"]["places"]; col = lambda k: ",".join(str(p[k]) for p in towns)
    url = (f"https://api.open-meteo.com/v1/forecast?latitude={col('lat')}&longitude={col('lon')}"
           "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Asia%2FNicosia&forecast_days=7")
    out = []
    for p, r in zip(towns, get(url), strict=True):
        d = r["daily"]
        out.append({"id": p["id"], "side": p["side"], "name": p["name"], "source_url": cfg["weather"]["provider"], "updated_at": now(), "days": [
            {"d": a, "max": round(b), "min": round(c), "rain": e} for a, b, c, e in
            zip(d["time"], d["temperature_2m_max"], d["temperature_2m_min"], d["precipitation_probability_max"])]})
    return out

def events(cfg):
    """Public events from the checked calendar, plus the Technical Committees and other bicommunal events."""
    raw, out = get(cfg["events"]["url"]), []
    three = lambda v: dict(zip(LANGS, v)) if v else None
    for e in raw["olay"]:
        if e["d"] >= today() and e.get("kind") == "e" and e.get("src"):          # no source, no entry
            out.append({"type": "public", "side": {"n": "north", "s": "south", "b": "both"}[e["side"]], "date": e["d"], "end": e.get("son"),
                        "time": e.get("saat"), "title": three(e["t"]), "place": three(e.get("yer")), "source_url": e["src"], "updated_at": raw["guncel"]})
    bi = load("bicommunal.yaml")
    out += [{**e, "updated_at": day(bi["updated_at"])} for e in bi["events"]]
    return sorted(out, key=lambda e: e["date"] or "")

def places(raw, kinds):
    """Guide rows as readable records. Rows without a public OpenStreetMap address are left out."""
    out = []
    for r in raw["k"]:
        m = re.fullmatch(r"([nwr])(\d+)", r[0])
        if r[1] in kinds and m:
            out.append({"id": r[0], "kind": r[1], "name": {"tr": r[4], "en": r[5] or r[4], "el": r[6] or r[4]}, "lat": r[2], "lon": r[3],
                        "region": r[12], "pet_friendly": len(r) > 13 and bool(r[13]), "step_free": len(r) > 14 and r[14] == "e",
                        "source_url": f"https://www.openstreetmap.org/{OSM[m[1]]}/{m[2]}", "updated_at": raw["guncel"]})
    return out

def pet_friendly():
    """Places to stay that accept animals, grouped by region."""
    c, names = load("pet-friendly.yaml"), load("regions.yaml")
    return {"note": "Ask the hotel about size limits and fees before you book.", "regions": [{"region": k, "side": v["side"], "name": v["name"],
            "hotels": [{**{a: b for a, b in h.items() if a != "region"}, "updated_at": day(c["updated_at"])} for h in c["hotels"] if h["region"] == k]} for k, v in names.items()]}

ACCESS = '["wheelchair"~"^(yes|limited|designated)$"]'
def accessible(cfg):
    """Places for visitors that OpenStreetMap marks as reachable by wheelchair, fully or in part."""
    box = "(34.5,32.2,35.75,34.65)"
    kinds = ['["tourism"]', '["historic"]', '["natural"="beach"]', '["leisure"~"^(park|beach_resort|marina|garden|nature_reserve)$"]',
             '["amenity"~"^(restaurant|cafe|bar|pub|theatre|arts_centre|cinema|place_of_worship|marketplace|fast_food|ice_cream)$"]']
    d = get(cfg["accessible"]["url"], form={"data": "[out:json][timeout:90];(" + "".join(f"nwr{ACCESS}{k}{box};" for k in kinds) + ");out center tags;"})
    out = []
    for x in d["elements"]:
        t, at = x["tags"], x.get("center", x)
        if "name" not in t: continue
        key = next(k for k in ("tourism", "historic", "natural", "leisure", "amenity") if k in t)
        out.append({"id": OSM[x["type"]] + str(x["id"]), "kind": t[key], "name": {"tr": t.get("name:tr", t["name"]), "en": t.get("name:en", t["name"]), "el": t.get("name:el", t["name"])},
                    "access": "partial" if t["wheelchair"] == "limited" else "full", "lat": round(at["lat"], 5), "lon": round(at["lon"], 5),
                    "source_url": f"https://www.openstreetmap.org/{x['type']}/{x['id']}", "updated_at": d["osm3s"]["timestamp_osm_base"][:10]})
    if len(out) < 100: raise ValueError(f"only {len(out)} places, looks like a broken answer")
    return sorted(out, key=lambda p: p["id"])

def transport(raw):
    c = load("transport.yaml"); u = day(c["updated_at"])
    return {"routes": [{**r, "updated_at": u} for r in c["routes"]], "car_hire": [{**r, "updated_at": u} for r in c["car_hire"]], "taxi_companies": places(raw, {"tak"})}

def news(cfg):
    """Headlines and links of the last seven days, up to 30 from each side. No article text is stored."""
    raw, limit = get(cfg["news"]["url"]), (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%dT%H:%MZ")
    old = json.loads((DATA / "news.json").read_text(encoding="utf-8")) if (DATA / "news.json").exists() else []
    seen = {n["source_url"]: n for n in old}
    for key, side in (("n", "north"), ("s", "south")):
        for h in raw.get(key, []):
            seen[h["u"]] = {"title": h["t"], "side": side, "source": h["src"], "lang": h["lang"], "source_url": h["u"],
                            "published_at": datetime.fromtimestamp(h["at"] / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "updated_at": now()}
    fresh = sorted((n for n in seen.values() if n["published_at"] >= limit), key=lambda n: n["published_at"], reverse=True)
    return [n for s in ("north", "south") for n in [x for x in fresh if x["side"] == s][:30]]

def parse_report(issue, ids):
    """One waiting-time report from an issue form. Only the crossing and the minutes are kept, never the person."""
    body = issue.get("body") or ""
    k = re.search(r"\((k[1-9])\)", body); m = re.search(r"###[^\n]*(?:minutes|dakika)[^\n]*\n+\s*(\d{1,3})\b", body, re.I)
    if not re.search(r"- \[x\]", body, re.I): return None            # no consent, no use
    if not k or not m or k[1] not in ids or int(m[1]) > 300: return None
    return {"id": k[1], "min": int(m[1]), "source_url": issue.get("html_url", ""), "updated_at": issue["created_at"]}

def borders():
    c = load("borders.yaml"); u = day(c["updated_at"]); ids = {b["id"] for b in c["borders"]}
    repo, reports = os.getenv("GITHUB_REPOSITORY"), []
    if repo:                                              # a maintainer adds the "verified" label by hand
        since = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
        issues = get(f"https://api.github.com/repos/{repo}/issues?labels=crossing,verified&state=all&since={since}", os.getenv("GITHUB_TOKEN"))
        reports = [r for r in (parse_report(i, ids) for i in issues) if r and r["updated_at"] >= since]
    mark = lambda b: {**b, "source_url": b.get("source_url", c["source_url"]), "updated_at": u}
    return {"borders": [mark(b) for b in c["borders"]], "planned": [mark(b) for b in c["planned"]], "rules": c["rules"], "reports": reports}

def prices():
    c = load("matching.yaml"); c["updated_at"] = day(c["updated_at"])
    for p in c["pairs"]:
        for s in ("north", "south"): p[s]["updated_at"] = c["updated_at"]
    return c

def records(name, data):
    if name == "transport": return data["routes"] + data["car_hire"] + data["taxi_companies"]
    if name == "borders": return data["borders"] + data["planned"] + data["reports"]
    if name == "pet-friendly": return [h for r in data["regions"] for h in r["hotels"]]
    if name == "prices": return [p[s] for p in data["pairs"] for s in ("north", "south")]
    return data if isinstance(data, list) else [data]

def check(name, data):
    """Every record must say where it came from and when. A file that does not is not written."""
    bad = [r for r in records(name, data) if not str(r.get("source_url", "")).startswith(("https://", "http://")) or not r.get("updated_at")]
    if bad: raise ValueError(f"{len(bad)} record(s) without source_url or updated_at, first: {str(bad[0])[:120]}")

def main():
    cfg, failed, status, cache = load("sources.yaml"), [], {}, []
    DATA.mkdir(exist_ok=True)
    def raw():
        if not cache: cache.append(get(cfg["guide"]["url"]))
        return cache[0]
    jobs = {"weather": lambda: weather(cfg), "rates": lambda: {**get(cfg["rates"]["url"]), "source_url": cfg["rates"]["url"], "updated_at": now()},
            "events": lambda: events(cfg), "news": lambda: news(cfg), "restaurants": lambda: places(raw(), {"res", "tav"}),
            "places": lambda: places(raw(), {"kaf", "ote", "gez", "pla", "vet", "bar"}), "pet-friendly": pet_friendly,
            "accessible": lambda: accessible(cfg), "transport": lambda: transport(raw()), "borders": borders, "prices": prices}
    for name, job in jobs.items():
        try:
            data = job(); check(name, data)
            (DATA / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
            status[name] = now()
        except Exception as e:
            failed.append(name); print(f"{name}: {type(e).__name__}: {e}", file=sys.stderr)
    f = DATA / "status.json"; old = json.loads(f.read_text()) if f.exists() else {}
    f.write_text(json.dumps({k: v for k, v in {**old, **status}.items() if k in jobs}, indent=1) + "\n")
    print("ok:", ", ".join(status), "| failed:", ", ".join(failed) or "none")
    return 1 if len(failed) == len(jobs) else 0

if __name__ == "__main__": sys.exit(main())
