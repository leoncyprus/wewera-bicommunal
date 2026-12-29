"""Builds the static site in Turkish, English and Greek from data/. No framework, no tracking."""
import json, shutil
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; SITE = ROOT / "site"; DATA = ROOT / "data"
BASE = "https://leoncyprus.github.io/wewera-bicommunal"
L = ("tr", "en", "el")
T = {
 "title": ("Kıbrıs, iki taraf yan yana", "Cyprus, both sides together", "Κύπρος, οι δύο πλευρές μαζί"),
 "lead": ("Hava, etkinlik, kapı ve fiyat bilgisi. Her sabah kendiliğinden yenilenir.", "Weather, events, crossings and prices. Refreshed by itself every morning.", "Καιρός, εκδηλώσεις, οδοφράγματα και τιμές. Ανανεώνεται μόνο του κάθε πρωί."),
 "north": ("Kuzey", "North", "Βόρεια"), "south": ("Güney", "South", "Νότια"), "both": ("Bütün ada", "Whole island", "Όλο το νησί"),
 "ask": ("Ne arıyorsunuz?", "What are you looking for?", "Τι ψάχνετε;"), "askph": ("Girne'de evcil hayvan dostu otel", "Pet friendly hotel in Nicosia", "Ταβέρνα στη Λεμεσό"),
 "go": ("Ara", "Search", "Αναζήτηση"), "none": ("Kayıtlarda buna uyan yer yok. Bilmediğimiz bir şeyi uydurmayız.", "Nothing in the records matches. We do not make things up.", "Δεν υπάρχει κάτι στα στοιχεία μας. Δεν επινοούμε απαντήσεις."),
 "weather": ("Hava", "Weather", "Καιρός"), "rain": ("yağmur", "rain", "βροχή"),
 "events": ("Yaklaşan etkinlikler", "Coming events", "Προσεχείς εκδηλώσεις"), "source": ("Kaynak", "Source", "Πηγή"),
 "cross": ("Geçiş kapıları", "Crossing points", "Οδοφράγματα"), "norep": ("Son 24 saatte doğrulanmış bildirim yok", "No verified report in the last 24 hours", "Καμία επιβεβαιωμένη αναφορά στο 24ωρο"),
 "min": ("dakika", "minutes", "λεπτά"), "report": ("Bekleme süresi bildirin", "Report a waiting time", "Αναφέρετε χρόνο αναμονής"),
 "prices": ("Fiyatlar yan yana", "Prices side by side", "Τιμές δίπλα δίπλα"), "checked": ("Elle kontrol", "Checked by hand", "Έλεγχος"), "approx": ("yaklaşık", "about", "περίπου"),
 "book": ("Wewera'ya WhatsApp'tan sorun", "Ask Wewera on WhatsApp", "Ρωτήστε τη Wewera στο WhatsApp"), "booknote": ("Mesajı siz gönderirsiniz. Onayınız olmadan rezervasyon yapılmaz.", "You send the message yourself. Nothing is booked without your approval.", "Το μήνυμα το στέλνετε εσείς. Καμία κράτηση χωρίς την έγκρισή σας."),
 "foot": ("Açık kaynak, MIT lisansı. Hava: Open-Meteo. Kur: Avrupa Merkez Bankası. Yerler: © OpenStreetMap katkıcıları.", "Open source, MIT licence. Weather: Open-Meteo. Rates: European Central Bank. Places: © OpenStreetMap contributors.", "Ανοικτός κώδικας, άδεια MIT. Καιρός: Open-Meteo. Ισοτιμίες: ΕΚΤ. Μέρη: © συνεισφέροντες OpenStreetMap."),
}
def read(n, d):
    f = DATA / f"{n}.json"; return json.loads(f.read_text(encoding="utf-8")) if f.exists() else d
def day(s): return ".".join(reversed(s[:10].split("-")))

def money(side, rate, i):
    a, b = side["amount"]; cur = side["currency"]; other = "EUR" if cur == "TRY" else "TRY"
    sign = {"TRY": "TL", "EUR": "€"}
    rng = lambda x, y, c: (f"{x:,.0f}" if round(x) == round(y) else f"{x:,.0f}–{y:,.0f}").replace(",", "." if i != 1 else ",") + " " + sign[c]
    conv = "" if not rate else f" <small>({T['approx'][i]} " + rng(*((a / rate, b / rate) if cur == "TRY" else (round(a * rate, -1), round(b * rate, -1))), other) + ")</small>"
    return rng(a, b, cur) + conv

