"""Wewera data as MCP tools: query_events, query_transport, query_borders, query_pet_friendly. Read only."""
import json, os
from pathlib import Path
from typing import Literal
from mcp.server import MCPServer                 # mcp 2.x; the list_tools/call_tool decorators of 1.x no longer exist

DATA = Path(os.environ.get("DB_PATH") or Path(__file__).resolve().parent.parent / "data")
app = MCPServer("wewera-db")

def read(name): return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
def reply(rows): return json.dumps({"count": len(rows), "results": rows, **({} if rows else {"note": "Nothing in the records matches. Say so, do not guess."})}, ensure_ascii=False)

@app.tool()
def query_events(start: str = "", end: str = "", type: Literal["", "public", "bicommunal", "technical_committee"] = "") -> str:
    """Etkinlikleri tarih aralığına göre sorgula. start ve end: YYYY-MM-DD."""
    rows = [e for e in read("events") if (not type or e["type"] == type)]
    if start or end: rows = [e for e in rows if e["date"] and (not start or (e.get("end") or e["date"]) >= start) and (not end or e["date"] <= end)]
    return reply(rows)

@app.tool()
def query_transport(type: Literal["", "taxi", "bus", "car_hire"] = "", origin: str = "", destination: str = "") -> str:
    """Ulaşım fiyatı sorgula: taxi, bus ya da car_hire. origin ve destination İngilizce yer adıdır (Ercan, Larnaca, Kyrenia)."""
    d = read("transport")
    if type == "car_hire": return reply(d["car_hire"])
    same = lambda a, b: not b or a.casefold() == b.strip().casefold()
    fits = lambda r: (same(r["from"], origin) and same(r["to"], destination)) or (same(r["to"], origin) and same(r["from"], destination))
    return reply([r for r in d["routes"] if (not type or r["mode"] == type) and fits(r)])

@app.tool()
def query_borders(mode: Literal["", "on_foot", "by_car"] = "", status: Literal["open", "planned"] = "open") -> str:
    """Sınır kapılarını sorgula. Son 24 saatte doğrulanmış bekleme bildirimi varsa waiting alanında gelir."""
    d = read("borders")
    if status == "planned": return reply(d["planned"])
    wait = {r["id"]: r for r in sorted(d["reports"], key=lambda r: r["updated_at"])}
    return reply([{**b, "waiting": wait.get(b["id"])} for b in d["borders"] if not mode or b[mode]])

@app.tool()
def query_pet_friendly(region: str = "") -> str:
    """Evcil hayvan dostu otelleri bölgeye göre sorgula. region: Girne, Kyrenia, Κερύνεια ya da gir gibi."""
    q = region.strip().casefold()
    return reply([{**h, "region": r["name"]} for r in read("pet-friendly")["regions"] if not q or q == r["region"] or any(q in n.casefold() for n in r["name"].values()) for h in r["hotels"]])

if __name__ == "__main__": app.run()
