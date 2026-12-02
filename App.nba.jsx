// ============ NBA tab ============
//
// Reads DATA.nba, which nba.py builds from public ESPN data: the top 100 players
// by a blend of last season and this season, projected for their next game.
//
// Every number here is a projection, not a price. There are no sportsbook lines
// behind it. The backtest box at the bottom says how far off a typical miss is.
// Declarations, not consts, so they hoist across the joined script block.

const NBA_STATS = [
  { k: 'pts', label: 'PTS' }, { k: 'reb', label: 'REB' }, { k: 'ast', label: 'AST' },
  { k: 'fg3', label: '3PM' }, { k: 'pra', label: 'PRA' },
];

function nbaLogo(t) {
  return 'https://a.espncdn.com/i/teamlogos/nba/500/' + String(t || '').toLowerCase() + '.png';
}
function NbaTeam({ t }) {
  return (
    <span className="tc">
      <img src={nbaLogo(t)} alt="" onError={e => { e.currentTarget.style.display = 'none'; }} />
      <span>{t}</span>
    </span>
  );
}
function nbaDay(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  const day = d.toLocaleDateString('en-US', { weekday: 'short', timeZone: 'America/New_York' });
  const time = d.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', timeZone: 'America/New_York' });
  return day + ' ' + time;
}
function nbaDayKey(iso) {
  if (!iso) return '';
  return new Date(iso).toLocaleDateString('en-CA', { timeZone: 'America/New_York' });
}
function nbaMu(f) {            // opponent defense factor -> matchup colour
  if (f == null) return '';
  return f >= 1.03 ? 'good' : f <= 0.97 ? 'bad' : '';
}

