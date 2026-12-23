// ============ What's working: which posts reach people, which posted picks pay ============
// Data: growth.json, built by growth_score.py. Lives in the Bankroll menu, so the public copy drops it.
function GrowthTab({ DATA }) {
  const G = DATA.growth;
  if (!G) return <div className="dbNote">Waiting for the first read. This updates every Sunday night.</div>;
  const A = G.account || {}, B = G.best || {}, P = B.priced || {}, L = G.ladder || {};
  const na = v => v == null ? 'Not tracked yet' : v.toLocaleString('en-US');
  const pct = v => v == null ? '' : Math.round(v * 100) + '%';
  const day = s => s ? new Date(s + 'T12:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : '';
  const top = Math.max(1, ...G.types.map(t => t.reach || 0));
  const src = A.signup_sources ? Object.keys(A.signup_sources).sort((a, b) => A.signup_sources[b] - A.signup_sources[a]) : [];
  const steps = [['Profile visits', A.profile_visits], ['Followers now', A.followers], ['Taps on your link', A.link_taps], ['Email sign-ups', A.signups]];
  return (
    <div className="hm"><div className="hmBody" style={{ paddingTop: 0 }}>
      <h2>From visit to buyer</h2>
      <p className="lead">Views do not pay. This is where people drop off, {day(A.since)} to {day(A.until)}.</p>
      <div className="hmRec">{steps.map(([l, v]) => <div key={l}><span>{l}</span><b style={v == null ? { fontSize: 18 } : null}>{na(v)}</b></div>)}</div>
      {src.length ? <p className="lead">Sign-ups came from: {src.map(k => k + ' ' + A.signup_sources[k]).join(', ')}.</p> : null}
      <h2>Which posts reach people</h2>
      <p className="lead">Average accounts reached per post. Make more of the top one.</p>
      {G.types.map(t => (
        <div key={t.name} style={{ margin: '0 0 14px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', gap: 12 }}><b>{t.name}</b><b>{t.reach == null ? 'n/a' : t.reach}</b></div>
          <div style={{ height: 8, background: 'var(--line)', borderRadius: 4, margin: '5px 0' }}><div style={{ height: 8, borderRadius: 4, background: 'var(--pos)', width: Math.round(100 * (t.reach || 0) / top) + '%' }} /></div>
          <div className="dbNote">{t.n} {t.n === 1 ? 'post' : 'posts'}, {t.kept} shared or saved</div>
        </div>
      ))}
      <p className="lead">{G.formats.map(f => f.name + ' average ' + f.reach + ' reached').join('. ')}.</p>
      <h2>Which posted picks pay</h2>
      <p className="lead">Graded picks from the page only. The price decides whether a good record makes money.</p>
      <div className="hmRec">
        <div><span>Best 5, every posted pick</span><b>{B.w}-{B.l}</b><span>Win or loss, nothing dropped.</span></div>
        <div><span>Best 5, posted with a DraftKings price</span><b>{P.w}-{P.l}</b><span>{P.units >= 0 ? 'Up ' : 'Down '}{Math.abs(P.units || 0)} units at 1 unit each. Won {pct(P.rate)}, needed about {pct(P.need)} to break even.</span></div>
        <div><span>Ladder rungs</span><b>{L.cashed}-{L.missed}</b><span>{L.attempts} attempts. Best run: {L.best_run} in a row.</span></div>
      </div>
      <p className="lead">{(P.w || 0) + (P.l || 0) < 100 ? 'Fewer than 100 priced picks so far, so this can still be luck.' : 'Over 100 priced picks, so this record carries real weight.'} Updated {day(G.updated)}.</p>
    </div></div>
  );
}
