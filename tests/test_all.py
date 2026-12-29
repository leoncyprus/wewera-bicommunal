import json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "scraper"), str(R / "site")]
import build, run as collect
import pytest

def test_both_sides_equal():
    w = collect.load("sources.yaml")["weather"]["places"]
    assert sum(p["side"] == "north" for p in w) == sum(p["side"] == "south" for p in w)
    for p in collect.load("matching.yaml")["pairs"]:
        for s in ("north", "south"): assert p[s]["source_url"].startswith("https://") and p[s]["amount"][0] <= p[s]["amount"][1]

def test_nine_crossings_same_fields():
    b = collect.load("borders.yaml")["borders"]
    assert len(b) == 9 and len({tuple(sorted(x)) for x in b}) == 1

def test_thirteen_committees():
    c = [e for e in collect.load("bicommunal.yaml")["events"] if e["type"] == "technical_committee"]
    assert len(c) == 13 and len({e["committee"]["en"] for e in c}) == 13
def test_three_languages():
    for k, v in build.T.items(): assert len(v) == 3 and all(v), k

def test_report_parser():
    ids = {"k4"}; b = "### Crossing\n\nMetehan (k4)\n\n### Waiting time in minutes / dakika\n\n25\n\n### Consent\n\n- [x] OK"
    assert collect.parse_report({"body": b, "created_at": "2026-12-29T10:00:00Z"}, ids)["min"] == 25
    assert collect.parse_report({"body": b.replace("25", "999"), "created_at": "x"}, ids) is None
    assert collect.parse_report({"body": b.replace("[x]", "[ ]"), "created_at": "x"}, ids) is None
    assert collect.parse_report({"body": "hello", "created_at": "x"}, ids) is None

def test_failed_source_keeps_old_file(tmp_path, monkeypatch):
    monkeypatch.setattr(collect, "DATA", tmp_path); (tmp_path / "weather.json").write_text("[1]")
    def boom(*a, **k): raise OSError("down")
    monkeypatch.setattr(collect, "get", boom); collect.main()
    assert (tmp_path / "weather.json").read_text() == "[1]"

def test_search_never_invents():
    rows = [["n1", "ote", 35, 33, "Pet Otel", "", "", "gir", 1, 0], ["n2", "ote", 35, 33, "Otel", "", "", "gir", 0, 0]]
    js = "const {search}=require('./site/search.js');const r=%s;console.log(JSON.stringify([search(r,\"Girne'de evcil hayvan dostu otel\").map(x=>x[0]),search(r,'Limasol otel').length,search(r,'zzzz').length]))" % json.dumps(rows)
    assert json.loads(subprocess.check_output(["node", "-e", js], cwd=R)) == [["n1"], 0, 0]

def test_every_record_has_source_and_date():
    for f in json.loads((R / "data" / "status.json").read_text()):
        collect.check(f, json.loads((R / "data" / f"{f}.json").read_text(encoding="utf-8")))
    with pytest.raises(ValueError): collect.check("events", [{"d": "2027-01-01", "updated_at": "x"}])

def test_transport_covers_both_sides():
    r = collect.load("transport.yaml")["routes"]
    for mode in ("taxi", "bus"): assert {f["side"] for f in r if f["mode"] == mode} == {"north", "south"}

def test_wording():
    banned = ("üçlü iş birliği", "τριμερής συνεργασία", "trilateral cooperation")
    for l in ("tr", "en", "el"):
        t = (R / "site" / l / "index.html").read_text(encoding="utf-8").lower()
        assert not any(b in t for b in banned)

def test_weekly_shows_both_sides():
    import weekly
    n = lambda s, i: {"side": s, "published_at": f"2027-01-0{i}", "title": "Good news", "source_url": "https://example.com/a"}
    assert {x["side"] for x in weekly.pick_news([n("north", 1), n("north", 2), n("north", 3), n("south", 1)], 1)} == {"north", "south"}
    e = lambda s, d: {"side": s, "date": d, "end": None}
    got, few = weekly.pick_events([e("north", "2027-01-05"), e("north", "2027-01-06"), e("north", "2027-01-07"), e("south", "2027-01-20")], "2027-01-04", "2027-01-10")
    assert [x["side"] for x in got] == ["north", "north", "south"] and not few

def test_bookings_never_reach_git():
    assert "data/bookings.json" in (R / ".gitignore").read_text().split()
    assert not subprocess.run(["git", "ls-files", "data/bookings.json"], cwd=R, capture_output=True, text=True).stdout

def test_mcp_servers(monkeypatch):
    sys.path.insert(0, str(R / "mcp_servers")); import wewera_db as db, whatsapp as wa
    assert json.loads(db.query_borders("on_foot"))["count"] == 9 and json.loads(db.query_borders("by_car"))["count"] == 7
    assert json.loads(db.query_transport("taxi", "Larnaca", "Limassol"))["results"][0]["amount"] == [55, 65]
    assert json.loads(db.query_pet_friendly("Girne"))["count"] >= 5
    assert "do not guess" in db.query_transport("taxi", "Larnaca", "Karpaz")
    assert json.loads(db.query_events(type="technical_committee"))["count"] == 13
    monkeypatch.delenv("WHATSAPP_TOKEN", raising=False)
    assert wa.send("Ercan - Girne, 2 kişi").startswith("NOT SENT.")
    assert "wa.me/905488880737" in wa.send("Ercan - Girne, 2 kişi", customer_approved=True)

def test_skills():
    import yaml
    for n in ("booking", "route", "weekly", "translate"):
        head = (R / f".claude/skills/wewera-{n}/SKILL.md").read_text(encoding="utf-8").split("---")[1]
        d = yaml.safe_load(head); assert d["name"] == f"wewera-{n}" and d["description"]

def test_pet_friendly_regions():
    regions = collect.load("regions.yaml"); h = collect.load("pet-friendly.yaml")["hotels"]
    assert {x["region"] for x in h} <= set(regions) and {regions[x["region"]]["side"] for x in h} >= {"north", "south"}
