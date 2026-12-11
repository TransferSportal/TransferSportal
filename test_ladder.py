"""Self-test for the Ladder's leg pool (nba_picks.ladder_pool). Fake players and prices, no network, nothing shipped."""
import datetime as dt
import nba_picks as P

NOW = dt.datetime(2026, 12, 11, 14, 0, tzinfo=dt.timezone.utc)
TODAY = "2026-12-11"


def player(pid, name, pts, spread=3.0, avail=1.0, tip="2026-12-12T00:30:00Z"):
    log = [{"pts": v, "reb": 5, "ast": 4, "fg3": 2, "pra": v + 9} for v in pts]
    return {"id": pid, "name": name, "team": "AAA", "pos": "G", "grp": "G", "avail": avail, "min_l10": 32, "log20": log,
            "proj": {"pts": 27, "reb": 5, "fg3": 2, "pra": 36}, "windows": {"5": {}, "10": {}},
            "next": {"date": tip, "opp": "BBB", "home": True, "spread": spread, "fav": "AAA", "b2b": False}}


def run(players, lines, flagged=()):
    P.book_lines = lambda today: (lines, "DraftKings")
    P.flagged_names = lambda today: set(flagged)
    P.load_extras = lambda: ({}, None)
    n = {"players": players, "defense": {}}
    return P.ladder_pool(n, NOW, [], None)


good = [28, 30, 26, 31, 29, 27, 33, 28, 30, 26] * 2
lines = {"star one": {"pts": {"line": 24.5, "over": -130, "alts": {"19.5": -450, "24.5": -130, "29.5": 190, "39.5": 2000}}},
         "star two": {"pts": {"line": 24.5, "over": -130, "alts": {"24.5": -130}}}}
P.nba.et_date = lambda iso: TODAY

out = run([player("1", "Star One", good), player("2", "Star Two", good, spread=14)], lines)
names = {l["name"] for l in out["legs"]}
assert names == {"Star One"}, names                      # the blowout game is dropped
assert all(l["price"] is not None for l in out["legs"])  # every leg carries a real price
assert all(l["line"] % 1 == 0.5 for l in out["legs"])
assert not any(l["price"] > 250 or l["price"] < -450 for l in out["legs"])   # 29.5 at +190 fails the 60 percent bar; 39.5 is out of range
assert all(0.35 <= l["p"] <= 0.85 for l in out["legs"])
out = run([player("1", "Star One", good)], lines, flagged={"Star One"})
assert out["legs"] == [], "a flagged player has no legs"
out = run([player("1", "Star One", good)], {})
assert out["legs"] == [] and out["note"], "no prices means no legs and a note"
out = run([player("1", "Star One", good, tip="2026-12-11T13:00:00Z")], lines)
assert out["legs"] == [], "a game that already tipped has no legs"
print("ladder pool self-test ok")

# ---- the 4 PM gate and the daily freeze ----
import json, tempfile, pathlib
P.LADDER_DIR = pathlib.Path(tempfile.mkdtemp()) / "ladder_picks"
n = {"players": [player("1", "Star One", good)], "defense": {}}
early = dt.datetime(2026, 12, 11, 17, 0, tzinfo=dt.timezone.utc)    # 12:00 PM Eastern
late = dt.datetime(2026, 12, 11, 21, 30, tzinfo=dt.timezone.utc)    # 4:30 PM Eastern
P.book_lines = lambda today: (lines, "DraftKings")
P.flagged_names = lambda today: set()
P.load_extras = lambda: ({}, None)
o = P.ladder_today(n, early, [], None)
assert o["legs"] == [] and o["locked"] is False and "4 PM" in o["note"], o
assert not P.LADDER_DIR.exists(), "nothing is frozen before 4 PM"
o = P.ladder_today(n, late, [], None)
assert o["locked"] is True and o["legs"], o
frozen = (P.LADDER_DIR / "2026-12-11.json").read_text()
n2 = {"players": [], "defense": {}}                                   # later run sees different data
o2 = P.ladder_today(n2, late + dt.timedelta(hours=1), [], None)
assert json.loads(frozen) == o2, "a frozen Ladder is never rewritten"
P.LADDER_DIR = pathlib.Path(tempfile.mkdtemp()) / "ladder_picks"
P.book_lines = lambda today: ({}, "DraftKings")
o = P.ladder_today(n, late, [], None)
assert o["legs"] == [] and o["locked"] is False and not P.LADDER_DIR.exists(), "no prices: nothing frozen, a later run can fill it"
print("ladder gate self-test ok")
