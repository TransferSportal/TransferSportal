// ============ NFL Cheatsheets ============
//
// The same layout as the NBA sheet. One row per player for the stat picked: the highest alt number he cleared
// often enough over his last 10, then the matchup and his splits at that number. No sportsbook prices are used.

const FS_STATS = [['py', 'Pass yds'], ['ptd', 'Pass TD'], ['pc', 'Cmp'], ['pa', 'Att'], ['ry', 'Rec yds'], ['rc', 'Rec'], ['ruy', 'Rush yds'], ['ra', 'Carries'], ['rr', 'Rush+rec'], ['pr', 'Pass+rush'], ['td', 'TD']];

// Opponent's change against the position, in percent, and its rank. 1 gives up the most.
function fsMatchup(P, p, stat) {
  const all = P.allow || {};
  const val = t => all[t] && all[t][p.pos] && all[t][p.pos][stat];
  const list = Object.keys(all).map(val).filter(v => v != null);
  const mine = val(p.opp);
  if (mine == null || !list.length) return { mu: null, rk: null };
  const avg = list.reduce((a, v) => a + v, 0) / list.length;
  return { mu: avg ? (mine / avg - 1) * 100 : null, rk: [1 + list.filter(v => v > mine).length, list.length] };
}

// 0 to 100. Hit rates first, small splits pulled toward the last 10, then up to 8 points either way for the
// matchup, and 4 off for passing and catching in a windy outdoor game.
function fsScore(a, l5, s, mu, windy) {
  const base = a[0] / a[1];
  const adj = x => (x[0] + 4 * base) / (x[1] + 4);
  const parts = [[base, 35], [l5[0] / l5[1], 20], [adj(s.venue), 20], [adj(s.roof), 15], [adj(s.h2h), 10]];
  const v = parts.reduce((t, x) => t + x[0] * x[1], 0) / 100;
  const m = mu == null ? 0 : Math.max(-8, Math.min(8, mu * 0.3));
  return Math.max(0, Math.min(100, Math.round(v * 100 + m - (windy ? 4 : 0))));
}