def page(i):
    l = L[i]; t = lambda k: e(T[k][i]); alt = "".join(f'<link rel="alternate" hreflang="{x}" href="{BASE}/{x}/">' for x in L) + f'<link rel="alternate" hreflang="x-default" href="{BASE}/en/">'
    order = ("north", "south") if l == "tr" else ("south", "north") if l == "el" else ("north", "south")
    W = read("weather", []); w = "".join(f'<section><h3>{t(s)}</h3>' + "".join(f'<p><b>{e(p["name"][l])}</b> {p["days"][0]["max"]}° / {p["days"][0]["min"]}°, {t("rain")} %{p["days"][0]["rain"]}</p>' for p in W if p["side"] == s) + "</section>" for s in order)
    side = {"n": "north", "s": "south", "b": "both"}
    ev = "".join(f'<li><b>{day(x["d"])}</b> {e(x["t"][i])}<br><small>{t(side[x["side"]])}' + (f', {e(x["yer"][i])}' if x.get("yer") else "") + (f' · <a href="{e(x["src"])}">{t("source")}</a>' if x.get("src", "").startswith("https://") else "") + "</small></li>" for x in read("events", []))
    C = read("crossings", {"places": [], "reports": []}); last = {r["id"]: r for r in sorted(C["reports"], key=lambda r: r["at"])}
    cr = "".join(f'<li><b>{e(c[l])}</b><br><small>' + (f'{last[c["id"]]["min"]} {t("min")}, {last[c["id"]]["at"][11:16]} UTC' if c["id"] in last else t("norep")) + "</small></li>" for c in C["places"])
    P = read("prices", {"pairs": [], "missing": [], "checked": ""}); rate = read("rates", {}).get("rates", {}).get("TRY")
    pr = "".join(f'<article><h3>{e(p["name"][l])}</h3>' + "".join(f'<p><b>{t(s)}:</b> {money(p[s], rate, i)} <a href="{e(p[s]["source"])}">{t("source")}</a></p>' for s in order) + f'<p><small>{e(p["note"][l])}</small></p></article>' for p in P["pairs"]) + "".join(f'<p><small>{e(m[l])}</small></p>' for m in P["missing"])
    J = {k: T[k][i] for k in ("none", "north", "south")}
    return f'''<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t("title")} | Wewera</title><meta name="description" content="{t("lead")}"><link rel="canonical" href="{BASE}/{l}/">{alt}<link rel="stylesheet" href="../style.css"></head><body>
<header><a href="https://wewera.com/{l}/"><b>Wewera</b></a><nav>{"".join(f'<a href="../{x}/"' + (' aria-current="page"' if x == l else "") + f' lang="{x}">{x.upper()}</a>' for x in L)}</nav></header>
<main><h1>{t("title")}</h1><p class="lead">{t("lead")}</p>
<form id="f" role="search"><label for="q">{t("ask")}</label><div><input id="q" placeholder="{t("askph")}" autocomplete="off"><button>{t("go")}</button></div></form><div id="r" aria-live="polite"></div>
<p><a class="wa" href="https://wa.me/905488880737">{t("book")}</a><br><small>{t("booknote")}</small></p>
<h2>{t("weather")}</h2><div class="two">{w}</div><h2>{t("events")}</h2><ul class="two">{ev}</ul>
<h2>{t("cross")}</h2><ul class="two">{cr}</ul><p><a href="https://github.com/leoncyprus/wewera-bicommunal/issues/new?template=crossing.yml">{t("report")}</a></p>
<h2>{t("prices")}</h2><div class="two">{pr}</div><p><small>{t("checked")}: {day(P["checked"])}</small></p></main>
<footer><p>{t("foot")}</p></footer><script>window.W={json.dumps({**J, "l": l}, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script><script src="../search.js"></script></body></html>'''

def main():
    for i, l in enumerate(L):
        (SITE / l).mkdir(parents=True, exist_ok=True); (SITE / l / "index.html").write_text(page(i), encoding="utf-8")
    (SITE / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Wewera</title><link rel="canonical" href="{BASE}/en/"><script>var n=(navigator.language||"").slice(0,2);location.replace((["tr","el"].includes(n)?n:"en")+"/")</script><p><a href="tr/">Türkçe</a> <a href="en/">English</a> <a href="el/">Ελληνικά</a></p>', encoding="utf-8")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{BASE}/{l}/</loc></url>" for l in L) + "</urlset>")
    if (DATA / "guide.json").exists(): shutil.copy(DATA / "guide.json", SITE / "guide.json")
    print("site built")

if __name__ == "__main__": main()