function NbaTab({ DATA }) {
  const N = DATA.nba;
  const [q, setQ] = useState('');
  const [stat, setStat] = useState('pts');
  const [day, setDay] = useState('all');
  const [sort, setSort] = useState('rank');
  const [open, setOpen] = useState(null);
  const [showTest, setShowTest] = useState(false);
  const [fMu, setFMu] = useState('');
  const [fRank, setFRank] = useState('');
  const [fRating, setFRating] = useState('');
  const [fLine, setFLine] = useState('');
  const [fL10, setFL10] = useState('');
  const [fL20, setFL20] = useState('');
  const [fLoc, setFLoc] = useState('all');
  const [fH2H, setFH2H] = useState('');
  const [fB2B, setFB2B] = useState('all');
  const [fAvg, setFAvg] = useState('');
  const [view, setView] = useState('picks');
  const P = DATA.nba_picks;

  const days = useMemo(() => {
    if (!N) return [];
    const s = new Set();
    N.players.forEach(p => { if (p.next) s.add(nbaDayKey(p.next.date)); });
    return Array.from(s).sort();
  }, [N]);

  const dIdx = (opp, grp) => {
    try {
      const d = N.defense[opp][grp];
      const ks = stat === 'pra' ? ['pts', 'reb', 'ast'] : [stat];
      return ks.reduce((s, k) => s + d[k], 0) / ks.length;
    } catch (e) { return null; }
  };
  // rank 1 is the defense that gives up the most of this stat to that position group
  const oppRank = useMemo(() => {
    const out = {};
    if (!N || !N.defense) return out;
    ['G', 'F', 'C'].forEach(g => {
      const ks = stat === 'pra' ? ['pts', 'reb', 'ast'] : [stat];
      const v = Object.keys(N.defense).map(tm => {
        const d = N.defense[tm] && N.defense[tm][g];
        return d ? [tm, ks.reduce((s, k) => s + d[k], 0) / ks.length] : null;
      }).filter(Boolean).sort((a, b) => b[1] - a[1]);
      out[g] = {};
      v.forEach((x, i) => { out[g][x[0]] = i + 1; });
    });
    return out;
  }, [N, stat]);
  const lineNum = fLine === '' || isNaN(parseFloat(fLine)) ? null : parseFloat(fLine);
  const hitsOf = (p, n) => {
    if (lineNum == null || !p.log20) return null;
    const v = p.log20.slice(-n).map(g => (stat === 'pra' ? g.pts + g.reb + g.ast : g[stat]));
    return v.length ? v.filter(x => x > lineNum).length : null;
  };
  const muPct = p => {
    if (!p.next) return null;
    const ix = dIdx(p.next.opp, p.grp);
    return ix == null ? null : (ix - 1) * 100;
  };
  const oRank = p => (p.next && oppRank[p.grp] ? oppRank[p.grp][p.next.opp] || null : null);
  const rows = useMemo(() => {
    if (!N) return [];
    let list = N.players.slice();
    if (q) {
      const ql = q.toLowerCase();
      list = list.filter(p => (p.name + ' ' + p.team).toLowerCase().includes(ql));
    }
    if (day !== 'all') list = list.filter(p => p.next && nbaDayKey(p.next.date) === day);
    const num = s => (s === '' || isNaN(parseFloat(s)) ? null : parseFloat(s));
    if (num(fMu) != null) list = list.filter(p => { const m = muPct(p); return m != null && m >= num(fMu); });
    if (num(fRank) != null) list = list.filter(p => { const r = oRank(p); return r != null && r <= num(fRank); });
    if (num(fRating) != null) list = list.filter(p => p.rank <= num(fRating));
    if (fLoc !== 'all') list = list.filter(p => p.next && (fLoc === 'home' ? p.next.home : !p.next.home));
    if (fB2B !== 'all') list = list.filter(p => p.next && (fB2B === 'b2b' ? p.next.b2b : !p.next.b2b));
    if (num(fH2H) != null) list = list.filter(p => p.h2h && p.h2h.n && p.h2h[stat] != null && p.h2h[stat] >= num(fH2H));
    if (num(fAvg) != null) list = list.filter(p => p.windows && p.windows['10'] && p.windows['10'][stat] != null && p.windows['10'][stat] >= num(fAvg));
    if (lineNum != null && num(fL10) != null) list = list.filter(p => { const h = hitsOf(p, 10); return h != null && h >= num(fL10); });
    if (lineNum != null && num(fL20) != null) list = list.filter(p => { const h = hitsOf(p, 20); return h != null && h >= num(fL20); });
    const val = p => (p.proj ? p.proj[stat] : -1);
    const w = (p, k) => (p.windows && p.windows[k] && p.windows[k][stat] != null ? p.windows[k][stat] : -99);
    if (sort === 'proj') list.sort((a, b) => val(b) - val(a));
    else if (sort === 'trend') {
      const tr = p => (p.windows && p.windows['5'] && p.windows['10'] ? (p.windows['5'][stat] || 0) - (p.windows['10'][stat] || 0) : -99);
      list.sort((a, b) => tr(b) - tr(a));
    } else if (sort === 'mu') list.sort((a, b) => (muPct(b) == null ? -99 : muPct(b)) - (muPct(a) == null ? -99 : muPct(a)));
    else if (sort === 'orank') list.sort((a, b) => (oRank(a) || 99) - (oRank(b) || 99));
    else if (sort === 'l10') list.sort((a, b) => w(b, '10') - w(a, '10'));
    else if (sort === 'l20') list.sort((a, b) => w(b, '20') - w(a, '20'));
    else if (sort === 'h2h') list.sort((a, b) => (b.h2h && b.h2h.n && b.h2h[stat] != null ? b.h2h[stat] : -99) - (a.h2h && a.h2h.n && a.h2h[stat] != null ? a.h2h[stat] : -99));
    else list.sort((a, b) => a.rank - b.rank);
    return list;
  }, [N, q, day, sort, stat, fMu, fRank, fRating, fLine, fL10, fL20, fLoc, fH2H, fB2B, fAvg, oppRank]);

  if (!N || !N.players || !N.players.length) {
    return (
      <section className="view on">
        <div className="calNote"><b>NBA projections are waiting for data.</b> They build with the daily refresh. If this
          stays empty tomorrow, the source was down and the last good build is kept.</div>
      </section>
    );
  }

  const viewBar = (
    <div className="bar">
      <div className="seg">
        <button className={view === 'picks' ? 'on' : ''} onClick={() => setView('picks')}>Best 5 today</button>
        <button className={view === 'record' ? 'on' : ''} onClick={() => setView('record')}>Pick record{P && P.record && (P.record.w + P.record.l) ? ' ' + P.record.w + '-' + P.record.l : ''}</button>
        <button className={view === 'all' ? 'on' : ''} onClick={() => setView('all')}>All 100 players</button>
      </div>
    </div>
  );
  if (view === 'picks') return <section className="view on">{viewBar}<NbaPicks P={P} /></section>;
  if (view === 'record') return <section className="view on">{viewBar}<NbaRecord P={P} /></section>;

  const fmt = v => (v == null ? '—' : v.toFixed(1));
  const injBadge = p => {
    if (!p.injury) return null;
    const out = p.avail <= 0.25;
    return <span className={'badge'} style={{ marginLeft: 6, color: out ? 'var(--neg)' : 'var(--ink2)', borderColor: out ? 'var(--negLine)' : 'var(--line)', background: out ? 'var(--negBg)' : 'var(--sunk)' }}>{p.injury.status}</span>;
  };

  return (
    <section className="view on">
      {viewBar}
      <div className="bar">
        <input className="find" placeholder="Search player or team" value={q} onChange={e => setQ(e.target.value)} />
        <div className="seg">
          {NBA_STATS.map(s => <button key={s.k} className={stat === s.k ? 'on' : ''} onClick={() => setStat(s.k)}>{s.label}</button>)}
        </div>
        <select value={day} onChange={e => setDay(e.target.value)}>
          <option value="all">All games</option>
          {days.map(d => <option key={d} value={d}>{new Date(d + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}</option>)}
        </select>
        <select value={sort} onChange={e => setSort(e.target.value)}>
          <option value="rank">Sort: player rank</option>
          <option value="proj">Sort: projection</option>
          <option value="trend">Sort: L5 vs L10 trend</option>
          <option value="mu">Sort: matchup %</option>
          <option value="orank">Sort: opp rank vs position</option>
          <option value="l10">Sort: L10 avg</option>
          <option value="l20">Sort: L20 avg</option>
          <option value="h2h">Sort: H2H avg</option>
        </select>
        <span className="grow" />
        <button className="link" onClick={() => setShowTest(v => !v)}>{showTest ? 'Hide' : 'How accurate is this'}</button>
      </div>

      <div className="bar" style={{ alignItems: 'flex-end', gap: 10 }}>
        <label className="dk" style={{ margin: 0 }}>Matchup %
          <select value={fMu} onChange={e => setFMu(e.target.value)} style={{ display: 'block' }}>
            <option value="">Any</option><option value="0">Soft (0%+)</option><option value="3">+3% or more</option><option value="6">+6% or more</option><option value="10">+10% or more</option>
          </select></label>
        <label className="dk" style={{ margin: 0 }}>Opp rank vs position
          <select value={fRank} onChange={e => setFRank(e.target.value)} style={{ display: 'block' }}>
            <option value="">Any</option><option value="5">Softest 5</option><option value="10">Softest 10</option><option value="15">Softest 15</option>
          </select></label>
        <label className="dk" style={{ margin: 0 }}>Rating
          <select value={fRating} onChange={e => setFRating(e.target.value)} style={{ display: 'block' }}>
            <option value="">Any</option><option value="25">Top 25</option><option value="50">Top 50</option><option value="75">Top 75</option>
          </select></label>
        <label className="dk" style={{ margin: 0 }}>Home / Road
          <select value={fLoc} onChange={e => setFLoc(e.target.value)} style={{ display: 'block' }}>
            <option value="all">Both</option><option value="home">Home</option><option value="road">Road</option>
          </select></label>
        <label className="dk" style={{ margin: 0 }}>B2B
          <select value={fB2B} onChange={e => setFB2B(e.target.value)} style={{ display: 'block' }}>
            <option value="all">Any</option><option value="b2b">Back to back</option><option value="rest">Rested</option>
          </select></label>
        <label className="dk" style={{ margin: 0 }}>H2H avg at least
          <input className="find" style={{ display: 'block', width: 84 }} inputMode="decimal" placeholder="any" value={fH2H} onChange={e => setFH2H(e.target.value)} /></label>
        <label className="dk" style={{ margin: 0 }}>L10 avg at least
          <input className="find" style={{ display: 'block', width: 84 }} inputMode="decimal" placeholder="any" value={fAvg} onChange={e => setFAvg(e.target.value)} /></label>
      </div>
      <div className="bar" style={{ alignItems: 'flex-end', gap: 10 }}>
        <label className="dk" style={{ margin: 0 }}>Line (over)
          <input className="find" style={{ display: 'block', width: 84 }} inputMode="decimal" placeholder="e.g. 22.5" value={fLine} onChange={e => setFLine(e.target.value)} /></label>
        <label className="dk" style={{ margin: 0 }}>L10 over the line
          <select value={fL10} onChange={e => setFL10(e.target.value)} style={{ display: 'block' }} disabled={lineNum == null}>
            <option value="">Any</option>{[6, 7, 8, 9, 10].map(n => <option key={n} value={n}>{n}+ of 10</option>)}
          </select></label>
        <label className="dk" style={{ margin: 0 }}>L20 over the line
          <select value={fL20} onChange={e => setFL20(e.target.value)} style={{ display: 'block' }} disabled={lineNum == null}>
            <option value="">Any</option>{[12, 14, 16, 18, 20].map(n => <option key={n} value={n}>{n}+ of 20</option>)}
          </select></label>
        <button className="link" onClick={() => { setFMu(''); setFRank(''); setFRating(''); setFLine(''); setFL10(''); setFL20(''); setFLoc('all'); setFH2H(''); setFB2B('all'); setFAvg(''); }}>Reset filters</button>
        <span className="grow" />
        <span className="dk" style={{ margin: 0 }}>{rows.length} players</span>
      </div>

      {showTest && N.backtest && (
        <div className="calNote">
          <b>How far off is it?</b> A typical miss is about {N.backtest.mae.pts} points, {N.backtest.mae.reb} rebounds and {N.backtest.mae.ast} assists
          per game. {N.backtest.read}
          <div style={{ marginTop: 6 }} className="dk">Tested on {N.backtest.games.toLocaleString()} games: {N.backtest.basis}.</div>
        </div>
      )}

      <div className="muKey">
        <span><i className="g" />soft defense for that position</span>
        <span><i className="r" />tough defense</span>
        <span><i />neutral</span>
        <span style={{ marginLeft: 'auto' }}>Projections, not lines. Updated {N.generated}.</span>
      </div>

      <div className="tbl">
        <table>
          <thead><tr>
            <th className="l">#</th><th className="l">Player</th><th className="l">Next</th>
            <th onClick={() => setSort('mu')}>Matchup %</th><th onClick={() => setSort('orank')}>Opp rk</th>
            <th>L5</th><th onClick={() => setSort('l10')}>L10</th><th>L15</th><th onClick={() => setSort('l20')}>L20</th>
            {lineNum != null && <th>L10 over</th>}{lineNum != null && <th>L20 over</th>}
            <th onClick={() => setSort('h2h')}>H2H</th><th onClick={() => setSort('proj')}>Proj {NBA_STATS.find(s => s.k === stat).label}</th>
          </tr></thead>
          <tbody>
            {rows.map(p => {
              const f = p.factors && p.factors[stat];
              const isOpen = open === p.id;
              const out = p.avail <= 0.25;
              return (
                <React.Fragment key={p.id}>
                  <tr className={'prow' + (out ? ' dim' : '')} onClick={() => setOpen(isOpen ? null : p.id)}>
                    <td className="l">{p.rank}</td>
                    <td className="l">
                      <div className="tc">
                        <img src={p.headshot} alt="" style={{ width: 28, height: 28, borderRadius: '50%', objectFit: 'cover', background: 'var(--sunk)' }} onError={e => { e.currentTarget.style.visibility = 'hidden'; }} />
                        <span style={{ color: 'var(--ink)' }}>{p.name}</span>
                        <span className="dk" style={{ margin: 0 }}>{p.team} {p.pos}</span>
                        {injBadge(p)}
                      </div>
                    </td>
                    <td className={'l mu ' + nbaMu(f && f.def)}>
                      {p.next ? (<>
                        <div className="tc"><span style={{ color: 'var(--ink3)' }}>{p.next.home ? 'vs' : '@'}</span><NbaTeam t={p.next.opp} /></div>
                        <div className="dk" style={{ margin: 0 }}>{nbaDay(p.next.date)}{p.next.b2b ? ' · back to back' : ''}</div>
                      </>) : '—'}
                    </td>
                    <td className={muPct(p) == null ? '' : muPct(p) >= 3 ? 'up' : muPct(p) <= -3 ? 'down' : ''}>{muPct(p) == null ? '—' : (muPct(p) >= 0 ? '+' : '') + muPct(p).toFixed(1) + '%'}</td>
                    <td>{oRank(p) || '—'}</td>
                    {['5', '10', '15', '20'].map(w => <td key={w}>{p.windows[w] ? fmt(p.windows[w][stat]) : '—'}</td>)}
                    {lineNum != null && <td>{hitsOf(p, 10) == null ? '—' : hitsOf(p, 10) + '/10'}</td>}
                    {lineNum != null && <td>{hitsOf(p, 20) == null ? '—' : hitsOf(p, 20) + '/20'}</td>}
                    <td>{p.h2h && p.h2h.n ? <>{fmt(p.h2h[stat])} <span className="dk" style={{ margin: 0 }}>({p.h2h.n})</span></> : '—'}</td>
                    <td className="max"><b>{p.proj ? fmt(p.proj[stat]) : '—'}</b></td>
                  </tr>
                  {isOpen && (
                    <tr className="pdet"><td colSpan={13}><NbaDetail p={p} stat={stat} /></td></tr>
                  )}
                </React.Fragment>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="foot"><p>{N.note}</p></div>
    </section>
  );
}

function NbaDetail({ p, stat }) {
  const f = p.factors && p.factors[stat];
  const label = NBA_STATS.find(s => s.k === stat).label;
  const pct = x => (x >= 1 ? '+' : '') + ((x - 1) * 100).toFixed(1) + '%';
  return (
    <div className="det">
      <div>
        <div className="dk">Last 5 games ({label})</div>
        <div className="log">
          {p.last5.slice().reverse().map((g, i) => (
            <div key={i} className="g" style={{ width: 'auto', padding: '0 6px', height: 22 }}>
              {g.date} {g.home ? 'vs' : '@'} {g.opp} · {g[stat] != null ? g[stat] : (g.pts + g.reb + g.ast)}
            </div>
          ))}
        </div>
        {p.split && (
          <div className="dk" style={{ marginTop: 10 }}>
            Home {p.split.home ? p.split.home[stat].toFixed(1) : '—'} ({p.split.home_n} g) · Away {p.split.away ? p.split.away[stat].toFixed(1) : '—'} ({p.split.away_n} g)
          </div>
        )}
        {p.h2h && p.h2h.n > 0 && (
          <div className="dk" style={{ marginTop: 6 }}>
            Against {p.next && p.next.opp}: {p.h2h.n} games, last {p.h2h.last.map(g => g.pts + '/' + g.reb + '/' + g.ast).join('  ')} (pts/reb/ast)
          </div>
        )}
        {p.injury && (
          <div className="dk" style={{ marginTop: 6 }}>
            <b>{p.injury.status}</b>{p.injury.type ? ' · ' + p.injury.type : ''}{p.injury.return ? ' · return ' + p.injury.return : ''}. {p.injury.comment}
          </div>
        )}
        {p.teammates_out && p.teammates_out.length > 0 && (
          <div className="dk" style={{ marginTop: 6 }}>Teammates out: {p.teammates_out.join(', ')}</div>
        )}
      </div>
      <div>
        <div className="dk">How the {label} projection is built</div>
        {f ? (
          <div className="reasonList">
            <div className="reasonRow"><b>Base</b><span>{f.base.toFixed(1)}: half the long run average, half the L5/L10/L15/L20 blend</span></div>
            <div className="reasonRow"><b>Defense</b><span>{pct(f.def)} ({f.def_n} games sampled). Small weight on purpose.</span></div>
            <div className="reasonRow"><b>Head to head</b><span>{pct(f.h2h)}</span></div>
            <div className="reasonRow"><b>Rest</b><span>{pct(f.rest)}</span></div>
            {f.usage !== 1 && <div className="reasonRow"><b>Teammates out</b><span>{pct(f.usage)}</span></div>}
          </div>
        ) : <div className="dk">No game on the schedule yet.</div>}
        {p.sd10 && p.sd10[stat] != null && (
          <div className="dk" style={{ marginTop: 8 }}>Game to game swing over his last 10: about ±{p.sd10[stat]}. Expect that much noise around the number.</div>
        )}
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- Best 5 and record
const NBA_PICK_STAT = { pts: 'pts', reb: 'reb', ast: 'ast', fg3: '3PM', pra: 'PRA' };
function nbaPickText(c) { return (c.side === 'over' ? 'OVER ' : 'UNDER ') + c.line + ' ' + NBA_PICK_STAT[c.stat]; }
function NbaResult({ c }) {
  const base = { marginLeft: 8, whiteSpace: 'nowrap' };
  if (c.result === 'win') return <span className="badge" style={base}>Win · {c.actual}</span>;
  if (c.result === 'loss') return <span className="badge" style={{ ...base, color: 'var(--neg)', borderColor: 'var(--negLine)', background: 'var(--negBg)' }}>Loss · {c.actual}</span>;
  if (c.result === 'void') return <span className="badge" style={{ ...base, color: 'var(--ink2)', borderColor: 'var(--line)', background: 'var(--sunk)' }}>Void · did not play</span>;
  return <span className="badge" style={{ ...base, color: 'var(--ink2)', borderColor: 'var(--line)', background: 'var(--sunk)' }}>Pending</span>;
}
function kmThreshold(c) {
  // Over 19.5 reads as "20+"; an Under shows its line under a small UNDER tag.
  if (c.side === 'over') return Math.ceil(Number(c.line)) + '+';
  return String(c.line);
}
const KM_LABEL = { pts: 'POINTS', reb: 'REBOUNDS', ast: 'ASSISTS', fg3: 'MADE THREES', pra: 'PTS+REB+AST' };
function kmSentence(c) {
  const n10 = Math.round(c.hit10 * 10);
  const w = c.side === 'over' ? 'over' : 'under';
  return 'Went ' + w + ' ' + c.line + ' in ' + n10 + ' of his last 10 and ' + Math.round(c.hit20 * c.n20) + ' of ' + c.n20 + '.';
}
function NbaPickRow({ c, rank }) {
  const [open, setOpen] = useState(false);
  const need = c.side === 'over' ? c.line + ' or lower' : c.line + ' or higher';
  const done = c.result === 'win' || c.result === 'loss' || c.result === 'void';
  return (
    <div className={'kmRow' + (c.result ? ' km-' + c.result : '')} onClick={() => setOpen(!open)}>
      <div className="kmPhoto">
        <span className="kmRank">{String(rank).padStart(2, '0')}</span>
        <img src={'https://a.espncdn.com/i/headshots/nba/players/full/' + c.pid + '.png'} alt="" onError={e => { e.currentTarget.style.visibility = 'hidden'; }} />
      </div>
      <div className="kmBody">
        <div className="kmName">{c.name}{c.lean && <span className="kmLean">LEAN</span>}</div>
        <div className="kmMeta">
          <span className="kmTag">{c.team}</span><span className="kmAt">{c.home ? 'vs' : '@'}</span><span className="kmTag kmTagOpp">{c.opp}</span>
          <span className="kmTime">{nbaTimeET(c.tip)}{c.b2b ? ' · back to back' : ''}</span>
        </div>
        <div className="kmLine">{kmSentence(c)}</div>
        <div className="kmSub">Season average {c.avg}, model has {c.proj} tonight. L5 {c.l5 == null ? '—' : Number(c.l5).toFixed(1)}, L10 {c.l10 == null ? '—' : Number(c.l10).toFixed(1)}.</div>
        <div className="kmCheck" onClick={e => e.stopPropagation()}>{/*LINECHECK*/}</div>
        {open && (
          <div className="kmWhy">
            {c.why}
            {c.opp_out && c.opp_out.length > 0 && <div>{c.opp} without: {c.opp_out.join(', ')}.</div>}
            <div>Only take it if your book has {need}.</div>
          </div>
        )}
      </div>
      <div className="kmTile">
        {c.side !== 'over' && <div className="kmUnder">UNDER</div>}
        <div className="kmBig">{kmThreshold(c)}</div>
        <div className="kmLbl">{KM_LABEL[c.stat] || String(c.stat).toUpperCase()}</div>
        {done && <div className="kmRes">{c.result === 'void' ? 'VOID' : c.result.toUpperCase() + ' · ' + c.actual}</div>}
      </div>
    </div>
  );
}
function nbaTimeET(iso) {
  if (!iso) return '';
  return new Date(iso).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', timeZone: 'America/New_York' }) + ' ET';
}
function kmSlateDay(card) {
  const d = new Date((card.date || '') + 'T12:00:00');
  return isNaN(d) ? 'TODAY' : d.toLocaleDateString('en-US', { weekday: 'long' }).toUpperCase();
}
function NbaEvRow({ c, rank }) {
  const price = c.price > 0 ? '+' + c.price : String(c.price);
  const pc = x => Math.round(x * 100) + '%';
  return (
    <div className="kmRow">
      <div className="kmPhoto">
        <span className="kmRank">{String(rank).padStart(2, '0')}</span>
        <Face nba id={c.pid} name={c.name} size={96} round={false} />
      </div>
      <div className="kmBody">
        <div className="kmName">{c.name}</div>
        <div className="kmMeta">
          <span className="kmTag">{c.team}</span><span className="kmAt">{c.home ? 'vs' : '@'}</span><span className="kmTag kmTagOpp">{c.opp}</span>
          <span className="kmTime">{nbaTimeET(c.tip)}</span>
        </div>
        <div className="kmLine">{(c.side === 'over' ? 'OVER ' : 'UNDER ') + c.line + ' ' + (NBA_PICK_STAT[c.stat] || c.stat)} at {price} <span style={{ color: 'var(--ink2)', fontWeight: 500, fontSize: 12 }}>{c.book}</span></div>
        <div className="kmSub">Model has {c.proj}, line is {c.line}. Win chance {pc(c.p_blend)} against the book's {pc(c.p_fair)}.{c.n10 ? ' Went ' + c.side + ' in ' + c.hit10 + ' of his last ' + c.n10 + '.' : ''}</div>
      </div>
      <div className="kmTile">
        <div className="kmBig">{'+' + (c.ev * 100).toFixed(1) + '%'}</div>
        <div className="kmLbl">EV PER $1</div>
      </div>
    </div>
  );
}
function NbaEv({ P }) {
  const ev = P && P.ev;
  const card = P && P.card;
  if (!ev || ev.date !== (card && card.date ? card.date : ev.date)) return null;
  if (!ev.picks || !ev.picks.length) return null;
  return (
    <>
      <div className="kmHead">
        <div className="kmKicker"><i></i>NBA <span>/</span> DRAFTKINGS PRICES</div>
        <div className="kmTitle" style={{ fontSize: 'clamp(40px,8vw,64px)' }}>TOP 5 EV</div>
        <div className="kmSubtitle"><b></b>The model's chance against the book's price</div>
      </div>
      <div className="kmList">
        {ev.picks.map((c, i) => <NbaEvRow key={c.pid + c.stat} c={c} rank={i + 1} />)}
      </div>
      <div className="calNote">
        <b>How EV is worked out.</b> The model's chance is blended 35/65 with the book's own price (vig removed), because the
        book is usually the sharper of the two. EV per $1 is that chance times the payout, minus the dollar. Positive means the
        price pays more than the chance says it should. These are estimates, not guarantees, and EV picks are not graded
        in the record. Lines are the DraftKings main lines at the 4 PM refresh ({ev.made_at}). Confirm the number before you bet.
      </div>
    </>
  );
}
function NbaPicks({ P }) {
  const card = P && P.card;
  if (!card || !card.picks || !card.picks.length) {
    return (
      <>
      <div className="calNote"><b>No card yet today.</b> The Best 5 locks once at the 4 PM Eastern refresh, after the injury check and before most tips. If
        there is no game day or nothing clears the bar, it stays empty.</div>
      <NbaEv P={P} />
      {P && P.history && P.history[0] && P.history[0].picks && P.history[0].picks.length ? (<>
        <h3 className="nbaLast">Last card: {P.history[0].date}</h3>
        <NbaPicks P={{ card: P.history[0] }} />
      </>) : null}
      </>
    );
  }
  const done = card.picks.filter(c => c.result === 'win' || c.result === 'loss');
  return (
    <>
      <div className="muKey">
        <span><b>{card.date}</b> · locked {card.made_at}</span>
        {done.length > 0 && <span>{done.filter(c => c.result === 'win').length}-{done.filter(c => c.result === 'loss').length}{done.length < card.picks.length ? ' so far' : ''}</span>}
        <span style={{ marginLeft: 'auto' }}>Model lines, not sportsbook lines.</span>
      </div>
      <div className="kmHead">
        <div className="kmKicker"><i></i>NBA <span>/</span> {kmSlateDay(card)} SLATE</div>
        <div className="kmTitle">KEY MATCHUPS</div>
        <div className="kmSubtitle"><b></b>{card.picks.every(c => c.side === 'over') ? 'Five player overs' : 'Five player picks'}</div>
      </div>
      <div className="kmList">
        {card.picks.map((c, i) => <NbaPickRow key={c.pid + c.stat} c={c} rank={i + 1} />)}
      </div>
      <NbaEv P={P} />
      <div className="calNote">
        {card.picks.every(c => c.floor_mode) ? (<><b>How these are picked.</b> Overs only. Each number is a floor the model sets below its projection. A pick has to clear it
        in at least 8 of the last 10 games and at least 70% of the last 20. These are not sportsbook lines, so check the real line and price first.</>) : (<>
        <b>How these are picked.</b> Each line is the player's season average rounded to a half point. A pick needs the model's
        number for tonight to sit well off that line, and the player to have gone that way in at least 7 of his last 10. Last
        season, that rule beat its line about 64% of the time on Overs and 70% on Unders. That finds real gaps but does not
        beat a sportsbook by itself. Check the real number first. Leans have a smaller gap or a shakier last 10.
        </>)}
      </div>
    </>
  );
}
function NbaRecord({ P }) {
  const r = P && P.record;
  if (!r || (!r.w && !r.l && !r.v)) {
    return <div className="calNote"><b>No graded picks yet.</b> Each morning the refresh grades yesterday's card from the box scores and adds it here.</div>;
  }
  const label = { pts: 'Points', reb: 'Rebounds', ast: 'Assists', fg3: 'Threes', pra: 'PRA' };
  return (
    <>
      <div style={{ display: 'flex', gap: 28, flexWrap: 'wrap', alignItems: 'baseline', margin: '4px 0 14px' }}>
        <div><div className="dk" style={{ margin: 0 }}>Record</div><b style={{ fontSize: 26, fontFamily: 'var(--num)' }}>{r.w}-{r.l}{r.v ? '-' + r.v : ''}</b></div>
        <div><div className="dk" style={{ margin: 0 }}>Hit rate</div><b style={{ fontSize: 26, fontFamily: 'var(--num)' }}>{r.pct != null ? r.pct + '%' : '—'}</b></div>
        <div><div className="dk" style={{ margin: 0 }}>Streak</div><b style={{ fontSize: 26, fontFamily: 'var(--num)' }}>{r.streak || '—'}</b></div>
      </div>
      <div className="tbl" style={{ marginBottom: 14 }}>
        <table>
          <thead><tr><th className="l">By prop</th><th>W</th><th>L</th><th>Hit rate</th></tr></thead>
          <tbody>
            {Object.keys(r.by_stat).map(k => {
              const b = r.by_stat[k];
              return <tr key={k}><td className="l">{label[k] || k}</td><td>{b.w}</td><td>{b.l}</td><td>{Math.round(100 * b.w / (b.w + b.l))}%</td></tr>;
            })}
          </tbody>
        </table>
      </div>
      {(P.history || []).map(day => (
        <div key={day.date} style={{ marginBottom: 14 }}>
          <div className="dk" style={{ margin: '0 0 6px' }}><b>{day.date}</b></div>
          <div className="tbl">
            <table>
              <tbody>
                {day.picks.map(c => (
                  <tr key={c.pid + c.stat}>
                    <td className="l">{c.name} <span className="dk" style={{ margin: 0 }}>{c.team} {c.home ? 'vs' : '@'} {c.opp}</span></td>
                    <td>{nbaPickText(c)}</td>
                    <td className="max"><NbaResult c={c} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ))}
      {r.by_line_src && (
        <div className="calNote"><b>Real sportsbook lines: {r.by_line_src.book.w}-{r.by_line_src.book.l}</b>{(r.by_line_src.book.w + r.by_line_src.book.l) > 0 ? ' (' + (100 * r.by_line_src.book.w / (r.by_line_src.book.w + r.by_line_src.book.l)).toFixed(0) + '%, break-even is 52.4%)' : ''}. Against the model's own lines: {r.by_line_src.model.w}-{r.by_line_src.model.l}. Only the first number can show an edge.</div>
      )}
      <div className="calNote">{r.note}</div>
    </>
  );
}