function NflSheets({ DATA }) {
  const P = DATA.props;
  const [stat, setStat] = useState('ry');
  const [min, setMin] = useState(0.8);
  const [day, setDay] = useState('all');
  const [sort, setSort] = useState('score');
  const [desc, setDesc] = useState(true);
  const [q, setQ] = useState('');
  const [open, setOpen] = useState(null);
  const tap = k => { if (k === sort) setDesc(v => !v); else { setSort(k); setDesc(true); } };
  const m = ALT_M.find(x => x.k === stat);

  const dayOf = useMemo(() => {
    const o = {};
    ((DATA.games) || []).forEach(g => { o[g.home] = g.day; o[g.away] = g.day; });
    return o;
  }, [DATA.games]);

  const rows = useMemo(() => {
    if (!P) return [];
    const out = [];
    for (const p of P.players) {
      if (!m.pos.includes(p.pos) || p.st === 'Out' || p.st === 'Doubtful') continue;
      if (day !== 'all' && dayOf[p.tm] !== day) continue;
      if (q && !(p.n + ' ' + p.tm).toLowerCase().includes(q.toLowerCase())) continue;
      const add = r => r.slice(0, 15).concat([(r[9] || 0) + (r[7] || 0), r[15]]);
      const h = (p.hist || p.g || []).map(add);
      const val = r => r[m.ix];
      const l10 = h.slice(-10).map(val), l5 = l10.slice(-5);
      if (l10.length < 6) continue;
      const avg = l10.reduce((a, v) => a + v, 0) / l10.length;
      let T;
      if (stat === 'td') T = pmRate(l10, 1)[0] / l10.length >= 0.4 ? 1 : null;
      else {
        const low = { py: [150], ry: [10, 15, 25], rc: [1], ruy: [10, 15], rr: [15, 20], ra: [4, 6], pc: [14], pa: [20], pr: [175] }[stat] || [];
        T = low.concat(m.rungs).filter(t => t >= avg * 0.6 && pmRate(l10, t)[0] / l10.length >= min).pop();
      }
      if (T == null) continue;
      const rate = list => pmRate(list.map(val), T);
      const s = {
        venue: rate(h.filter(r => r[3] === p.h).slice(-10)),
        roof: rate(p.in == null ? [] : h.filter(r => r[16] === p.in).slice(-10)),
        h2h: rate(h.filter(r => r[2] === p.opp).slice(-6)),
      };
      const a = pmRate(l10, T), b = pmRate(l5, T), mx = fsMatchup(P, p, stat);
      const windy = !!p.wind && ['py', 'ptd', 'pc', 'pa', 'ry', 'rc', 'pr'].includes(stat);
      out.push({ p, T, avg, a, b, s, mu: mx.mu, rk: mx.rk, score: fsScore(a, b, s, mx.mu, windy), full: { ...p, g: h.slice(-12) } });
    }
    const r = x => (x[1] ? x[0] / x[1] : -1);
    const key = { mu: x => (x.mu == null ? -999 : x.mu), rank: x => (x.rk ? -x.rk[0] : -99), score: x => x.score, l5: x => r(x.b), l10: x => r(x.a), loc: x => r(x.s.venue), roof: x => r(x.s.roof), h2h: x => r(x.s.h2h), avg: x => x.avg }[sort];
    const dir = desc ? 1 : -1;
    return out.sort((x, y) => dir * (key(y) - key(x)) || y.score - x.score || y.avg - x.avg);
  }, [P, stat, min, day, sort, desc, q, dayOf]);

  if (!P) return <section className="view on"><div className="calNote">NFL prop data has not been built yet.</div></section>;
  const seg = (v, set, items) => (
    <div className="seg" style={{ flexWrap: 'wrap' }}>{items.map(([k, l]) => <button key={k} className={v === k ? 'on' : ''} onClick={() => set(k)}>{l}</button>)}</div>
  );
  const th = (k, label) => <th style={{ cursor: 'pointer' }} onClick={() => tap(k)}>{label}{sort === k ? (desc ? ' ▼' : ' ▲') : ''}</th>;
  const hit = a => (a[1] ? a[0] + '/' + a[1] : '—');
  const days = Array.from(new Set(P.players.map(p => dayOf[p.tm]).filter(Boolean))).sort();
  const dayText = k => new Date(k + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'short', month: 'numeric', day: 'numeric' });
  return (
    <section className="view on">
      <div className="bar" style={{ flexWrap: 'wrap', gap: 8 }}>
        {seg(stat, k => { setStat(k); setOpen(null); }, FS_STATS)}
        {stat !== 'td' && seg(min, setMin, [[0.7, '70%+'], [0.8, '80%+'], [0.9, '90%+'], [1, '100%']])}
        {seg(day, setDay, days.map(k => [k, dayText(k)]).concat([['all', 'All']]))}
        <input className="find" placeholder="Search player or team" value={q} onChange={e => setQ(e.target.value)} />
      </div>
      {open && <PropDetail key={open.p.n + stat} p={open.p} m={m} T0={open.T} onClose={() => setOpen(null)} />}
      <div className="tblWrap" style={{ overflowX: 'auto' }}><table>
        <thead><tr>
          <th className="l">Player</th><th>Alt over</th>
          {th('mu', 'Matchup %')}{th('rank', 'Opp rank vs pos')}{th('score', 'Rating')}{th('l5', 'L5')}{th('l10', 'L10')}
          {th('loc', 'Home / road')}{th('roof', 'Indoor / outdoor')}{th('h2h', 'H2H')}{th('avg', 'L10 avg')}
          <th className="l">Next</th>
        </tr></thead>
        <tbody>
          {rows.map(({ p, T, avg, a, b, s, mu, rk, score, full }) => (
            <tr key={p.n + p.tm} style={{ cursor: 'pointer' }} onClick={() => setOpen({ p: full, T })}>
              <td className="l" style={{ whiteSpace: 'nowrap' }}><span style={{ marginRight: 8 }}><Face name={p.n} team={p.tm} size={26} /></span><b>{p.n}</b> {p.tm}{p.st ? <span className="badge" style={{ marginLeft: 6 }}>{p.st}</span> : null}</td>
              <td><b>{stat === 'td' ? 'Scores' : T + '+'}</b></td>
              <td>{mu == null ? '—' : <b className={mu >= 5 ? 'up' : mu <= -5 ? 'down' : ''}>{(mu > 0 ? '+' : '') + mu.toFixed(1) + '%'}</b>}</td>
              <td style={{ whiteSpace: 'nowrap' }}>{rk ? <b className={rk[0] <= 10 ? 'up' : rk[0] > rk[1] - 10 ? 'down' : ''}>#{rk[0]} vs {p.pos}</b> : '—'}</td>
              <td><b>{score}</b></td>
              <td>{hit(b)}</td>
              <td>{hit(a)}</td>
              <td style={{ whiteSpace: 'nowrap' }}>{hit(s.venue)} {p.h ? 'home' : 'road'}</td>
              <td style={{ whiteSpace: 'nowrap' }}>{hit(s.roof)} {p.in == null ? '' : p.in ? 'indoor' : 'outdoor'}{p.wind ? <span className="badge" style={{ marginLeft: 6, color: 'var(--warn)' }}>Windy</span> : null}</td>
              <td>{hit(s.h2h)}</td>
              <td>{avg.toFixed(1)}</td>
              <td className="l" style={{ whiteSpace: 'nowrap' }}>{p.h ? 'vs ' : '@ '}{p.opp}{dayOf[p.tm] ? ' · ' + dayText(dayOf[p.tm]) : ''}</td>
            </tr>
          ))}
        </tbody>
      </table></div>
      {!rows.length && <div className="calNote">Nobody clears that bar for these filters.</div>}
      <div className="calNote">
        <b>How to read it.</b> Tap a column heading to sort, and tap a player to see his bars and type in the DraftKings number. Alt over is the highest alt number he hit at the rate you picked over his last 10.
        Matchup % is how much more or less the opponent gives up to his position than average this season. Opp rank: #1 gives up the most, #32 the fewest. Home / road and Indoor / outdoor are his last 10 games in tonight's kind of setting. H2H is against this opponent.
        Rating blends L10, L5, site, roof and H2H, then moves up to 8 points for the matchup, with 4 off for passing and catching in wind. Early splits can reach into last season. {P.week}, through {P.through}.
        No sportsbook prices are used, so check the DraftKings price before you bet. Players listed Out or Doubtful are left off.
      </div>
    </section>
  );
}
