import json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "scraper"))
import build, collect

def test_both_sides_equal():
    w = collect.load("sources.yaml")["weather"]["places"]
    assert sum(p["side"] == "north" for p in w) == sum(p["side"] == "south" for p in w)
    for p in collect.load("matching.yaml")["pairs"]:
        for s in ("north", "south"): assert p[s]["source"].startswith("https://") and p[s]["amount"][0] <= p[s]["amount"][1]

def test_nine_crossings(): assert len(collect.load("sources.yaml")["crossings"]) == 9
def test_three_languages():
    for k, v in build.T.items(): assert len(v) == 3 and all(v), k

def test_report_parser():
    ids = {"k4"}; b = "### Crossing\n\nMetehan (k4)\n\n### Waiting time in minutes / dakika\n\n25"
    assert collect.parse_report({"body": b, "created_at": "2026-12-29T10:00:00Z"}, ids)["min"] == 25
    assert collect.parse_report({"body": b.replace("25", "999"), "created_at": "x"}, ids) is None
    assert collect.parse_report({"body": "hello", "created_at": "x"}, ids) is None

def test_failed_source_keeps_old_file(tmp_path, monkeypatch):
    monkeypatch.setattr(collect, "DATA", tmp_path); (tmp_path / "weather.json").write_text("[1]")
    def boom(*a, **k): raise OSError("down")
    monkeypatch.setattr(collect, "get", boom); collect.main()
    assert (tmp_path / "weather.json").read_text() == "[1]"

def test_search_never_invents():
    rows = [["a", "ote", 35, 33, "Pet Otel", "", "", "", "", "", "", "", "gir", "i"], ["b", "ote", 35, 33, "Otel", "", "", "", "", "", "", "", "gir"]]
    js = "const {search}=require('./site/search.js');const r=%s;console.log(JSON.stringify([search(r,\"Girne'de evcil hayvan dostu otel\").map(x=>x[0]),search(r,'Limasol otel').length,search(r,'zzzz').length]))" % json.dumps(rows)
    assert json.loads(subprocess.check_output(["node", "-e", js], cwd=R)) == [["a"], 0, 0]
