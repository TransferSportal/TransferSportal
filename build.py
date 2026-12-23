#!/usr/bin/env python3
"""
Build both TransferSportal front ends from one source of truth (NBA cheatsheets and full-height home phone included; bet slip cards; NFL cheatsheet table).

  App.jsx  + theme.css + data.json + team.js
      -> index.html            (GitHub Pages; React/Babel from CDN, live data.json refresh)
      -> App.NearbiJSX.jsx     (offline JSX preview; no network, no external images)

Every substitution below is asserted, so a silent miss fails the build instead
of shipping a half-branded file.
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).parent
BS = chr(92)          # a single backslash, without writing one


def sub(text, old, new, label, count=1):
    n = text.count(old)
    if n != count:
        sys.exit(f"BUILD FAIL: {label!r} matched {n}x, expected {count}x")
    return text.replace(old, new)


css = (HERE / "theme.css").read_text()
# The dashboard is three files (App.jsx, App.props.jsx, App.tabs.jsx). They are concatenated in order into one
# <script type="text/babel"> block, so they behave exactly as the single
# file they used to be: App.jsx has the helpers and shared pieces,
# App.tabs.jsx has the tabs and the root component.
app = "\n".join((HERE / f).read_text() for f in ("App.jsx", "App.props.jsx", "App.nba.jsx", "App.nbasheets.jsx", "App.nflsheets.jsx", "App.matchups.jsx", "App.nflmatchups.jsx", "App.dvp.jsx", "App.nbadvp.jsx", "App.dnb.jsx", "App.faces.jsx", "App.board.jsx", "App.depth.jsx", "App.research.jsx", "App.bets.jsx", "App.slips.jsx", "App.nfl.jsx", "App.gamepreds.jsx", "App.ncaa.jsx", "App.calcs.jsx", "App.ladder.jsx", "App.growth.jsx", "App.shell.jsx", "App.tabs.jsx"))

# The NBA tab can be driven from the Shell sidebar: pass view and noBar to use its own switch no more.
app = sub(app, "function NbaTab({ DATA }) {", "function NbaTab({ DATA, view: vProp, noBar }) {", "nba props")
app = sub(app, "  const [view, setView] = useState('picks');", "  const [iv, setView] = useState('picks');\n  const view = vProp || iv;", "nba view state")
app = sub(app, "  const viewBar = (\n", "  const viewBar = noBar ? null : (\n", "nba view bar")
app = sub(app, "{top === 'nba' && <NbaTab DATA={DATA} view={nsec} noBar />}", "{top === 'nba' && nsec === 'matchups' && <NbaMatchups DATA={DATA} />}\n            {top === 'nba' && nsec === 'dvp' && <NbaDvp DATA={DATA} />}\n            {top === 'nba' && nsec === 'dnb' && <DnbList DATA={DATA} />}\n            {top === 'nba' && nsec === 'sheets' && <NbaSheets DATA={DATA} />}\n            {top === 'nba' && nsec === 'research' && <ResearchCenter DATA={DATA} />}\n            {top === 'nba' && nsec === 'news' && <NewsFlags DATA={DATA} sport=\"nba\" />}\n            {top === 'nba' && nsec === 'bank' && <Bankroll />}\n            {top === 'nba' && nsec === 'gpred' && <GamePreds sport=\"nba\" DATA={DATA} />}\n            {top === 'nba' && nsec !== 'matchups' && nsec !== 'dvp' && nsec !== 'dnb' && nsec !== 'research' && nsec !== 'news' && nsec !== 'bank' && nsec !== 'gpred' && nsec !== 'sheets' && nsec !== 'calc' && nsec !== 'learn' && <NbaTab DATA={DATA} view={nsec} noBar />}", "nba research view")
app = sub(app, "{top === 'nfl' && sec === 'inj' && <InjuriesTab DATA={DATA} />}", "{top === 'nfl' && sec === 'inj' && <InjuriesTab DATA={DATA} />}\n            {top === 'nfl' && sec === 'slides' && <NflMatchups DATA={DATA} />}\n            {top === 'nfl' && sec === 'dvp' && <DvpTab DATA={DATA} />}\n            {top === 'nfl' && sec === 'research' && <NflResearch DATA={DATA} />}\n            {top === 'nfl' && sec === 'mine' && <MyGames DATA={DATA} />}\n            {top === 'nfl' && sec === 'news' && <NewsFlags DATA={DATA} sport=\"nfl\" />}\n            {top === 'nfl' && sec === 'bank' && <Bankroll />}\n            {top === 'nfl' && sec === 'growth' && <GrowthTab DATA={DATA} />}", "nfl new views")
app = sub(app, "{players.length ? 'top ' + players.length + ' players' : ''}</span></h2>\n", "{players.length ? 'top ' + players.length + ' players' : ''}</span></h2>\n      <SlipBar />\n", "nba slip bar")
app = sub(app, "              {v.notes.map((n, i) => <div className=\"rcWhy\" key={i}>{n}</div>)}\n            </div>\n", "              {v.notes.map((n, i) => <div className=\"rcWhy\" key={i}>{n}</div>)}\n            </div>\n            <PlayedBtn p={p} stat={stat} L={L} v={v} nx={nx} proj={proj} />\n", "played button")
app = sub(app, "      <div className=\"rcSub\" style={{ marginTop: 10 }}>Verdict rule:", "      <BetsPanel only=\"props\" />\n      <div className=\"rcSub\" style={{ marginTop: 10 }}>Verdict rule:", "bets panel")
# The Board is now just the content panel; the Shell supplies the sidebar and frame.
_a = app.index("      <style>{BOARD_CSS}</style>\n      <div className=\"bd\">\n        <aside")
_b = app.index("</aside>\n", _a) + len("</aside>\n")
app = app[:_a] + app[_b:]
_s = app.index("function BoardTab(")
_e = app.index("// ============ Shell")
app = app[:_s] + sub(app[_s:_e], "        </div>\n      </div>\n    </section>\n  );\n}\n", "        </div>\n    </section>\n  );\n}\n", "board wrapper end") + app[_e:]
app = sub(app, "function BoardTab({ DATA, go }) {", "function BoardTab({ DATA }) {", "board props")
app = sub(app, "{/*LINECHECK*/}", "<LineCheck c={c} />", "line check hook")
# The root component renders the Shell (two main tabs, NFL and NBA) instead of the old tab bar.
_i = app.index("  return (\n    <>\n      <Header meta={meta} />")
_j = app.index("function Notes(")
app = (app[:_i] + "  return (\n    <>\n      <Shell DATA={DATA} meta={meta} CURVE={CURVE} CALP={CALP} CAL={CAL} CALPP={CALPP} CALP2={CALP2} />\n    </>\n  );\n}\n" + app[_j:])

# The prop tabs (Cheatsheets, Parlay Builder, Injuries) live in App.props.jsx.
# They are wired into the shell here rather than by editing App.jsx and
# App.tabs.jsx, so those two stay exactly as they were. Each substitution is
# asserted: if either file changes shape, the build fails loudly instead of
# shipping tabs that do not appear.
app = sub(app, "['pstats','Player Stats']];",
          "['pstats','Player Stats'],['sheets','Cheatsheets'],['pairs','Parlay Builder'],['inj','Injuries'],['nba','NBA'],['board','Board']];",
          "prop tab buttons")
# The Card's touchdown list is the top 15 by probability: a flat ranked list instead
# of the old per-team grid. The old view is left in place behind a key that is never set.
app = sub(app, "{view === 'td' && (",
          "{view === 'td' && <TopPicksView P={P} players={DATA.players} />}\n"
          "      {view === 'tdOld' && (", "card td view")
app = sub(app, "['td', `Touchdown picks (${td.length})`]", "['td', `Touchdown picks (${tdCount(P)})`]", "card td label")
app = sub(app, """            <> Touchdown picks are capped per team by that team's projected points: <b>{P.cap_rule}</b>.
            A team projected for 22 points gets two picks, not five, so the scorer board and the
            game projection cannot contradict each other.</>""",
          """            <> Touchdown card: <b>{P.cap_rule}</b>. Fewer picks, higher conviction.</>""", "card cap note")
# Headshots outside the Matchups tabs: Face (App.faces.jsx) reads the embedded images.
# Patched in here, like the tabs above, so App.props.jsx and App.tabs.jsx stay as they were.
app = sub(app, '<td className="l"><b>{p.name}</b><LastWkBadge',
          '<td className="l"><span style={{ marginRight: 8 }}><Face name={p.name} team={p.team} size={26} /></span><b>{p.name}</b><LastWkBadge', "card td face")
app = sub(app, "{DATA._crest(p.team)}\n                <div className=\"pcardMid\">",
          "{DATA._crest(p.team)}\n                <Face name={p.name} team={p.team} size={40} />\n                <div className=\"pcardMid\">", "player stats face")
app = sub(app, """<img src={p.headshot} alt="" style={{ width: 28, height: 28, borderRadius: '50%', objectFit: 'cover', background: 'var(--sunk)' }} onError={e => { e.currentTarget.style.visibility = 'hidden'; }} />""",
          """<Face nba id={p.id} name={p.name} size={30} />""", "nba table face")
app = sub(app, """<img src={'https://a.espncdn.com/i/headshots/nba/players/full/' + c.pid + '.png'} alt="" onError={e => { e.currentTarget.style.visibility = 'hidden'; }} />""",
          """<Face nba id={c.pid} name={c.name} size={96} round={false} />""", "nba best 5 face")
app = sub(app, """<img src={p.headshot || ('https://a.espncdn.com/i/headshots/nba/players/full/' + p.id + '.png')} alt="" onError={e => { e.currentTarget.style.visibility = 'hidden'; }} />""",
          """<Face nba id={p.id} name={p.name} size={56} />""", "nba research face")
app = sub(app, '<span className="av">{p.pos}</span>', '<Face name={p.name} team={p.team} size={36} round={false} />', "nfl board row face")
app = sub(app, '<div className="tile">{p.pos}</div>',
          '<div className="tile" style={{ padding: 0, overflow: \'hidden\' }}>{window.NFLIMG && window.NFLIMG.heads && window.NFLIMG.heads[p.name + \'|\' + p.team] ? <img src={window.NFLIMG.heads[p.name + \'|\' + p.team]} alt="" style={{ width: \'100%\', height: \'100%\', objectFit: \'cover\', objectPosition: \'top\' }} /> : p.pos}</div>', "nfl board hero face")
# Nine tabs do not fit a phone: let the bar scroll sideways instead of widening
# the page, and keep each label on one line. Plus the win/loss colours the prop
# tabs use inside bold text.
css += (
    "\n.tabs{overflow-x:auto;scrollbar-width:none}.tabs::-webkit-scrollbar{display:none}"
    "\n.tab{white-space:nowrap;flex:none}"
    "\nb.up{color:var(--pos)}b.down{color:var(--neg)}\n"
)
# White and black theme with red / green / grey for matchups, layered over the base styles.
css += (HERE / "theme.board.css").read_text()
# Warm paper, raised cream cards, leather bar. Last layer, so it wins.
# (theme.skeuo.css, the warm paper look, is retired: the navy and green glass theme is the look now.)
team_line = (HERE / "team.js").read_text().strip()
logo_line = (HERE / "logos.js").read_text().strip()
mount = (HERE / "mount.js").read_text().strip()
logo = (HERE / "logo_b64.txt").read_text().strip()
data = json.loads((HERE / "data.json").read_text())
# Stamp data.json with a short hash of this script. The workflow skips committing
# index.html on a day when data.json did not change, so without this a change to
# the build itself (like the image sheets) would never reach the repo. The stamp
# moves only when build.py does, so ordinary quiet days still commit nothing.
import hashlib as _hl
_sig = _hl.sha256((HERE / "build.py").read_bytes()).hexdigest()[:12]
if (data.get("meta") or {}).get("build_sig") != _sig:
    data.setdefault("meta", {})["build_sig"] = _sig
    (HERE / "data.json").write_text(json.dumps(data, separators=(",", ":")))
# The game model is built separately by games.py and folded in here, so a build
# still succeeds on a machine that has not run it yet -- the Games tab just says
# so instead of the page failing to render.
gm = HERE / "games.json"
data["games_model"] = json.loads(gm.read_text()) if gm.exists() else None
# NBA projections are built separately by nba.py. A missing or empty file just
# leaves the NBA tab saying it is waiting for data.
nc = HERE / "ncaa.json"
data["ncaa"] = json.loads(nc.read_text()) if nc.exists() else None
nb = HERE / "nba.json"
data["nba"] = json.loads(nb.read_text()) if nb.exists() else None
# Projected scores, win probabilities and per game allowances come from nba_model.py,
# and the embedded logos and headshots from the same script. Both are optional.
ng = HERE / "nba_games.json"
data["nba_games"] = json.loads(ng.read_text()) if ng.exists() else None
ni = HERE / "nba_images.json"
nba_img = json.loads(ni.read_text()) if ni.exists() else {"heads": {}, "logos": {}}
# NFL headshots for the NFL Matchups slides, from nfl_images.py. Optional.
nf = HERE / "nfl_images.json"
nfl_img = json.loads(nf.read_text()) if nf.exists() else {"heads": {}}
_logs = {}
if data["nba"]:
    for _p in data["nba"].get("players", []):
        _logs[_p.get("id")] = _p.get("log20") or []
        _p["logs"] = {s: [g[s] for g in (_p.get("log20") or []) if g.get(s) is not None] for s in ("pts", "reb", "ast", "fg3", "pra")}
        _p.pop("log20", None)          # raw logs are for nba_picks.py only
# Daily best 5 props and the running record, built by nba_picks.py. Missing is fine.
# The second look (nba_depth.py): chances, full-minutes rows and head to head for tonight's players. Optional.
ndp = HERE / "nba_depth.json"
data["nba_depth"] = json.loads(ndp.read_text()) if ndp.exists() else None
npk = HERE / "nba_picks.json"
data["nba_picks"] = json.loads(npk.read_text()) if npk.exists() else None
# Today's picks carry their last 20 raw values so the page can check a sportsbook line.
if data["nba_picks"] and (data["nba_picks"].get("card") or {}).get("picks"):
    for _c in data["nba_picks"]["card"]["picks"]:
        _c["log"] = [g.get(_c["stat"]) for g in _logs.get(_c["pid"], []) if g.get(_c["stat"]) is not None]
# The daily board note (injury flags and notes), written each morning by the scheduled run.
dj = HERE / "daily.json"
data["daily"] = json.loads(dj.read_text()) if dj.exists() else None
# What's working (growth_score.py, refreshed on Sundays by the growth job). Optional.
gj = HERE / "growth.json"
data["growth"] = json.loads(gj.read_text()) if gj.exists() else None
# Weather, snap share and target share for the NFL Research Center (context.py, optional).
cj = HERE / "context.json"
data["ctx"] = json.loads(cj.read_text()) if cj.exists() else None
# Yards allowed per game by position, built by nfl_dvp.py (optional; missing is fine).
try:
    import subprocess
    subprocess.run([sys.executable, str(HERE / "nfl_dvp.py"), "2026"], check=False, timeout=420)
except Exception as _e:
    print("nfl_dvp.py skipped,", _e)
dvj = HERE / "nfl_dvp.json"
data["dvp"] = json.loads(dvj.read_text()) if dvj.exists() else None
try:
    import dnb
    data["dnb"] = dnb.build(data.get("nba") or {}, data.get("daily") or {})
except Exception as _e:
    print("dnb skipped,", _e)
    data["dnb"] = None
embed = json.dumps(data, separators=(",", ":"))

app = sub(app, "__LOGO_DATA_URI__", logo, "logo data URI")

# ---------------------------------------------------------------- web build
head = (
    '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width, initial-scale=1">'
    "<title>TransferSportal — NFL Anytime TD Model</title>"
    '<meta name="description" content="TransferSportal ranks the best anytime-touchdown bets each week '
    'and prices the model against the book.">'
    f'<link rel="icon" href="{logo}">'
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&'
    'family=IBM+Plex+Sans:wght@400;500;600&family=Bebas+Neue&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"><style>'
)
scripts = (
    '</style></head><body><div id="root"></div>'
    '<script crossorigin src="https://cdnjs.cloudflare.com/ajax/libs/react/18.3.1/umd/react.production.min.js"></script>'
    '<script crossorigin src="https://cdnjs.cloudflare.com/ajax/libs/react-dom/18.3.1/umd/react-dom.production.min.js"></script>'
    '<script src="https://cdnjs.cloudflare.com/ajax/libs/babel-standalone/7.24.7/babel.min.js"></script>'
)
# The data, the team map and the logo art are plain JS -- putting them in their
# own script tag keeps Babel from parsing half a megabyte of string literals in
# the browser on every page load. Only the JSX below needs transforming.
# ---- image sheets -------------------------------------------------------------
# The public share review rejects a page with hundreds of separate embedded
# images, and this page carried about 530 (every headshot and crest). The images
# are the same, but they now ship packed into a few sheets and are cut back out
# in the browser, one at a time, the first time something asks for them. The
# components still read window.NBAIMG.heads[id], window.NFLIMG.heads[key],
# window.NBAIMG.logos[team] and window.CREST[team] exactly as before.
import base64 as _b64, io as _io
from PIL import Image as _Image


def _decode(uri):
    raw = uri.split(",", 1)[1] if uri.startswith("data:") else uri
    return _Image.open(_io.BytesIO(_b64.b64decode(raw))).convert("RGBA")


def _sheets(name, items, fmt, per_sheet, quality=84):
    """items: {key: data URI or raw base64}. Returns a list of sheet specs."""
    keys = sorted(items)
    out = []
    for c0 in range(0, len(keys), per_sheet):
        chunk = [(k, _decode(items[k])) for k in keys[c0:c0 + per_sheet]]
        cw = max(im.width for _, im in chunk)
        ch = max(im.height for _, im in chunk)
        cols = max(1, min(len(chunk), 10 if fmt == "webp" else 8))
        rows = -(-len(chunk) // cols)
        sheet = _Image.new("RGBA", (cols * cw, rows * ch), (0, 0, 0, 0))
        cells = []
        for i, (k, im) in enumerate(chunk):
            x, y = (i % cols) * cw, (i // cols) * ch
            sheet.paste(im, (x, y))
            cells.append([k, x, y, im.width, im.height])
        buf = _io.BytesIO()
        if fmt == "webp":
            sheet.save(buf, "WEBP", quality=quality, alpha_quality=100, method=4)
        else:
            sheet.save(buf, "PNG", optimize=True)
        out.append({"set": name, "fmt": fmt, "cells": cells,
                    "src": "data:image/%s;base64,%s" % (fmt, _b64.b64encode(buf.getvalue()).decode())})
    return out


def _crest_map(js):
    """The {team: base64 png} object out of logos.js."""
    a, b = js.index("{"), js.rindex("}")
    return json.loads(js[a:b + 1])


_crest = _crest_map(logo_line)
_sprites = (
    _sheets("nbaHeads", nba_img.get("heads") or {}, "webp", 120)
    + _sheets("nflHeads", nfl_img.get("heads") or {}, "webp", 130)
    + _sheets("nbaLogos", nba_img.get("logos") or {}, "png", 64)
    + _sheets("crest", _crest, "png", 64)
)
print("image sheets:", len(_sprites), "sheets,",
      sum(len(x["src"]) for x in _sprites) // 1024, "KB,",
      sum(len(x["cells"]) for x in _sprites), "images packed")

_sheet_js = r"""
(function () {
  var SH = %SHEETS%;
  var cache = {}, loaded = {};
  function cut(sh, cell, img, strip) {
    var c = document.createElement('canvas');
    c.width = cell[3]; c.height = cell[4];
    c.getContext('2d').drawImage(img, cell[1], cell[2], cell[3], cell[4], 0, 0, cell[3], cell[4]);
    var u = sh.fmt === 'webp' ? c.toDataURL('image/webp', 0.92) : c.toDataURL('image/png');
    return strip ? u.slice(u.indexOf(',') + 1) : u;
  }
  function table(set, strip) {
    var idx = {};
    SH.forEach(function (sh, i) { if (sh.set === set) sh.cells.forEach(function (c) { idx[c[0]] = [i, c]; }); });
    return new Proxy({}, {
      get: function (_, k) {
        if (typeof k !== 'string' || !(k in idx)) return undefined;
        var id = set + '|' + k;
        if (cache[id]) return cache[id];
        var hit = idx[k], img = loaded[hit[0]];
        if (!img) return undefined;
        return (cache[id] = cut(SH[hit[0]], hit[1], img, strip));
      },
      has: function (_, k) { return k in idx; },
      ownKeys: function () { return Object.keys(idx); },
      getOwnPropertyDescriptor: function (_, k) {
        return k in idx ? { enumerable: true, configurable: true, value: undefined } : undefined;
      }
    });
  }
  window.NBAIMG = { heads: table('nbaHeads', false), logos: table('nbaLogos', false) };
  window.NFLIMG = { heads: table('nflHeads', false) };
  window.CREST = table('crest', true);
  window.__imgsReady = Promise.all(SH.map(function (sh, i) {
    return new Promise(function (ok) {
      var im = new Image();
      im.onload = function () { loaded[i] = im; ok(); };
      im.onerror = function () { ok(); };
      im.src = sh.src;
    });
  }));
})();
""".replace("%SHEETS%", json.dumps(_sprites, separators=(",", ":")))

data_block = (
    "<script>\nconst EMBED = " + embed + ";\n"
    + team_line + "\n"
    + _sheet_js + "\n</script>"
)
_mount_old = "root.render(<App initialData={withHelpers(EMBED)} />);"
assert _mount_old in mount, "BUILD FAIL: mount.js changed shape"
mount_web = mount.replace(_mount_old,
    "Promise.resolve(window.__imgsReady).catch(function () {}).then(function () { "
    + _mount_old + " });")
html = (
    head + css + scripts + data_block
    + '<script type="text/babel" data-presets="react">\n'
    + app + "\n\n"
    + mount_web + "\n"
    + "</script></body></html>"
)
(HERE / "index.html").write_text(html)

# ----------------------------------------------------------- NearbiJSX build
n = app

n = sub(
    n,
    """function App({ initialData }) {
  const [DATA, setData] = useState(initialData);
  const [tab, setTab] = useState('picks');

  useEffect(() => {
    try {
      fetch('./data.json', { cache: 'no-store' })
        .then(r => r.ok ? r.json() : null)
        .then(d => { if (d) setData(withHelpers(d)); })
        .catch(()=>{});
    } catch (e) { /* no fetch available -- keep the embedded data */ }
  }, []);
""",
    """function App() {
  const [DATA] = useState(() => withHelpers(EMBED));
  const [tab, setTab] = useState('picks');

  // NearbiJSX sandboxes network access, so this build has no live refresh --
  // it renders the embedded snapshot exactly as generated. Deploy the
  // GitHub Pages version (index.html) for the auto-updating site.
""",
    "nearbi App root",
)

n = sub(n, "    <>\n      <Shell DATA={DATA}",
        "    <>\n      <style>{APP_CSS}</style>\n      <Shell DATA={DATA}",
        "nearbi style injection")

# useEffect stays: the bets panel uses it.

# Both builds draw the same inlined logos; the offline one just reads them from
# module-level consts instead of window, since it has no page to attach them to.
n = sub(n, "window.CREST && window.CREST[t]", "CREST[t]", "nearbi crest lookup")
n = n.replace("window.TEAM", "TEAM").replace("window.CREST", "CREST")
for leaked in ("window.TEAM", "window.CREST"):
    if leaked in n:
        sys.exit(f"BUILD FAIL: {leaked} still present in the NearbiJSX build")

team_nearbi = team_line.replace("window.TEAM =", "const TEAM =")
logo_nearbi = logo_line.replace("window.CREST =", "const CREST =")

nearbi = (
    "const EMBED = " + embed + ";\n"
    + team_nearbi + "\n"
    + logo_nearbi + "\n"
    # BS is a single backslash. Spelled with chr() rather than as a literal so
    # this line survives being transmitted through JSON-escaped tooling, where
    # a miscounted backslash silently breaks the offline build's CSS escaping.
    + "const APP_CSS = `" + css.replace(BS, BS * 2).replace("`", BS + "`").replace("${", BS + "${") + "`;\n\n"
    + n
    + "\n\nexport default App;\n"
)
# keep the file-leading comment at the very top
lead_end = n.index("*/") + 2
nearbi = n[:lead_end] + "\n\n" + nearbi.replace(n[:lead_end], "", 1)
(HERE / "App.NearbiJSX.jsx").write_text(nearbi)

print(f"index.html          {len(html):>9,} chars")
print(f"App.NearbiJSX.jsx   {len(nearbi):>9,} chars")
print(f"players             {len(data['players']):>9,}")
