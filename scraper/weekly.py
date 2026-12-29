"""Writes "This week in Cyprus" in three languages: 3 headlines, 3 events, 1 weather tip. Mondays only, or with --force."""
import json, re, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = {
 "tr": dict(h="Bu hafta Kıbrıs", news="Haberler", ev="Etkinlikler", wx="Hava ipucu", orig="Başlıklar gazetenin kendi dilindedir.", few="Bu hafta için kaynağı doğrulanmış başka etkinlik bulamadık, sıradakileri ekledik.",
   side=dict(north="Kuzey", south="Güney", both="Bütün ada"), kind=dict(public="Etkinlik", bicommunal="İki toplumlu", technical_committee="Teknik Komite"),
   rain="{p} tarafına şemsiyeyle gidin: {d} günü yağmur ihtimali %{r}.", hot="{p} {d} günü {t} dereceyi bulacak. Öğle saatlerini gölgede geçirin.", cold="Geceler serin, {p} {t} dereceye iniyor. Yanınıza ceket alın.", fine="Yağmur görünmüyor. {p} {d} günü {t} derece, yürüyüş için güzel."),
 "en": dict(h="This week in Cyprus", news="News", ev="Events", wx="Weather tip", orig="Headlines are in each newspaper's own language.", few="We found no other confirmed event this week, so we added the next ones.",
   side=dict(north="North", south="South", both="Whole island"), kind=dict(public="Event", bicommunal="Bicommunal", technical_committee="Technical Committee"),
   rain="Take an umbrella to {p}: {r}% chance of rain on {d}.", hot="{p} reaches {t} degrees on {d}. Keep to the shade around noon.", cold="Nights are cool, down to {t} degrees in {p}. Bring a jacket.", fine="No rain in sight. {p} has {t} degrees on {d}, good for a walk."),
 "el": dict(h="Αυτή την εβδομάδα στην Κύπρο", news="Ειδήσεις", ev="Εκδηλώσεις", wx="Συμβουλή για τον καιρό", orig="Οι τίτλοι είναι στη γλώσσα κάθε εφημερίδας.", few="Δεν βρήκαμε άλλη επιβεβαιωμένη εκδήλωση αυτή την εβδομάδα, γι' αυτό προσθέσαμε τις επόμενες.",
   side=dict(north="Βόρεια", south="Νότια", both="Όλο το νησί"), kind=dict(public="Εκδήλωση", bicommunal="Δικοινοτική", technical_committee="Τεχνική Επιτροπή"),
   rain="Πάρτε ομπρέλα ({p}): {r}% πιθανότητα βροχής στις {d}.", hot="{p}: {t} βαθμοί στις {d}. Το μεσημέρι μείνετε στη σκιά.", cold="Οι νύχτες είναι δροσερές ({p}: {t} βαθμοί). Πάρτε ένα μπουφάν.", fine="Δεν φαίνεται βροχή. {p}: {t} βαθμοί στις {d}, ό,τι πρέπει για περίπατο."),
}
dmy = lambda s: ".".join(reversed(s[:10].split("-")))
md = lambda s: s.replace("[", "(").replace("]", ")").replace("<", "‹").replace("|", "/")

# No deaths, crime or quarrels in a friendly weekly note. Headlines that are a quotation are somebody's claim, not news.
SKIP = re.compile(r"^[\"'“‘«]|öldü|ölüm|ölen|ceset|cinayet|yaralı|tutukl|suçla|kaza|dava|mahkeme|dead|death|dies|died|killed|murder|post-mortem|arrest|remand|crash|jail|court|rape|abuse|νεκρ|θάνατ|δολοφον|σύλληψ|συνελήφθ|τροχαί|δικαστ", re.I)

def pick_news(news, week):
    by = {s: sorted((n for n in news if n["side"] == s and not SKIP.search(n["title"]) and not re.search(r"/(world|dunya|international|kosmos|sports?|spor)/", n["source_url"])), key=lambda n: n["published_at"], reverse=True) for s in ("north", "south")}
    order = ["north", "south", "north" if week % 2 else "south"]             # the third headline changes side every week
    return [by[s].pop(0) for s in order if by[s]]

def pick_events(events, start, end):
    ev = sorted((e for e in events if e.get("date") and (e.get("end") or e["date"]) >= start), key=lambda e: e["date"])
    week = [e for e in ev if e["date"] <= end]
    three = week[:3] if len(week) >= 3 else ev[:3]
    if len({e["side"] for e in three}) == 1 and three[0]["side"] != "both":  # show both sides when there is something to show
        other = next((e for e in ev if e["side"] != three[0]["side"]), None)
        if other: three = sorted(three[:2] + [other], key=lambda e: e["date"])
    return three, len(week) < 3

def tip(weather, l):
    d = [(p, x) for p in weather for x in p["days"]]; t = T[l]; name = lambda p: p["name"][l]
    p, x = max(d, key=lambda a: a[1]["rain"] or 0)
    if (x["rain"] or 0) >= 50: return t["rain"].format(p=name(p), d=dmy(x["d"]), r=x["rain"])
    p, x = max(d, key=lambda a: a[1]["max"])
    if x["max"] >= 32: return t["hot"].format(p=name(p), d=dmy(x["d"]), t=x["max"])
    q, y = min(d, key=lambda a: a[1]["min"])
    if y["min"] <= 6: return t["cold"].format(p=name(q), t=y["min"])
    return t["fine"].format(p=name(p), d=dmy(x["d"]), t=x["max"])

def write(day):
    start = day - timedelta(days=day.weekday()); end = start + timedelta(days=6)
    read = lambda n: json.loads((ROOT / "data" / f"{n}.json").read_text(encoding="utf-8"))
    news = pick_news(read("news"), start.isocalendar()[1]); ev, few = pick_events(read("events"), day.isoformat(), end.isoformat()); wx = read("weather")
    for l, t in T.items():
        o = [f"# {t['h']}", f"{dmy(start.isoformat())} – {dmy(end.isoformat())}", f"## {t['news']}"]
        o += ["\n".join(f"- [{md(n['title'])}]({n['source_url']}) ({n['source']}, {t['side'][n['side']]})" for n in news), f"_{t['orig']}_", f"## {t['ev']}"]
        o += ["\n".join(f"- **{dmy(e['date'])}** {md(e['title'][l])}" + (f", {e['place'][l]}" if e.get("place") else "") + f" ({t['kind'][e['type']]}, {t['side'][e['side']]}) [↗]({e['source_url']})" for e in ev)]
        if few: o.append(f"_{t['few']}_")
        o += [f"## {t['wx']}", tip(wx, l)]
        f = ROOT / "site" / l / "weekly.md"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text("\n\n".join(o) + "\n", encoding="utf-8")

if __name__ == "__main__":
    day = datetime.now(timezone(timedelta(hours=2))).date()
    if day.weekday() == 0 or "--force" in sys.argv or not (ROOT / "site/tr/weekly.md").exists(): write(day); print("weekly written")
    else: print("not Monday, weekly unchanged")
