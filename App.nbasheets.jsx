// ============ NBA Cheatsheets ============
//
// Alt line overs. For each player and stat, the highest alt number he cleared
// often enough over his last 10, with the last 20 beside it and the opponent's
// % change against his position. No sportsbook prices are used.

const NS_LADDER = {
  pts: [5, 10, 15, 20, 25, 30, 35, 40],
  reb: [2, 4, 6, 8, 10, 12, 14],
  ast: [2, 4, 6, 8, 10, 12],
  fg3: [1, 2, 3, 4, 5, 6],
  pra: [10, 15, 20, 25, 30, 35, 40, 45, 50],
};

function nsRate(a, T) { return [a.filter(v => v >= T).length, a.length]; }

// Opponent's change against the player's position, in percent. PRA has no own
// number, so it is the three parts weighted by the player's last 10 averages.
function nsMatchup(N, p, stat, team) {
  const opp = team || (p.next && p.next.opp);
  const d = N.defense && N.defense[opp] && N.defense[opp][p.grp];
  if (!d) return null;
  if (stat !== 'pra') return d[stat] == null ? null : (d[stat] - 1) * 100;
  const w = p.windows && p.windows['10'];
  if (!w) return null;
  let top = 0, all = 0;
  for (const s of ['pts', 'reb', 'ast']) { top += (d[s] - 1) * w[s]; all += w[s]; }
  return all ? top / all * 100 : null;
}

// Where the opponent ranks against his position on this stat. 1 gives up the most,
// the same order as the Defense vs Position page. Returns [rank, teams].
function nsRank(N, p, stat) {
  const mine = nsMatchup(N, p, stat);
  if (mine == null) return null;
  const all = Object.keys(N.defense).map(t => nsMatchup(N, p, stat, t)).filter(v => v != null);
  return [1 + all.filter(v => v > mine).length, all.length];
}

// Splits from the per game history: tonight's venue (last 20 there), head to head
// (last 10 meetings) and back to backs. Each is [hits, games].
function nsSplits(p, stat, T) {
  const ix = { pts: 0, reb: 1, ast: 2, fg3: 3 }[stat];
  const val = r => (stat === 'pra' ? r[0] + r[1] + r[2] : r[ix]);
  const h = p.hist || [];
  const rate = list => nsRate(list.map(val), T);
  return {
    venue: rate(h.filter(r => !!r[4] === !!p.next.home).slice(-20)),
    h2h: rate(h.filter(r => r[5] === p.next.opp).slice(-10)),
    b2b: rate(h.filter(r => r[6]).slice(-15)),
  };
}

// One 0 to 100 rating. Small samples are pulled toward the last 20 rate. On a
// back to back night the back to back record counts and 3 points come off.
function nsScore(a, b, s, tonightB2b) {
  const base = b[0] / b[1];
  const adj = x => (x[0] + 4 * base) / (x[1] + 4);
  const parts = [[a[0] / a[1], 35], [base, 20], [adj(s.venue), 20], [adj(s.h2h), 10]];
  if (tonightB2b) parts.push([adj(s.b2b), 25]);
  const v = parts.reduce((t, x) => t + x[0] * x[1], 0) / parts.reduce((t, x) => t + x[1], 0);
  return Math.max(0, Math.round(v * 100 - (tonightB2b ? 3 : 0)));
}

