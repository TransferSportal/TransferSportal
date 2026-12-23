#!/usr/bin/env python3
"""Builds growth.json, the What's Working page: which posts reach people, and which posted picks pay.

Usage: python3 growth_score.py posts.json account.json
  posts.json    list of {caption, media_product_type, reach, views, shares, saved}
  account.json  {since, until, followers, posts, profile_visits, link_taps, signups, signup_sources}
Reads posted_picks.json beside it. Standard library only. Never guesses a missing number.
"""
import json, pathlib, sys
from datetime import datetime
from zoneinfo import ZoneInfo
HERE = pathlib.Path(__file__).parent
ORDER = ["Ladder", "Best 5", "Touchdown cards", "Results", "Cashed", "Weekly and cheat sheets", "Other"]


def kind(c):
    c = (c or "").strip()
    if "cheat sheet" in c.lower() or c.startswith("Weekly"):
        return "Weekly and cheat sheets"
    for p, k in (("Rung", "Ladder"), ("Day ", "Ladder"), ("Host", "Ladder"), ("Best", "Best 5"), ("Top 15", "Touchdown cards"),
                 ("Sunday TD", "Touchdown cards"), ("Thursday TD", "Touchdown cards"), ("NFL results", "Results"),
                 ("Results", "Results"), ("Cashed", "Cashed"), ("3 for 3 in the Cup", "Results")):
        if c.startswith(p):
            return k
    return "Other"


def group(rows):
    n = len(rows)
    known = [r["reach"] for r in rows if r.get("reach") is not None]
    views = [r["views"] for r in rows if r.get("views") is not None]
    return {"n": n, "reach": round(sum(known) / len(known)) if known else None,
            "views": round(sum(views) / len(views)) if views else None,
            "kept": sum((r.get("shares") or 0) + (r.get("saved") or 0) for r in rows)}


def money(best):
    done = [b for b in best if b[3] in ("hit", "miss")]
    out = {"w": sum(b[3] == "hit" for b in done), "l": sum(b[3] == "miss" for b in done)}
    pr = [b for b in done if b[2] is not None]
    pay = lambda o: 100 / -o if o < 0 else o / 100
    need = [1 / (1 + pay(b[2])) for b in pr]
    w = sum(b[3] == "hit" for b in pr)
    out["priced"] = {"w": w, "l": len(pr) - w, "units": round(sum(pay(b[2]) if b[3] == "hit" else -1 for b in pr), 2),
                     "need": round(sum(need) / len(need), 3) if need else None,
                     "rate": round(w / len(pr), 3) if pr else None}
    return out


def main(posts, account):
    led = json.loads((HERE / "posted_picks.json").read_text())
    by = {}
    for p in posts:
        by.setdefault(kind(p.get("caption")), []).append(p)
    types = [dict(name=k, **group(by[k])) for k in ORDER if k in by]
    types.sort(key=lambda t: -(t["reach"] or 0))
    fmt = [dict(name=n, **group([p for p in posts if (p.get("media_product_type") == "REELS") == r])) for n, r in (("Reels", True), ("Carousels", False))]
    lad = led["ladder"]
    return {"updated": datetime.now(ZoneInfo('America/New_York')).strftime("%Y-%m-%d"), "account": account, "types": types, "formats": fmt,
            "best": money(led["best"]),
            "ladder": {"attempts": max(x[0] for x in lad), "cashed": sum(x[2] == "cashed" for x in lad),
                       "missed": sum(x[2] == "missed" for x in lad), "best_run": max((x[1] for x in lad if x[2] == "cashed"), default=0)}}


if __name__ == "__main__":
    out = main(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])))
    (HERE / "growth.json").write_text(json.dumps(out, separators=(",", ":")))
    print(json.dumps(out, indent=1))
