// ============ Shell: slide-out menu, home page, one content column ============
function SegBar({ items, v, set }) {
  return (
    <div className="seg">
      {items.map(([k, l]) => <button key={k} className={v === k ? 'on' : ''} onClick={() => set(k)}>{l}</button>)}
    </div>
  );
}
function LineCheck({ c }) {
  const [v, setV] = useState('');
  if (!c.log || c.log.length < 10) return null;
  const L = parseFloat(v);
  const ok = !isNaN(L);
  let out = null;
  if (ok) {
    const over = c.side === 'over';
    const hit = a => a.filter(x => (over ? x > L : x < L)).length;
    const l10 = c.log.slice(-10), l20 = c.log;
    const h10 = hit(l10), h20 = hit(l20);
    const sd = Math.max(c.sd10 || 1, 1);
    const z = (over ? c.proj - L : L - c.proj) / sd;
    const play = z >= 0.5 && h10 >= 7;
    const lean = !play && z >= 0.3 && h10 >= 6;
    out = (
      <div className="lcOut">
        <span className={'lcTag ' + (play ? 'p' : lean ? 'l' : 'x')}>{play ? 'Still a play' : lean ? 'Lean only' : 'Pass'}</span>
        <span>At {L}: {c.side} in {h10}/10 and {h20}/{l20.length}. Model {c.proj}, gap {z.toFixed(2)} swings.</span>
      </div>
    );
  }
  return (
    <div className="lcBox" onClick={e => e.stopPropagation()}>
      <label>Your book line</label>
      <input type="number" step="0.5" inputMode="decimal" placeholder={String(c.line)} value={v} onChange={e => setV(e.target.value)} />
      <span className="dk" style={{ margin: 0 }}>Type the FanDuel number for {c.stat}. It re-checks this pick at that line.</span>
      {out}
    </div>
  );
}
function DailyBoard({ DATA, meta, go }) {
  const D = DATA.daily || {};
  const nfl = D.nfl || {};
  const flags = nfl.flags || [];
  const P = DATA.nba_picks || {};
  const hist = (P.history || [])[0];
  const card = P.card;
  const top5 = (DATA.players || []).filter(p => p.prob != null && !p.out_reason).sort((a, b) => b.prob - a.prob).slice(0, 5);
  const day = D.date ? new Date(D.date + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' }) : '';
  const res = r => r === 'win' ? 'W' : r === 'loss' ? 'L' : r === 'void' ? 'V' : '...';
  const pct = v => Math.round(v * 100) + '%';
  return (
    <section className="view on">
      <h2 className="tsH">Daily board{day ? <span className="pill on">{day}</span> : null}</h2>
      <div className="dbGrid">
        <div className="dbCard">
          <h4>NFL injury watch</h4>
          {flags.length ? flags.map((f, i) => (
            <div className="dbRow" key={i}><b>{f.player}</b><span className="tag r">{f.status}</span><span className="dbNote">{f.team}{f.note ? ' · ' + f.note : ''}</span></div>
          )) : <div className="dbNote">No injury flags posted yet. This updates every morning.</div>}
          {nfl.notes ? <div className="dbNote" style={{ marginTop: 8 }}>{nfl.notes}</div> : null}
        </div>
        <div className="dbCard">
          <h4>Top 5 touchdown chances, {meta.predict_week}</h4>
          {top5.map((p, i) => (
            <div className="dbRow" key={p.name}><span className="dbNote">{i + 1}</span><b>{p.name}</b><span className="dbNote">{p.pos} · {p.team} vs {p.next_opp}</span><span className="dbPct">{pct(p.prob)}</span></div>
          ))}
        </div>
        <div className="dbCard">
          <h4>NBA today</h4>
          {card && card.picks && card.picks.length ? card.picks.map((c, i) => (
            <div className="dbRow" key={i}><b>{c.name}</b><span className="dbNote">{c.side} {c.line} {c.stat}</span><span className="dbNote">{c.team} vs {c.opp}</span></div>
          )) : <div className="dbNote">The Best 5 locks at 4 PM Eastern, after the injury check. Nothing yet, or nothing cleared the bar.</div>}
          <button className="dbLink" onClick={() => go('nba')}>Open NBA</button>
        </div>
        <div className="dbCard">
          <h4>NBA yesterday{hist ? ' · ' + hist.date : ''}</h4>
          {hist ? hist.picks.map((c, i) => (
            <div className="dbRow" key={i}><b>{c.name}</b><span className="dbNote">{c.side} {c.line} {c.stat}{c.actual != null ? ' · got ' + c.actual : ''}</span><span className={'dbRes ' + (c.result || '')}>{res(c.result)}</span></div>
          )) : <div className="dbNote">Nothing graded yet.</div>}
          {P.record ? <div className="dbNote" style={{ marginTop: 8 }}>All graded picks: {P.record.w}-{P.record.l}{P.record.v ? '-' + P.record.v : ''}. This mixes sportsbook lines and the model's own lines. The home page shows each one.</div> : null}
        </div>
      </div>
    </section>
  );
}
const SPORT_NAME = { nfl: 'NFL', nba: 'NBA', ncaa: 'NCAAB' };
// One entry per feature. nfl / nba / ncaa is the view that entry opens for that sport.
const NAV = [
  ['Models', [
    { label: 'NBA Best 5', nba: 'picks', blurb: 'Up to five overs a day, locked after the 4 PM Eastern injury check.' },
    { label: 'NFL daily board', nfl: 'today', blurb: 'Injury watch, top touchdown chances and the latest NBA results.' },
    { label: 'Anytime touchdown', nfl: 'board', blurb: "Each player's modeled chance to score this week." },
    { label: 'The Card', nfl: 'card', blurb: 'The locked weekly NFL picks and how they graded.' },
    { label: 'Best Bets', nfl: 'best', blurb: 'The highest ranked NFL model edges.' },
    { label: 'Game picks', nfl: 'preds', nba: 'gpred', blurb: 'Moneyline and spread projections.' },
    { label: 'College basketball', ncaa: 'ncaa', blurb: 'Projections for Top 25 games.' },
  ]],
  ['Tools', [
    { label: 'Player Research Center', nfl: 'research', nba: 'research', blurb: "Check a player's line against recent games and the matchup." },
    { label: 'Matchups', nfl: 'slides', nba: 'matchups', blurb: 'Projected scores and key player matchups.' },
    { label: 'Defense vs Position', nfl: 'dvp', nba: 'dvp', blurb: 'What each defense gives up by position.' },
    { label: 'NBA player list', nba: 'all', blurb: 'Projections for the top 100 players.' },
    { label: 'NFL stats', nfl: 'stats:matchups', subs: [['stats:matchups', 'Matchup table'], ['stats:games', 'Games'], ['stats:team', 'Teams'], ['stats:players', 'Players']], blurb: 'Matchup, game, team and player tables.' },
    { label: 'Parlay builder', nfl: 'tools:pairs', blurb: 'Put NFL player props together.' },
    { label: 'Cheatsheets', nfl: 'tools:sheets', blurb: 'NFL prop trends in one place.' },
    { label: 'Full board and prices', nfl: 'tools:full', blurb: 'Every player with the model next to the price.' },
    { label: 'Injuries and news', nfl: 'news', nba: 'news', subs: [['news', 'News'], ['inj', 'Injury list']], blurb: 'The latest player status flags.' },
    { label: 'Calculators', nfl: 'calc', blurb: 'Odds, expected value, no-vig, parlay and round robin.' },
  ]],
  ['Bankroll', [
    { label: 'Bet tracker', nfl: 'bank', blurb: 'Stake, odds and profit on logged bets.' },
    { label: 'My game picks', nfl: 'mine', blurb: 'Saved game picks next to the model.' },
    { label: 'NBA pick record', nba: 'record', blurb: 'Every graded NBA Best 5 pick.' },
  ]],
  ['Learn', [
    { label: 'How it works', nfl: 'learn', blurb: 'How picks are made, plus a betting glossary.' },
    { label: 'About the NFL model', nfl: 'about', blurb: 'Testing notes and the live record.' },
  ]],
];
// Pages that are the same in every sport carry no sport switch or sport label.
const ANY_SPORT = ['calc', 'bank', 'learn'];
const navSports = it => ['nfl', 'nba', 'ncaa'].filter(s => it[s]);
const SHELL_CSS = `
.tsBar{position:sticky;top:env(safe-area-inset-top,0px);z-index:20;display:flex;align-items:center;gap:12px;padding:10px 16px;background:rgba(10,14,20,.82);-webkit-backdrop-filter:blur(22px);backdrop-filter:blur(22px);border-bottom:1px solid var(--line)}
.tsBurger{appearance:none;width:44px;height:44px;flex:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;border:1px solid var(--line);border-radius:12px;background:var(--card);cursor:pointer}
.tsBurger i{display:block;width:20px;height:2px;border-radius:2px;background:var(--ink)}
.tsLogo{appearance:none;border:none;background:none;padding:0;display:flex;align-items:center;gap:10px;color:var(--ink);font:800 17px var(--ui);cursor:pointer}
.tsLogo img{width:30px;height:30px;border-radius:7px}
.tsCrumb{margin-left:auto;font-size:12px;color:var(--ink2);text-align:right;min-width:0}
.tsScrim{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,.6)}
.tsDrawer{position:fixed;top:0;bottom:0;left:0;z-index:41;width:min(320px,86vw);overflow-y:auto;background:#0b0f16;border-right:1px solid var(--line);padding:calc(env(safe-area-inset-top,0px) + 12px) 14px calc(env(safe-area-inset-bottom,0px) + 24px) max(14px,env(safe-area-inset-left,0px))}
.tsDrawer h6{margin:18px 8px 6px;font-size:11px;letter-spacing:1.4px;text-transform:uppercase;color:var(--ink2)}
.tsDrawer button{appearance:none;display:block;width:100%;text-align:left;border:none;background:none;color:var(--ink);font:500 15px var(--ui);padding:11px 10px;border-radius:10px;cursor:pointer}
.tsDrawer button:hover{background:var(--raise)}
.tsDrawer button.on{background:var(--posBg);color:var(--pos);font-weight:600}
.tsDrawer button.tsClose{width:auto;margin-left:auto;font-size:13px;color:var(--ink2);border:1px solid var(--line)}
.tsBar button:focus-visible,.tsDrawer button:focus-visible,.hm button:focus-visible{outline:2px solid var(--pos);outline-offset:2px}
body .tsFrame .bd{display:block}
.tsPageNav{display:flex;flex-wrap:wrap;gap:0 10px}
.tsLegal{margin-top:28px;padding-top:12px;border-top:1px solid var(--line2);font-size:11.5px;color:var(--ink3);line-height:1.6}
.hm{max-width:980px;margin:0 auto}
.hmHero{padding:26px 0 30px}
.hmHero h1{margin:0 0 14px;font-family:'Bebas Neue','Arial Narrow',sans-serif;font-weight:400;font-size:clamp(46px,9vw,78px);line-height:.98;color:#f6f1e7;text-wrap:balance}
.hmHero p{margin:0 0 20px;max-width:56ch;font-size:16px;line-height:1.6;color:var(--ink2)}
.hmCta{display:flex;flex-wrap:wrap;gap:10px}
.hmCta button{appearance:none;font:600 14px var(--ui);padding:12px 20px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.hmCta button.go{background:var(--pos);border-color:var(--pos);color:#04120b}
.hm h2{margin:30px 0 4px;font-size:21px}
.hm .lead{margin:0 0 12px;font-size:14px;line-height:1.6;color:var(--ink2);max-width:62ch}
.hmGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
.hmGrid button{appearance:none;display:flex;flex-direction:column;gap:5px;text-align:left;padding:14px 16px;border:1px solid var(--line);border-radius:14px;background:var(--card);color:var(--ink);cursor:pointer;font-family:var(--ui)}
.hmGrid button:hover{border-color:var(--posLine);background:var(--raise)}
.hmGrid b{font-size:15px}
.hmGrid span{font-size:13px;line-height:1.5;color:var(--ink2)}
.hmRec{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.hmRec div{padding:14px 16px;border:1px solid var(--line);border-radius:14px;background:var(--card)}
.hmRec b{display:block;font:500 28px var(--num);margin:6px 0 4px}
.hmRec span{font-size:12.5px;line-height:1.5;color:var(--ink2)}
`;
const wl = r => r && r.w + r.l ? { rec: r.w + '-' + r.l, pct: (r.w / (r.w + r.l) * 100).toFixed(1) + '%' } : null;
function HomePage({ DATA, meta, openItem, show }) {
  const R = (DATA.nba_picks || {}).record || {};
  const src = R.by_line_src || {};
  const book = wl(src.book), own = wl(src.model);
  const lr = meta.live_record && meta.live_record.totals;
  const intro = {
    Models: 'Picks and projections built from player and team stats.',
    Tools: 'Research a player or matchup yourself.',
    Bankroll: 'Track what was bet and how it turned out.',
    Learn: 'See how the numbers are made.',
  };
  return (
    <div className="hm">
      <div className="hmHero">
        <h1>Player projections you can check</h1>
        <p>TransferSportal puts NFL and NBA models, matchup research and bet tracking in one place. The main pick cards are graded, wins and losses both.</p>
        <div className="hmCta">
          <button className="go" onClick={() => show('nba', 'picks')}>See today's NBA Best 5</button>
          <button onClick={() => show('nfl', 'board')}>Open the touchdown board</button>
        </div>
      </div>
      {(book || own || (lr && lr.top12_of)) ? (<>
        <h2>The record so far</h2>
        <p className="lead">Sportsbook lines and model lines are counted separately, because they are different tests. At -110 odds, a bet has to win 52.4% of the time to break even.</p>
        <div className="hmRec">
          {book ? <div><span>NBA, sportsbook lines</span><b>{book.rec}</b><span>{book.pct} won. This is the test against a real market.</span></div> : null}
          {own ? <div><span>NBA, model's own lines</span><b>{own.rec}</b><span>{own.pct} won. The model set these numbers, so this does not show an edge over a sportsbook.</span></div> : null}
          {lr && lr.top12_of ? <div><span>NFL top 12 touchdown picks</span><b>{lr.top12}/{lr.top12_of}</b><span>Players who scored, graded week by week. This does not measure profit.</span></div> : null}
        </div>
      </>) : null}
      {NAV.map(([group, items]) => (
        <React.Fragment key={group}>
          <h2>{group}</h2>
          <p className="lead">{intro[group]}</p>
          <div className="hmGrid">
            {items.map(it => <button key={it.label} onClick={() => openItem(it)}><b>{it.label}</b><span>{it.blurb}</span></button>)}
          </div>
        </React.Fragment>
      ))}
    </div>
  );
}
function Shell({ DATA, meta, CURVE, CALP, CAL, CALPP, CALP2 }) {
  const [home, setHome] = useState(true);
  const [menu, setMenu] = useState(false);
  const [top, setTop] = useState('nfl');
  const [sec, setSec] = useState('today');
  const [stats, setStats] = useState('matchups');
  const [tools, setTools] = useState('sheets');
  const [nsec, setNsec] = useState('picks');
  const curKey = top === 'nfl' ? (sec === 'stats' ? 'stats:' + stats : sec === 'tools' ? 'tools:' + tools : sec) : top === 'ncaa' ? 'ncaa' : nsec;
  const ALL = NAV.reduce((a, g) => a.concat(g[1]), []);
  const item = home ? null : ALL.find(it => it[top] === curKey || (top === 'nfl' && it.subs && it.subs.some(x => x[0] === curKey)));
  const toTop = () => { try { window.scrollTo(0, 0); } catch (e) {} };
  const show = (sport, key) => {
    setHome(false); setMenu(false); setTop(sport);
    if (sport === 'nba') setNsec(key);
    if (sport === 'nfl') { const [a, b] = key.split(':'); setSec(a); if (a === 'stats') setStats(b); if (a === 'tools') setTools(b); }
    toTop();
  };
  const openItem = it => { const s = it[top] ? top : navSports(it)[0]; show(s, it[s]); };
  const goHome = () => { setHome(true); setMenu(false); toTop(); };
  useEffect(() => {
    const esc = e => { if (e.key === 'Escape') setMenu(false); };
    window.addEventListener('keydown', esc);
    return () => window.removeEventListener('keydown', esc);
  }, []);
  const subs = item && item.subs && top === 'nfl' ? item.subs : null;
  const sports = item ? navSports(item) : [];
  return (
    <>
      <style>{BOARD_CSS}</style>
      <style>{SHELL_CSS}</style>
      <div className="tsBar">
        <button className="tsBurger" aria-label="Open menu" aria-expanded={menu} onClick={() => setMenu(true)}><i /><i /><i /></button>
        <button className="tsLogo" onClick={goHome}><img src={LOGO} alt="" />TransferSportal</button>
        {item ? <div className="tsCrumb">{ANY_SPORT.indexOf(curKey) < 0 ? SPORT_NAME[top] + ' · ' : ''}{item.label}</div> : null}
      </div>
      {menu ? (<>
        <div className="tsScrim" onClick={() => setMenu(false)} />
        <nav className="tsDrawer" aria-label="Menu">
          <button className="tsClose" onClick={() => setMenu(false)}>Close</button>
          <button className={home ? 'on' : ''} onClick={goHome}>Home</button>
          {NAV.map(([group, items]) => (
            <React.Fragment key={group}>
              <h6>{group}</h6>
              {items.map(it => <button key={it.label} className={item === it ? 'on' : ''} onClick={() => openItem(it)}>{it.label}</button>)}
            </React.Fragment>
          ))}
        </nav>
      </>) : null}
      <div className="tsFrame">
        <div className="bd">
          <div className="mn">
            {home ? <HomePage DATA={DATA} meta={meta} openItem={openItem} show={show} /> : null}
            {sports.length > 1 || subs ? (
              <div className="tsPageNav">
                {sports.length > 1 ? <SegBar v={top} set={s => show(s, item[s])} items={sports.map(s => [s, SPORT_NAME[s]])} /> : null}
                {subs ? <SegBar v={curKey} set={k => show('nfl', k)} items={subs} /> : null}
              </div>
            ) : null}
            {!home && (<>
            {top === 'nfl' && sec === 'today' && <DailyBoard DATA={DATA} meta={meta} go={s => show(s, 'picks')} />}
            {top === 'nfl' && sec === 'board' && <BoardTab DATA={DATA} />}
            {top === 'nfl' && sec === 'card' && <CardTab DATA={DATA} />}
            {top === 'nfl' && sec === 'stats' && (<>
              {stats === 'games' && <GamesTab GAMES={DATA.games_model} DATA={DATA} />}
              {stats === 'matchups' && <MatchupsTab DATA={DATA} CALP={CALP} CAL={CAL} CALPP={CALPP} CALP2={CALP2} />}
              {stats === 'team' && <TeamStatsTab DATA={DATA} />}
              {stats === 'players' && <PlayerStatsTab DATA={DATA} />}
            </>)}
            {top === 'nfl' && sec === 'tools' && (<>
              {tools === 'sheets' && <CheatsheetsTab DATA={DATA} />}
              {tools === 'pairs' && <ParlayTab DATA={DATA} />}
              {tools === 'full' && (<>
                <CalibrationNote DATA={DATA} CURVE={CURVE} CALP={CALP} CAL={CAL} CALPP={CALPP} CALP2={CALP2} />
                <Alerts DATA={DATA} />
                <PredictionsTab DATA={DATA} CURVE={CURVE} CALP={CALP} CAL={CAL} CALPP={CALPP} CALP2={CALP2} />
              </>)}
            </>)}
            {top === 'nfl' && sec === 'best' && <NflBestBets DATA={DATA} />}
            {top === 'nfl' && sec === 'inj' && <InjuriesTab DATA={DATA} />}
            {top === 'nfl' && sec === 'about' && <Notes meta={meta} />}
            {top === 'nfl' && sec === 'preds' && <GamePreds sport="nfl" DATA={DATA} />}
            {top === 'nba' && <NbaTab DATA={DATA} view={nsec} noBar />}
            {(top === 'nfl' ? sec : top === 'nba' ? nsec : null) === 'calc' && <Calculators />}
            {(top === 'nfl' ? sec : top === 'nba' ? nsec : null) === 'learn' && <HowItWorks />}
            {top === 'ncaa' && <NcaaTab DATA={DATA} />}
            </>)}
            <div className="tsLegal">{String(meta.generated || '').replace(/^u/, 'U')}. Model estimates, not guarantees. If gambling stops being fun, call 1-800-GAMBLER.</div>
          </div>
        </div>
      </div>
    </>
  );
}
