"""Collects the daily data. A failed source keeps yesterday's file and is reported; nothing is invented."""
import json, os, re, sys, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

def load(name): return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))

def get(url, token=None):
    head = {"User-Agent": "wewera-bicommunal (+https://wewera.com)"}
    if token: head["Authorization"] = f"Bearer {token}"
    for wait in (5, 20, 60, None):                        # free services answer 429 when many people share an address
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if wait is None or e.code not in (429, 500, 502, 503): raise
            time.sleep(wait)

def weather(cfg):
    places = cfg["weather"]["places"]; col = lambda k: ",".join(str(p[k]) for p in places)
    url = (f"https://api.open-meteo.com/v1/forecast?latitude={col('lat')}&longitude={col('lon')}"
           "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Asia%2FNicosia&forecast_days=3")
    out = []
    for p, r in zip(places, get(url), strict=True):
        d = r["daily"]
        out.append({"id": p["id"], "side": p["side"], "name": p["name"], "days": [
            {"d": a, "max": round(b), "min": round(c), "rain": e} for a, b, c, e in
            zip(d["time"], d["temperature_2m_max"], d["temperature_2m_min"], d["precipitation_probability_max"])]})
    return out

def events(cfg, today=None):
    today = today or datetime.now(timezone(timedelta(hours=2))).date().isoformat()
    ev = [e for e in get(cfg["events"]["url"])["olay"] if e["d"] >= today and e.get("kind") == "e"]
    side = lambda s: [e for e in ev if e["side"] in (s, "b")][:6]
    picked = {json.dumps(e, sort_keys=True): e for e in side("n") + side("s")}      # same number from each side
    return sorted(picked.values(), key=lambda e: e["d"])

def guide(cfg):
    keep = {"res", "tav", "kaf", "ote", "gez", "pla", "vet", "bar"}
    return [r for r in get(cfg["guide"]["url"])["k"] if r[1] in keep]

def parse_report(issue, ids):
    """One waiting-time report from an issue form. Only the crossing and the minutes are kept, never the person."""
    body = issue.get("body") or ""
    k = re.search(r"\((k[1-9])\)", body); m = re.search(r"###[^\n]*(?:minutes|dakika)[^\n]*\n+\s*(\d{1,3})\b", body, re.I)
    if not k or not m or k[1] not in ids or int(m[1]) > 300: return None
    return {"id": k[1], "min": int(m[1]), "at": issue["created_at"]}

def crossings(cfg):
    ids = {c["id"] for c in cfg["crossings"]}
    repo, reports = os.getenv("GITHUB_REPOSITORY"), []
    if repo:                                              # a maintainer adds the "verified" label by hand
        since = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
        issues = get(f"https://api.github.com/repos/{repo}/issues?labels=crossing,verified&state=all&since={since}", os.getenv("GITHUB_TOKEN"))
        reports = [r for r in (parse_report(i, ids) for i in issues) if r and r["at"] >= since]
    return {"places": cfg["crossings"], "reports": reports}

def main():
    cfg, failed = load("sources.yaml"), []
    DATA.mkdir(exist_ok=True)
    jobs = {"weather": lambda: weather(cfg), "rates": lambda: get(cfg["rates"]["url"]), "events": lambda: events(cfg),
            "guide": lambda: guide(cfg), "crossings": lambda: crossings(cfg), "prices": lambda: load("matching.yaml")}
    status = {}
    for name, job in jobs.items():
        f = DATA / f"{name}.json"
        try:
            f.write_text(json.dumps(job(), ensure_ascii=False, indent=None if name == "guide" else 1, default=str) + "\n", encoding="utf-8")
            status[name] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        except Exception as e:
            failed.append(name); print(f"{name}: {type(e).__name__}: {e}", file=sys.stderr)
    old = json.loads((DATA / "status.json").read_text()) if (DATA / "status.json").exists() else {}
    (DATA / "status.json").write_text(json.dumps({**old, **status}, indent=1) + "\n")
    print("ok:", ", ".join(status), "| failed:", ", ".join(failed) or "none")
    return 1 if len(failed) == len(jobs) else 0

if __name__ == "__main__": sys.exit(main())
