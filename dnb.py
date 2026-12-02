"""DNB list: players we never bet, on any prop. Kept by hand in dnb_manual.json.
Each entry: {"name": "...", "team": "...", "note": "...", "added": "YYYY-MM-DD"}.
The site shows the list, and nba_picks.py keeps these players out of the Best 5."""
import json
from pathlib import Path

HERE = Path(__file__).parent


def load():
    try:
        return json.loads((HERE / "dnb_manual.json").read_text())
    except Exception:
        return []


def names():
    return {m["name"] for m in load() if m.get("name")}


def build(nba=None, daily=None):
    by = {p["name"]: p for p in ((nba or {}).get("players") or [])}
    rows = []
    for m in load():
        p = by.get(m.get("name")) or {}
        nx = p.get("next") or {}
        rows.append({"name": m.get("name"), "team": m.get("team") or p.get("team"), "note": m.get("note", ""),
                     "added": m.get("added"), "opp": nx.get("opp"), "tip": nx.get("date")})
    return {"players": rows}
