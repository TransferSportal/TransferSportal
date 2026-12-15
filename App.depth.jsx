// ============ Second look (nba_depth.py) ============
// Chances, full-minutes record, the floor against the line, game-by-game history against tonight's opponent, and how
// that opponent defends play types and shot zones. Same rules as nba_depth.look(), so the site and the picks agree.
// Rows are [date, minutes, FGA, 3PA, FTA, points, rebounds, assists, threes made].
const DP_CSS = `
.dp{margin-top:12px;border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--sunk)}
.dp .dpH{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:700;letter-spacing:.6px;text-transform:uppercase;color:var(--ink2)}
.dp .dpV{font-size:11px;font-weight:800;letter-spacing:.5px;padding:3px 8px;border-radius:999px;border:1px solid var(--line)}
.dp .dpV.clean{color:var(--pos);border-color:var(--posLine);background:var(--posBg)}
.dp .dpV.caution{color:var(--gold);border-color:#6b5a1e;background:rgba(251,191,36,.08)}
.dp .dpV.drop{color:var(--neg,#ff6b6b);border-color:var(--negLine);background:var(--negBg)}
.dp .dpG{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px;margin-top:10px}
.dp .dpC{border:1px solid var(--line);border-radius:10px;padding:8px 10px;background:var(--paper)}
.dp .dpC b{display:block;font-family:var(--num);font-size:18px;color:var(--ink);font-variant-numeric:tabular-nums}
.dp .dpC span{font-size:11px;color:var(--ink2)}
.dp .dpR{font-size:13px;color:var(--ink2);margin-top:8px;line-height:1.5}
.dp .dpR b{color:var(--ink)}
.dp .dpF{color:var(--gold)}
.dp .dpGames{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.dp .dpGm{font-family:var(--num);font-size:12px;border:1px solid var(--line);border-radius:8px;padding:3px 7px;color:var(--ink)}
.dp .dpGm.hit{border-color:var(--posLine);color:var(--pos)}
.dp .dpGm i{font-style:normal;color:var(--ink2);margin-right:5px}
.dpLine{font-size:12px;color:var(--ink2);margin-top:4px}
.dpLine b.clean{color:var(--pos)}.dpLine b.caution{color:var(--gold)}.dpLine b.drop{color:var(--neg,#ff6b6b)}
`;
const DP_STAT = {
  pts: r => r[5], reb: r => r[6], ast: r => r[7], fg3: r => r[8],
  pra: r => r[5] + r[6] + r[7], pr: r => r[5] + r[6], pa: r => r[5] + r[7], ra: r => r[6] + r[7],
};
const DP_SHOT = { pts: 1, pra: 1, pr: 1, pa: 1, fg3: 1 };
const DP_PLAY = { 'ball-handler': 'pick-and-roll ball handlers', isolation: 'isolations', transition: 'transition', 'roll-man': 'roll men',
  'post-up': 'post-ups', 'spot-up': 'spot-up shooters', cut: 'cuts', 'hand-off': 'hand-offs',
  'zone:ra': 'shots at the rim', 'zone:paint': 'paint shots', 'zone:mid': 'mid-range', 'zone:c3': 'corner threes',
  'zone:lc3': 'left corner threes', 'zone:rc3': 'right corner threes', 'zone:ab3': 'above-the-break threes' };

function depthOf(pid) {
  try { return (((window.__TS_DATA || {}).nba_depth || {}).players || {})[String(pid)] || null; } catch (e) { return null; }
}
function depthLook(d, stat, line) {
  const f = DP_STAT[stat];
  if (!d || !f || !d.rows || !d.rows.length || !isFinite(line)) return null;
  const need = line % 1 ? Math.round(line + 0.5) : line;
  const fv = d.rows.filter(r => r[1] >= d.full_min).map(f);
  if (!fv.length) return null;
  const rec = (v, n) => { const s = v.slice(-n); return [s.filter(x => x >= need).length, s.length]; };
  const h = d.h2h || [];
  const o = { need, full10: rec(fv, 10), full20: rec(fv, 20), floor10: Math.min(...fv.slice(-10)),
    h2h: [h.filter(r => f(r) >= need).length, h.length], flags: [] };
  o.cushion = o.floor10 - need;
  if (o.cushion < 0) o.flags.push('missed in a full-minutes game in his last 10');
  else if (o.cushion === 0) o.flags.push('no cushion: landed exactly on the line in his last 10');
  if ((d.short10 || 0) >= 2) o.flags.push('minutes risk: 2+ short games in his last 10');
  if (h.length >= 3 && o.h2h[0] / h.length < 0.6) o.flags.push('weak history against this opponent');
  const c = d.chances || {}, l5 = c.l5 || {}, se = c.season || {};
  if (DP_SHOT[stat] && l5.fga != null && se.fga && l5.fga < 0.85 * se.fga) o.flags.push('shot attempts falling');
  if (l5.min != null && se.min && l5.min < 0.9 * se.min) o.flags.push('minutes falling');
  o.verdict = o.flags.length >= 2 ? 'drop' : (o.flags.length ? 'caution' : 'clean');
  return o;
}
const DP_WORD = { clean: 'Clean', caution: 'Caution', drop: 'Drop' };