function NbaSheets({ DATA }) {
  const N = DATA.nba;
  const [stat, setStat] = useState('pts');
  const [min, setMin] = useState(0.8);
  const [day, setDay] = useState(null);
  const [sort, setSort] = useState('score');
  const [q, setQ] = useState('');
  const [f, setF] = useState({});
  const setf = (k, v) => setF(o => ({ ...o, [k]: v }));

  const days = useMemo(() => Array.from(new Set(((N && N.players) || []).filter(p => p.next).map(p => nbaDayKey(p.next.date)))).sort(), [N]);
  const d = day || days[0] || 'all';

  const rows = useMemo(() => {
    if (!N) return [];
    const dnb = new Set(((DATA.dnb && DATA.dnb.players) || []).map(x => x.name));
    const flags = {};
    (((DATA.daily || {}).nba || {}).flags || []).forEach(f => { flags[f.player] = f.status; });
    const out = [];
    for (const p of N.players) {
      if (!p.next || dnb.has(p.name)) continue;
      if (d !== 'all' && nbaDayKey(p.next.date) !== d) continue;
      if (q && !(p.name + ' ' + p.team).toLowerCase().includes(q.toLowerCase())) continue;
      const status = flags[p.name] || (p.injury && p.injury.status) || '';
      if (status === 'Out') continue;
      const all = (p.logs && p.logs[stat]) || [];
      const l10 = all.slice(-10), l20 = all.slice(-20);
      if (l10.length < 10) continue;
      const avg = l10.reduce((a, v) => a + v, 0) / l10.length;
      // The highest rung that clears the bar and is not trivially below his average.
      const T = NS_LADDER[stat].filter(t => t >= avg * 0.6 && nsRate(l10, t)[0] / 10 >= min).pop();
      if (T == null) continue;
      const a = nsRate(l10, T), b = nsRate(l20, T), s = nsSplits(p, stat, T);
      out.push({ p, T, status, avg, a, b, s, score: nsScore(a, b, s, p.next.b2b), mu: nsMatchup(N, p, stat), rk: nsRank(N, p, stat) });
    }
    const num = k => (f[k] === undefined || f[k] === '' || isNaN(parseFloat(f[k])) ? null : parseFloat(f[k]));
    const rate = h => (h[1] ? h[0] / h[1] : -1);
    let list = out.filter(r => {
      if (num('mu') != null && !(r.mu != null && r.mu >= num('mu'))) return false;
      if (num('rk') != null && !(r.rk && r.rk[0] <= num('rk'))) return false;
      if (num('score') != null && !(r.score >= num('score'))) return false;
      if (num('l10') != null && !(r.a[0] >= num('l10'))) return false;
      if (num('l20') != null && !(r.b[0] >= num('l20'))) return false;
      if (num('loc') != null && !(rate(r.s.venue) >= num('loc'))) return false;
      if (num('h2h') != null && !(r.s.h2h[1] >= 1 && rate(r.s.h2h) >= num('h2h'))) return false;
      if (f.b2b === 'tonight' && !r.p.next.b2b) return false;
      if (f.b2b === 'none' && r.p.next.b2b) return false;
      if (num('avg') != null && !(r.avg >= num('avg'))) return false;
      return true;
    });
    const r10 = x => x.a[0] / x.a[1], r20 = x => x.b[0] / x.b[1], mu = x => (x.mu == null ? -99 : x.mu);
    const key = { mu: x => mu(x), hit: x => r10(x), l20: x => r20(x), rank: x => (x.rk ? -x.rk[0] : -99), loc: x => rate(x.s.venue), h2h: x => rate(x.s.h2h), avg: x => x.avg, score: x => x.score }[sort];
    list.sort((x, y) => (key ? key(y) - key(x) : 0) || y.score - x.score || r20(y) - r20(x) || mu(y) - mu(x));
    return list;
  }, [N, stat, min, d, sort, q, f]);

  if (!N || !N.players || !N.players.length) return <section className="view on"><div className="calNote">NBA data has not been built yet.</div></section>;
  const seg = (v, set, items) => (
    <div className="seg">{items.map(([k, l]) => <button key={k} className={v === k ? 'on' : ''} onClick={() => set(k)}>{l}</button>)}</div>
  );
  const hit = a => (a[1] ? a[0] + '/' + a[1] : '—');
  const sel = (k, items) => (
    <select value={f[k] === undefined ? '' : f[k]} onChange={e => setf(k, e.target.value)} style={{ fontSize: 11, padding: '3px 20px 3px 6px', backgroundPosition: 'right 6px center' }}>
      {items.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
    </select>
  );
  const dayText = k => new Date(k + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'short', month: 'numeric', day: 'numeric' });
  return (
    <section className="view on">
      <div className="bar" style={{ flexWrap: 'wrap', gap: 8 }}>
        {seg(stat, setStat, NBA_STATS.map(s => [s.k, s.label]))}
        {seg(min, setMin, [[0.8, '80%+'], [0.9, '90%+'], [1, '100%']])}
        {seg(sort, setSort, [['score', 'Rating'], ['hit', 'L10'], ['mu', 'Matchup']])}
        {seg(d, setDay, days.map(k => [k, dayText(k)]).concat([['all', 'All']]))}
        <input className="find" placeholder="Search player or team" value={q} onChange={e => setQ(e.target.value)} />
      </div>
      <div className="tblWrap" style={{ overflowX: 'auto' }}><table>
        <thead>
          <tr>
            <th className="l">Player</th><th>Alt over</th>
            <th style={{ cursor: 'pointer' }} onClick={() => setSort('mu')}>Matchup %</th>
            <th style={{ cursor: 'pointer' }} onClick={() => setSort('rank')}>Opp rank vs pos</th>
            <th style={{ cursor: 'pointer' }} onClick={() => setSort('score')}>Rating</th>
            <th style={{ cursor: 'pointer' }} onClick={() => setSort('hit')}>L10</th>
            <th style={{ cursor: 'pointer' }} onClick={() => setSort('l20')}>L20</th>
            <th style={{ cursor: 'pointer' }} onClick={() => setSort('loc')}>Home / road</th>
            <th style={{ cursor: 'pointer' }} onClick={() => setSort('h2h')}>H2H</th><th>B2B</th>
            <th style={{ cursor: 'pointer' }} onClick={() => setSort('avg')}>L10 avg</th><th className="l">Next</th>
          </tr>
          <tr className="nsFilt">
            <th className="l"><span className="dk" style={{ margin: 0 }}>Filter</span></th><th />
            <th>{sel('mu', [['', 'Any'], ['0', '0%+'], ['3', '+3%'], ['6', '+6%'], ['10', '+10%']])}</th>
            <th>{sel('rk', [['', 'Any'], ['5', 'Top 5'], ['10', 'Top 10'], ['15', 'Top 15']])}</th>
            <th>{sel('score', [['', 'Any'], ['60', '60+'], ['70', '70+'], ['80', '80+'], ['90', '90+']])}</th>
            <th>{sel('l10', [['', 'Any'], ['8', '8+'], ['9', '9+'], ['10', '10']])}</th>
            <th>{sel('l20', [['', 'Any'], ['14', '14+'], ['16', '16+'], ['18', '18+'], ['20', '20']])}</th>
            <th>{sel('loc', [['', 'Any'], ['0.7', '70%+'], ['0.8', '80%+'], ['0.9', '90%+'], ['1', '100%']])}</th>
            <th>{sel('h2h', [['', 'Any'], ['0.7', '70%+'], ['0.8', '80%+'], ['1', '100%']])}</th>
            <th>{sel('b2b', [['', 'Any'], ['tonight', 'B2B tonight'], ['none', 'Not B2B']])}</th>
            <th><input className="find" style={{ width: 62 }} inputMode="decimal" placeholder="min" value={f.avg || ''} onChange={e => setf('avg', e.target.value)} /></th>
            <th className="l"><button className="link" onClick={() => setF({})}>Reset</button> <span className="dk" style={{ margin: 0 }}>{rows.length} rows</span></th>
          </tr>
        </thead>
        <tbody>
          {rows.map(({ p, T, status, avg, a, b, s, score, mu, rk }) => (
            <tr key={p.id}>
              <td className="l" style={{ whiteSpace: 'nowrap' }}><span style={{ marginRight: 8 }}><Face nba id={p.id} name={p.name} size={26} /></span><b>{p.name}</b> {p.team}{status ? <span className="badge" style={{ marginLeft: 6 }}>{status}</span> : null}</td>
              <td><b>{T}+</b></td>
              <td>{mu == null ? '—' : <b className={mu >= 3 ? 'up' : mu <= -3 ? 'down' : ''}>{(mu > 0 ? '+' : '') + mu.toFixed(1) + '%'}</b>}</td>
              <td style={{ whiteSpace: 'nowrap' }}>{rk ? <b className={rk[0] <= 10 ? 'up' : rk[0] > rk[1] - 10 ? 'down' : ''}>#{rk[0]} vs {p.grp}</b> : '—'}</td>
              <td><b>{score}</b></td>
              <td>{hit(a)}</td>
              <td>{hit(b)}</td>
              <td style={{ whiteSpace: 'nowrap' }}>{hit(s.venue)} {p.next.home ? 'home' : 'road'}</td>
              <td>{hit(s.h2h)}</td>
              <td style={{ whiteSpace: 'nowrap' }}>{hit(s.b2b)}{p.next.b2b ? <span className="badge" style={{ marginLeft: 6 }}>Tonight</span> : null}</td>
              <td>{avg.toFixed(1)}</td>
              <td className="l" style={{ whiteSpace: 'nowrap' }}>{p.next.home ? 'vs ' : '@ '}{p.next.opp} · {nbaDay(p.next.date)}{p.next.b2b ? ' · B2B' : ''}</td>
            </tr>
          ))}
        </tbody>
      </table></div>
      {!rows.length && <div className="calNote">Nobody clears that bar for these filters. Loosen a filter above or press Reset.</div>}
      <div className="calNote">
        <b>How to read it.</b> Alt over is the highest alt number he hit at the rate you picked over his last 10. Matchup % is how much
        more or less the opponent gives up to his position than normal. Opp rank is where that puts the opponent among all teams for the stat you picked: #1 gives up the most to his position (G, F or C), #30 the fewest. Home / road is his record at tonight's kind of site, H2H is against this opponent, B2B is on the second night of a back to back. Rating blends L10, L20, site and H2H. On a back to back night his B2B record counts too and 3 points come off. Early in the season the last 20 reaches into last year.
        No sportsbook prices are used, so check the DraftKings price before you bet. Players listed Out and DNB players are left off.
      </div>
    </section>
  );
}
