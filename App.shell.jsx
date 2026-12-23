// ============ Shell: top navigation, home page, one content column ============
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
    { label: 'DNB List', nba: 'dnb', blurb: 'Props we are leaving alone, and why.' },
    { label: 'NBA player list', nba: 'all', blurb: 'Projections for the top 100 players.' },
    { label: 'NFL stats', nfl: 'stats:matchups', subs: [['stats:matchups', 'Matchup table'], ['stats:games', 'Games'], ['stats:team', 'Teams'], ['stats:players', 'Players']], blurb: 'Matchup, game, team and player tables.' },
    { label: 'Parlay builder', nfl: 'tools:pairs', blurb: 'Put NFL player props together.' },
    { label: 'Cheatsheets', nfl: 'tools:sheets', nba: 'sheets', blurb: 'Prop trends and alt lines in one place.' },
    { label: 'Full board and prices', nfl: 'tools:full', blurb: 'Every player with the model next to the price.' },
    { label: 'Injuries and news', nfl: 'news', nba: 'news', subs: [['news', 'News'], ['inj', 'Injury list']], blurb: 'The latest player status flags.' },
    { label: 'The Ladder', nfl: 'ladder', blurb: 'The model builds a parlay that doubles the stake, up to 5 legs, rung by rung.' },
    { label: 'Calculators', nfl: 'calc', blurb: 'Odds, expected value, no-vig, parlay and round robin.' },
  ]],
  ['Bankroll', [
    { label: 'Bet tracker', nfl: 'bank', blurb: 'Stake, odds and profit on logged bets.' },
    { label: "What's working", nfl: 'growth', blurb: 'Which posts reach people and which posted picks pay.' },
    { label: 'My game picks', nfl: 'mine', blurb: 'Saved game picks next to the model.' },
    { label: 'NBA pick record', nba: 'record', blurb: 'Every graded NBA Best 5 pick.' },
  ]],
  ['Learn', [
    { label: 'How it works', nfl: 'learn', blurb: 'How picks are made, plus a betting glossary.' },
    { label: 'About the NFL model', nfl: 'about', blurb: 'Testing notes and the live record.' },
  ]],
];
// Pages that are the same in every sport carry no sport switch or sport label.
const ANY_SPORT = ['calc', 'bank', 'learn', 'ladder', 'growth'];
const navSports = it => ['nfl', 'nba', 'ncaa'].filter(s => it[s]);
const SHELL_CSS = `
.tsBar{position:sticky;top:env(safe-area-inset-top,0px);z-index:30;background:#161719;border-bottom:1px solid var(--line)}
.tsBarIn{max-width:1320px;margin:0 auto;display:flex;align-items:center;gap:28px;min-height:68px;padding:0 max(20px,env(safe-area-inset-right,0px)) 0 max(20px,env(safe-area-inset-left,0px))}
.tsLogo{appearance:none;border:none;background:none;padding:0;display:flex;align-items:center;gap:10px;color:var(--ink);font:700 21px var(--ui);letter-spacing:-.3px;cursor:pointer;flex:none}
.tsLogo img{width:34px;height:34px;border-radius:8px}
.tsNav{display:flex;flex-wrap:wrap;align-items:center;gap:2px;min-width:0}
.tsNav button{appearance:none;display:flex;align-items:center;gap:6px;border:none;background:none;color:#b4b8c0;font:500 15px var(--ui);padding:10px 12px;border-radius:8px;cursor:pointer;white-space:nowrap}
.tsNav button:hover,.tsNav button[aria-expanded="true"]{color:#fff;background:#222427}
.tsNav button.on{color:var(--pos)}
.tsCaret{width:6px;height:6px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:rotate(45deg) translate(-1px,-1px)}
.tsStamp{margin-left:auto;flex:none;font:500 12.5px var(--ui);color:var(--ink2);border:1px solid var(--line);border-radius:8px;padding:7px 11px;white-space:nowrap}
.tsScrim{position:fixed;inset:0;z-index:25}
.tsDrop{position:absolute;top:calc(100% + 6px);z-index:31;width:340px;max-height:min(70vh,560px);overflow-y:auto;background:#1b1c1f;border:1px solid #33363b;border-radius:12px;padding:6px;box-shadow:0 18px 50px rgba(0,0,0,.6)}
.tsDrop button{appearance:none;display:block;width:100%;text-align:left;border:none;background:none;color:var(--ink);padding:10px 12px;border-radius:8px;cursor:pointer;font-family:var(--ui)}
.tsDrop button:hover{background:#26282c}
.tsDrop button.on b{color:var(--pos)}
.tsDrop b{display:block;font-size:14.5px;font-weight:600}
.tsDrop span{display:block;margin-top:2px;font-size:12.5px;line-height:1.4;color:var(--ink2)}
.tsBar button:focus-visible,.hm button:focus-visible{outline:2px solid var(--pos);outline-offset:2px}
body .tsFrame{max-width:1320px;margin:0 auto;padding:0 20px 40px}
body .tsFrame .bd{display:block;background:none;border:none;border-radius:0;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none;overflow:visible}
body .tsFrame .bd > .mn{padding:22px 0 0}
.tsPageHead{margin:0 0 10px;font-size:13px;color:var(--ink2)}
.tsPageNav{display:flex;flex-wrap:wrap;gap:0 10px}
.tsLegal{margin-top:32px;padding-top:14px;border-top:1px solid var(--line);font-size:11.5px;color:var(--ink3);line-height:1.6}
.hmHero{position:relative;display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,.65fr);gap:40px;align-items:center;margin:-22px calc(50% - 50vw) 0;padding:56px max(20px,calc(50vw - 640px)) 64px;border-bottom:1px solid var(--line);
 background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px),radial-gradient(700px 420px at 62% 42%,rgba(46,230,168,.07),transparent 70%);background-size:96px 96px,96px 96px,100% 100%}
.hmCopy{min-width:0;padding-left:clamp(0px,3vw,40px)}
.hmHero h1{margin:0 0 28px;font:800 clamp(40px,5.1vw,76px)/1.08 var(--ui);letter-spacing:-.035em;color:#fff}
.hmHero h1 em{font-style:normal;color:var(--pos)}
.hmHero h1 span{display:block}
.hmHero p{margin:0 0 24px;max-width:50ch;font-size:19px;line-height:1.7;color:#a7acb5}
.hmHero p.hmTags{font-size:18px;color:#c3c7ce;margin-bottom:36px}
.hmCta button{appearance:none;font:600 17px var(--ui);padding:16px 30px;border-radius:8px;border:1px solid transparent;background:var(--pos);color:#06150f;cursor:pointer}
.hmCta button:hover{background:#55efbb}
.hmPhone{justify-self:center;width:100%;max-width:390px;min-width:0;padding:9px;border-radius:52px;background:#050506;border:2px solid #4a4e57;box-shadow:0 30px 80px rgba(0,0,0,.65)}
.hmScreen{border-radius:42px;overflow:hidden;background:#141517}
/* Real phone proportions (9 by 19.5): the screen fills the frame and the spare height is shared out. */
.hmPhone{display:flex;flex-direction:column;aspect-ratio:9/19.5}
.hmPhone .hmScreen{flex:1;display:flex;flex-direction:column}
.hmPhone .hmTag{padding-top:18px}
.hmPhone .hmWho{padding-top:16px;padding-bottom:20px}
.hmPhone .hmSec{margin-top:auto;padding-top:14px}
.hmPhone .hmCells div{padding-top:15px;padding-bottom:15px}
.hmPhone .hmCells b{font-size:18px}
.hmPhone .hmFoot{margin-top:auto;padding-bottom:28px}
.hmIsland{width:110px;height:28px;border-radius:20px;background:#000;margin:10px auto 6px}
.hmTag{padding:8px 18px 0;font-size:11.5px;font-weight:600;color:var(--gold)}
.hmWho{display:flex;align-items:center;gap:12px;padding:10px 18px 14px;border-bottom:1px solid #2a2c30}
.hmWho .ring{flex:none;border:2px solid var(--pos);border-radius:50%;padding:2px;display:flex}
.hmWho .txt{min-width:0;flex:1}
.hmWho b{display:block;font-size:16.5px;color:#fff}
.hmWho small{display:block;font-size:11.5px;color:#9aa0a9;margin-top:2px}
.hmWho strong{display:block;font-size:12.5px;color:#e8eaed;margin-top:3px}
.hmRes{flex:none;text-align:right;font:700 15px var(--ui);color:var(--ink2)}
.hmRes small{font-weight:500}
.hmRes.win{color:var(--pos)}.hmRes.loss{color:var(--neg)}
.hmSec{padding:12px 18px 0}
.hmSec h6{margin:0 0 6px;font-size:12px;font-weight:600;color:#b4b8c0}
.hmCells{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;border:1px solid #2d3035;border-radius:8px;overflow:hidden}
.hmCells div{padding:8px 4px;text-align:center;border-left:1px solid #2d3035;min-width:0}
.hmCells div:first-child{border-left:none}
.hmCells span{display:block;font-size:10.5px;color:#9aa0a9}
.hmCells b{display:block;margin-top:3px;font-size:15px;color:#fff;font-variant-numeric:tabular-nums}
.hmCells small{display:block;font-size:10px;color:#c6cad0}
.hmCells div.hot{background:#1f7a58}.hmCells div.warm{background:#245c47}
.hmCells div.hot span,.hmCells div.hot small,.hmCells div.warm span,.hmCells div.warm small{color:#e4f7ee}
.hmHero p.hmNote{margin:0;font-size:11.5px;line-height:1.5;color:#9aa0a9}
.hmFoot{display:flex;align-items:center;gap:8px;margin-top:14px;padding:12px 18px 20px;border-top:1px solid #2a2c30;font-size:12.5px;font-weight:600;color:#e8eaed}
.hmFoot img{width:22px;height:22px;border-radius:5px}
.hmFoot button{appearance:none;margin-left:auto;border:1px solid #3a3e44;background:#1f2124;color:#fff;font:600 12px var(--ui);border-radius:8px;padding:7px 12px;cursor:pointer}
.hmBody{max-width:1100px;margin:0 auto}
.hm h2{margin:44px 0 6px;font-size:26px;letter-spacing:-.4px;color:#fff}
.hm .lead{margin:0 0 14px;font-size:14.5px;line-height:1.6;color:var(--ink2);max-width:64ch}
.hmGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
.hmGrid button{appearance:none;display:flex;flex-direction:column;gap:6px;text-align:left;padding:16px 18px;border:1px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink);cursor:pointer;font-family:var(--ui)}
.hmGrid button:hover{border-color:var(--posLine);background:var(--raise)}
.hmGrid b{font-size:15.5px}
.hmGrid span{font-size:13px;line-height:1.5;color:var(--ink2)}
.hmRec{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}
.hmRec div{padding:16px 18px;border:1px solid var(--line);border-radius:12px;background:var(--card)}
.hmRec b{display:block;font:700 32px var(--ui);margin:6px 0 4px;font-variant-numeric:tabular-nums}
.hmRec span{font-size:12.5px;line-height:1.5;color:var(--ink2)}
@media(max-width:1180px){.tsStamp{display:none}}
@media(max-width:980px){
 .tsBarIn{flex-direction:column;align-items:flex-start;gap:2px;padding-top:10px;padding-bottom:6px}
 .tsBar{position:relative;top:0}
 .tsNav{margin-left:-8px}
 .tsNav button{font-size:13.5px;padding:8px}
 .tsDrop{left:12px!important;right:12px;width:auto}
 .hmHero{grid-template-columns:minmax(0,1fr);gap:36px;padding-top:36px;padding-bottom:40px;padding-left:max(20px,env(safe-area-inset-left,0px));padding-right:max(20px,env(safe-area-inset-right,0px))}
 .hmCopy{padding-left:0}
 .hmHero h1{font-size:clamp(36px,10.4vw,72px)}
 .hmHero p{font-size:16.5px}
 .hmHero p.hmTags{font-size:15px;margin-bottom:26px}
}
@media(max-width:480px){body .tsFrame{padding-left:12px;padding-right:12px}}
`;
const wl = r => r && r.w + r.l ? { rec: r.w + '-' + r.l, pct: (r.w / (r.w + r.l) * 100).toFixed(1) + '%' } : null;
const CALC_NAMES = ['Odds and break-even', 'Expected value', 'No-vig fair odds', 'Parlay', 'Round robin'];
const STAT_WORD = { pts: 'Points', reb: 'Rebounds', ast: 'Assists', fg3: 'Threes', pra: 'Pts + reb + ast' };
const dayText = d => { const x = new Date(d + 'T12:00:00Z'); return isNaN(x) ? d : x.toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' }); };
// The phone on the home page always shows the first pick on the newest card, win or lose.
function HeroPhone({ DATA, show }) {
  const P = DATA.nba_picks || {};
  const live = P.card && P.card.picks && P.card.picks.length ? P.card : null;
  const last = (P.history || [])[0];
  const card = live || (last && last.picks && last.picks.length ? last : null);
  if (!card) return null;
  const c = card.picks[0];
  const when = new Date(c.tip);
  const tip = isNaN(when) ? '' : when.toLocaleString('en-US', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZone: 'America/New_York' }) + ' ET';
  const rate = (v, n) => v == null || !n ? null : { pct: Math.round(v * 100) + '%', frac: Math.round(v * n) + '/' + n, cls: v >= .8 ? 'hot' : v >= .6 ? 'warm' : '' };
  const trend = [['Last 10', rate(c.hit10, Math.min(10, c.n20 || 10))], ['Last ' + (c.n20 || 20), rate(c.hit20, c.n20)]].filter(x => x[1]);
  const num = v => v == null ? 'n/a' : v;
  const gap = c.matchup == null ? null : Math.round((c.matchup - 1) * 100);
  const need = c.floor != null && c.line_src === 'model' ? c.floor + '+' : c.line;
  const res = live ? null : c.result;
  const tally = !live ? card.picks.reduce((a, x) => { if (x.result === 'win') a.w++; if (x.result === 'loss') a.l++; return a; }, { w: 0, l: 0 }) : null;
  return (
    <div className="hmPhone">
      <div className="hmScreen">
        <div className="hmIsland" />
        <div className="hmTag">{live ? "Today's first pick" : 'Last card, ' + dayText(card.date) + ': first pick. That card went ' + tally.w + '-' + tally.l + '.'}</div>
        <div className="hmWho">
          <span className="ring"><Face nba id={c.pid} name={c.name} size={46} /></span>
          <div className="txt">
            <b>{c.name}</b>
            <small>{c.home ? c.opp + ' at ' + c.team : c.team + ' at ' + c.opp}{tip ? ' · ' + tip : ''}</small>
            <strong>{STAT_WORD[c.stat] || c.stat} · {c.side === 'under' ? 'Under ' : 'Over '}{c.line}</strong>
          </div>
          {res ? <div className={'hmRes ' + res}>{res === 'win' ? 'Won' : res === 'loss' ? 'Lost' : 'Void'}{c.actual != null ? <small> · got {c.actual}</small> : null}</div> : null}
        </div>
        <div className="hmSec"><div className="hmCells">
          <div><span>{c.line_src === 'model' ? 'Model floor' : 'Book line'}</span><b>{need}</b></div>
          <div><span>Projection</span><b>{num(c.proj)}</b></div>
          <div><span>Opp. allows</span><b>{gap == null ? 'n/a' : (gap > 0 ? '+' : '') + gap + '%'}</b></div>
        </div></div>
        <div className="hmSec"><h6>Hit rate before the game</h6><div className="hmCells">
          {trend.map(([l, r]) => <div key={l} className={r.cls}><span>{l}</span><b>{r.pct}</b><small>{r.frac}</small></div>)}
        </div></div>
        <div className="hmSec"><h6>Averages before the game</h6><div className="hmCells">
          <div><span>Last 5</span><b>{num(c.l5)}</b></div>
          <div><span>Last 10</span><b>{num(c.l10)}</b></div>
          <div><span>Season</span><b>{num(c.avg)}</b></div>
        </div></div>
        <div className="hmSec"><h6>Sportsbook price</h6>
          <p className="hmNote">{c.price != null && c.book ? c.book + ' ' + (c.price > 0 ? '+' : '') + c.price : "None on this pick. The number is the model's own, so check the real line and price."}</p>
        </div>
        <div className="hmFoot"><img src={LOGO} alt="" />TransferSportal<button onClick={() => show('nba', 'picks')}>Open Best 5</button></div>
      </div>
    </div>
  );
}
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
        <div className="hmCopy">
          <h1><span>Know the <em>Numbers.</em></span><span>Check the <em>Record.</em></span></h1>
          <p>NBA and NFL player projections, matchup research and bet tracking, all in one place. The main pick cards are graded, wins and losses both.</p>
          <p className="hmTags">Pick Cards • Matchup Research • Bet Tracker</p>
          <div className="hmCta"><button onClick={() => show('nba', 'picks')}>See Today's Picks</button></div>
        </div>
        <HeroPhone DATA={DATA} show={show} />
      </div>
      <div className="hmBody">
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
    </div>
  );
}
function Shell({ DATA, meta, CURVE, CALP, CAL, CALPP, CALP2 }) {
  if (typeof window !== 'undefined') window.__TS_DATA = DATA;   // the second-look block reads nba_depth from here
  const [home, setHome] = useState(true);
  const [drop, setDrop] = useState(null);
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
    setHome(false); setDrop(null); setTop(sport);
    if (sport === 'nba') setNsec(key);
    if (sport === 'nfl') { const [a, b] = key.split(':'); setSec(a); if (a === 'stats') setStats(b); if (a === 'tools') setTools(b); }
    toTop();
  };
  const openItem = it => { const s = it[top] ? top : navSports(it)[0]; show(s, it[s]); };
  const goHome = () => { setHome(true); setDrop(null); toTop(); };
  useEffect(() => {
    const esc = e => { if (e.key === 'Escape') setDrop(null); };
    window.addEventListener('keydown', esc);
    return () => window.removeEventListener('keydown', esc);
  }, []);
  const subs = item && item.subs && top === 'nfl' ? item.subs : null;
  const sports = item ? navSports(item) : [];
  // The top row: two direct links to the main cards, then the dropdowns.
  const group = name => NAV.find(g => g[0] === name)[1];
  const byLabel = l => ALL.find(it => it.label === l);
  const DIRECT = [['NBA Best 5', byLabel('NBA Best 5')], ['TD Board', byLabel('Anytime touchdown')]];
  const calcItem = byLabel('Calculators');
  const MENUS = {
    Tools: group('Tools').filter(it => it !== calcItem),
    Models: group('Models').filter(it => !DIRECT.some(d => d[1] === it)),
    Learn: group('Learn'),
    Calculators: CALC_NAMES.map(n => ({ label: n, calc: n })),
    Bankroll: group('Bankroll'),
  };
  const inMenu = name => !!item && (name === 'Calculators' ? item === calcItem : MENUS[name].indexOf(item) >= 0);
  const openDrop = (name, el) => {
    if (drop && drop.name === name) { setDrop(null); return; }
    const bar = el.closest('.tsBar').getBoundingClientRect(), r = el.getBoundingClientRect();
    setDrop({ name, left: Math.max(12, Math.min(r.left - bar.left, bar.width - 352)), top: window.innerWidth <= 980 ? r.bottom - bar.top + 6 : null });
  };
  const pick = it => {
    if (!it.calc) { openItem(it); return; }
    openItem(calcItem);
    setTimeout(() => {
      const h = Array.prototype.find.call(document.querySelectorAll('.calcBox h3'), x => x.textContent === it.calc);
      if (h) h.parentNode.scrollIntoView({ block: 'center' });
    }, 80);
  };
  const stamp = (String(meta.generated || '').match(/\d{4}-\d{2}-\d{2}/) || [])[0];
  return (
    <>
      <style>{BOARD_CSS}</style>
      <style>{SHELL_CSS}</style>
      <header className="tsBar">
        <div className="tsBarIn">
          <button className="tsLogo" onClick={goHome}><img src={LOGO} alt="" />TransferSportal</button>
          <nav className="tsNav" aria-label="Main">
            {DIRECT.map(([l, it]) => <button key={l} className={item === it ? 'on' : ''} onClick={() => openItem(it)}>{l}</button>)}
            {Object.keys(MENUS).map(name => (
              <button key={name} className={'hasDrop' + (inMenu(name) ? ' on' : '')} aria-expanded={!!drop && drop.name === name} onClick={e => openDrop(name, e.currentTarget)}>{name}<i className="tsCaret" /></button>
            ))}
          </nav>
          {stamp ? <div className="tsStamp">Updated {dayText(stamp)}</div> : null}
        </div>
        {drop ? (
          <div className="tsDrop" style={drop.top != null ? { left: drop.left, top: drop.top } : { left: drop.left }}>
            {MENUS[drop.name].map(it => <button key={it.label} className={item === it ? 'on' : ''} onClick={() => pick(it)}><b>{it.label}</b>{it.blurb ? <span>{it.blurb}</span> : null}</button>)}
          </div>
        ) : null}
      </header>
      {drop ? <div className="tsScrim" onClick={() => setDrop(null)} /> : null}
      <div className="tsFrame">
        <div className="bd">
          <div className="mn">
            {home ? <HomePage DATA={DATA} meta={meta} openItem={openItem} show={show} /> : null}
            {item ? <div className="tsPageHead">{ANY_SPORT.indexOf(curKey) < 0 ? SPORT_NAME[top] + ' · ' : ''}{item.label}</div> : null}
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
            {(top === 'nfl' ? sec : top === 'nba' ? nsec : null) === 'ladder' && <Ladder DATA={DATA} />}
            {top === 'ncaa' && <NcaaTab DATA={DATA} />}
            </>)}
            <div className="tsLegal">{String(meta.generated || '').replace(/^u/, 'U')}. Model estimates, not guarantees. If gambling stops being fun, call 1-800-GAMBLER.</div>
          </div>
        </div>
      </div>
    </>
  );
}