// One line under a pick: verdict and the strongest true fact.
function SecondLookLine({ pid, stat, line }) {
  const d = depthOf(pid), o = depthLook(d, stat, line);
  if (!o) return null;
  return (
    <div className="dpLine">
      <style>{DP_CSS}</style>
      Second look: <b className={o.verdict}>{DP_WORD[o.verdict]}</b>. {o.full10[0]} of his last {o.full10[1]} full-minutes games, worst {o.floor10}.
      {o.h2h[1] > 0 ? ' ' + o.h2h[0] + ' of ' + o.h2h[1] + ' against ' + d.opp + '.' : ''}
      {o.flags.length > 0 ? ' Flag: ' + o.flags.join('; ') + '.' : ' No flags.'}
    </div>
  );
}

// The full block on the Research Center card.
function SecondLook({ pid, stat, L }) {
  const d = depthOf(pid);
  if (!d) return null;
  const o = depthLook(d, stat, L);
  const f = DP_STAT[stat], c = d.chances || {}, l5 = c.l5 || {}, l10 = c.l10 || {}, se = c.season || {};
  const per30 = n => { const s = d.rows.slice(-n), m = s.reduce((a, r) => a + r[1], 0); return m && f ? (30 * s.reduce((a, r) => a + f(r), 0) / m).toFixed(1) : '—'; };
  const df = d.def || {}, name = k => DP_PLAY[k] || k;
  const h = (d.h2h || []).slice(-8);
  return (
    <div className="dp">
      <style>{DP_CSS}</style>
      <div className="dpH">Second look{o && <span className={'dpV ' + o.verdict}>{DP_WORD[o.verdict]}</span>}</div>
      {o && (
        <div className="dpG">
          <div className="dpC"><b>{o.full10[0]}/{o.full10[1]}</b><span>last 10 full-minutes games at {o.need}+</span></div>
          <div className="dpC"><b>{o.full20[0]}/{o.full20[1]}</b><span>last 20 full-minutes games</span></div>
          <div className="dpC"><b>{o.floor10}</b><span>worst of his last 10 ({o.cushion >= 0 ? '+' : ''}{o.cushion} against the line)</span></div>
          <div className="dpC"><b>{o.h2h[1] ? o.h2h[0] + '/' + o.h2h[1] : '—'}</b><span>against {d.opp}, this season and last</span></div>
        </div>
      )}
      <div className="dpR"><b>Chances.</b> Shots {l5.fga} last 5, {l10.fga} last 10, {se.fga} season. Threes attempted {l5.tpa}, {l10.tpa}, {se.tpa}. Free throws {l5.fta}, {l10.fta}, {se.fta}. Per 30 minutes: {per30(5)} last 5, {per30(10)} last 10, {per30(999)} season.</div>
      <div className="dpR"><b>Minutes.</b> Normal {d.normal_min}. A full game is {d.full_min} or more. Short games in his last 10: {d.short10}. Last 5 average {l5.min}, season {se.min}.</div>
      {h.length > 0 && f && (
        <div className="dpR"><b>Against {d.opp}, game by game.</b>
          <div className="dpGames">{h.map((r, i) => <span key={i} className={'dpGm' + (o && f(r) >= o.need ? ' hit' : '')}><i>{r[0].slice(5)}</i>{f(r)}</span>)}</div>
        </div>
      )}
      {(df.soft || df.tough) && (
        <div className="dpR"><b>{d.opp} defense.</b>
          {df.soft && df.soft.length > 0 ? ' Soft against ' + df.soft.map(name).join(', ') + '.' : ' No soft spots by play type or zone.'}
          {df.tough && df.tough.length > 0 ? ' Tough against ' + df.tough.map(name).join(', ') + '.' : ''}
        </div>
      )}
      {o && o.flags.length > 0 && <div className="dpR dpF">Flags: {o.flags.join('; ')}.</div>}
    </div>
  );
}
