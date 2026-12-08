#!/usr/bin/env python3
"""
TransferSportal desk -- the DraftKings price on every locked NBA pick, and what a flat
1 unit on each one would have made.

It only reads the card. It never changes a pick.

  desk/DATE.json       price per pick, recorded before tip (write once per pick)
  desk/veto/DATE.json  the risk review for that day, written by the daily run:
                       {"date", "made_at": "YYYY-MM-DD HH:MM UTC",
                        "vetoes": [{"name", "stat", "reason"}]}
  desk/summary.json    graded totals, rebuilt on every run

    python desk.py
"""
import json, datetime as dt
from pathlib import Path

import nba
from odds import norm

HERE = Path(__file__).parent
PICKS, DESK, LINES = HERE / "nba_picks", HERE / "desk", HERE / "nba_lines.json"


def load(p, default=None):
    try:
        return json.loads(p.read_text())
    except Exception:
        return default


def when(s):
    s = str(s).replace(" UTC", "+00:00").replace("Z", "+00:00")
    return dt.datetime.fromisoformat(s)


def breakeven(price):
    return -price / (100 - price) if price < 0 else 100 / (price + 100)


def payout(price):
    return price / 100 if price > 0 else 100 / -price


def floor_rate(before):
    """Hit rate of graded floor picks on cards before this date."""
    res = [p.get("result") for f in PICKS.glob("*.json") if f.stem < before
           for p in (load(f, {}).get("picks") or []) if p.get("floor_mode")]
    w, l = res.count("win"), res.count("loss")
    return (w / (w + l) if w + l else None), w, l


def price_today(now):
    today = now.astimezone(nba.ET).date().isoformat()
    card, book = load(PICKS / f"{today}.json"), load(LINES, {})
    if not card or book.get("date") != today:
        print("desk: no card or no DraftKings lines for today")
        return
    out = DESK / f"{today}.json"
    day = load(out) or {"date": today, "book": book.get("book"), "picks": []}
    rate, w, l = floor_rate(today)
    done = {(x["pid"], x["stat"]) for x in day["picks"] if x["price"] is not None}
    added = 0
    for p in card.get("picks") or []:
        k = (p["pid"], p["stat"])
        if k in done or p.get("side") != "over" or (p.get("tip") and when(p["tip"]) <= now):
            continue
        entry = (book.get("lines", {}).get(norm(p["name"])) or {}).get(p["stat"]) or {}
        alts = dict(entry.get("alts") or {})
        if entry.get("over") is not None:
            alts.setdefault(f"{entry['line']:g}", entry["over"])
        price = alts.get(f"{p['line']:g}")
        row = {"pid": p["pid"], "name": p["name"], "stat": p["stat"], "line": p["line"],
               "price": price, "priced_at": now.strftime("%Y-%m-%d %H:%M UTC"),
               "break_even": round(breakeven(price), 3) if price is not None else None,
               "floor_record": f"{w}-{l}",
               "pays": bool(rate is not None and price is not None and breakeven(price) < rate),
               "main_line": entry.get("line")}
        if price is None:
            above = sorted((float(x), v) for x, v in alts.items() if float(x) > p["line"])
            row["next_rung"] = {"line": above[0][0], "price": above[0][1]} if above else None
        day["picks"] = [x for x in day["picks"] if (x["pid"], x["stat"]) != k] + [row]
        added += 1
    if added:
        DESK.mkdir(exist_ok=True)
        out.write_text(json.dumps(day, indent=1))
    print(f"desk: {added} picks priced for {today}")


def tally(rows):
    w = sum(r == "win" for r, _ in rows)
    l = sum(r == "loss" for r, _ in rows)
    units = sum(payout(p) if r == "win" else -1 for r, p in rows if p is not None and r in ("win", "loss"))
    return {"w": w, "l": l, "priced": sum(p is not None and r in ("win", "loss") for r, p in rows),
            "units": round(units, 2)}


def summarize():
    groups = {k: [] for k in ("all", "pays", "overpriced", "vetoed", "kept")}
    for f in sorted(PICKS.glob("*.json")):
        card = load(f, {})
        desk = load(DESK / f"{f.stem}.json", {})
        veto = load(DESK / "veto" / f"{f.stem}.json")
        priced = {(x["pid"], x["stat"]): x for x in desk.get("picks", [])}
        for p in card.get("picks") or []:
            if p.get("result") not in ("win", "loss"):
                continue
            x = priced.get((p["pid"], p["stat"]))
            row = (p["result"], x["price"] if x else None)
            if x and x["price"] is not None:
                groups["all"].append(row)
                groups["pays" if x["pays"] else "overpriced"].append(row)
            # a review only counts if it was written before the game started
            if veto and p.get("tip") and when(veto["made_at"]) < when(p["tip"]):
                hit = any(norm(v["name"]) == norm(p["name"]) and v["stat"] == p["stat"]
                          for v in veto.get("vetoes", []))
                groups["vetoed" if hit else "kept"].append(row)
    if DESK.exists():
        text = json.dumps({k: tally(v) for k, v in groups.items()}, indent=1)
        (DESK / "summary.json").write_text(text)
        print("desk:", json.dumps(json.loads(text)))


if __name__ == "__main__":
    price_today(dt.datetime.now(dt.timezone.utc))
    summarize()
