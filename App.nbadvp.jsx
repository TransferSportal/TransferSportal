// ============ NBA Defense vs Position ============
//
// What the top players at each position group average against each defense, from the
// per game allowances nba_model.py builds (DATA.nba_games.allow). Values are pulled toward
// the league average when a team has few games against a group, so a thin sample cannot
// make a defense look softer or tougher than it is. Rank 1 is the softest defense.
// Green is soft, red is tough. Each row also shows the team's next game.

const NDVP_COLS = [['pts', 'PTS'], ['reb', 'REB'], ['ast', 'AST'], ['fg3', '3PM'], ['pra', 'PRA']];
const NDVP_GRP = [['G', 'Guards'], ['F', 'Forwards'], ['C', 'Centers']];

function NbaDvp({ DATA }) {
  const G = DATA.nba_games;
  const A = G && G.allow && G.allow.teams ? G.allow : null;
  const [grp, setGrp] = useState('G');
  const [sk, setSk] = useState('team');
  const [desc, setDesc] = useState(false);
  const [mode, setMode] = useState('cards');
  if (!A) {
    return (
      <section className="view on">
        <h2 className="tsH">Defense vs Position</h2>
        <div className="empty">Waiting for the allowance build. It fills in on the next daily run.</div>
      </section>
    );
  }
  if (mode === 'cards') return <NbaDvpCards DATA={DATA} A={A} G={G} mode={mode} setMode={setMode} />;
  const val = (t, k) => {
    const x = A.teams[t] && A.teams[t][grp];
    if (!x) return null;
    if (k === 'pra') return x.pts != null && x.reb != null && x.ast != null ? x.pts + x.reb + x.ast : null;
    return x[k] != null ? x[k] : null;
  };
  const teams = Object.keys(A.teams).filter(t => MU_TEAMS[t] && val(t, 'pts') != null);
  const n = teams.length;
  const rank = {};
  NDVP_COLS.forEach(([k]) => {
    const s = teams.slice().sort((a, b) => val(b, k) - val(a, k));
    rank[k] = {};
    s.forEach((t, i) => { rank[k][t] = i + 1; });
  });
  const lg = k => {
    const L = A.league && A.league[grp];
    if (!L) return null;
    return k === 'pra' ? L.pts + L.reb + L.ast : L[k];
  };
  // each team's next game: the earliest day on the schedule
  const games = (G.games || []).slice();
  const day = games.length ? games.map(g => g.day).sort()[0] : null;
  const nxt = {};
  games.filter(g => g.day === day).forEach(g => { nxt[g.home] = ['vs', g.away]; nxt[g.away] = ['@', g.home]; });
  const dayTxt = day ? new Date(day + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }) : '';
  const nick = t => (muTeam(t)[1] || t);
  const rows = teams.slice().sort((a, b) => {
    const r = sk === 'team' ? nick(a).localeCompare(nick(b)) : val(a, sk) - val(b, sk);
    return desc ? -r : r;
  });
  const pick = k => { if (k === sk) setDesc(!desc); else { setSk(k); setDesc(k !== 'team'); } };
  const arrow = k => (sk === k ? (desc ? ' ▼' : ' ▲') : '');
  const cols = { gridTemplateColumns: 'minmax(150px,1.5fr) repeat(5,minmax(70px,1fr))' };
  const gname = (NDVP_GRP.find(x => x[0] === grp) || [])[1];
  return (
    <section className="view on dvp">
      <style>{DVP_CSS}</style>
      <div className="dvpHead">
        <div>
          <h2 className="tsH" style={{ margin: 0 }}>Defense vs Position</h2>
          {dayTxt ? <div className="dvpWk">Games {dayTxt}</div> : null}
        </div>
        <div className="dvpKey">
          <div className="dvpBar" />
          <div className="dvpKeyL"><i>TOUGH</i><i>SOFT</i></div>
        </div>
      </div>
      <SegBar v={mode} set={setMode} items={NDVP_MODES} />
      <SegBar v={grp} set={setGrp} items={NDVP_GRP} />
      <div className="dvpScroll">
        <div className="dvpGrid">
          <div className="dvpRow" style={cols}>
            <div className={'dvpHd l' + (sk === 'team' ? ' on' : '')} onClick={() => pick('team')}>TEAM{arrow('team')}</div>
            {NDVP_COLS.map(([k, lab]) => <div key={k} className={'dvpHd' + (sk === k ? ' on' : '')} onClick={() => pick(k)}>{lab}{arrow(k)}</div>)}
          </div>
          {rows.map(t => (
            <div className="dvpRow" style={cols} key={t}>
              <div className="dvpTeam">
                <MuLogo t={t} size={30} />
                <div style={{ minWidth: 0 }}>
                  <b>{nick(t)}</b>
                  {nxt[t] ? <span className="o">{nxt[t][0]} {nxt[t][1]}</span> : <span className="o">&nbsp;</span>}
                </div>
              </div>
              {NDVP_COLS.map(([k]) => {
                const v = val(t, k), L = lg(k);
                return (
                  <div key={k} className="dvpCell" style={{ background: dvpColor(rank[k][t], n) }}
                    title={L ? (v >= L ? '+' : '') + ((v / L - 1) * 100).toFixed(1) + '% vs league average' : ''}>
                    <b>{v.toFixed(1)}</b>
                    <i>#{rank[k][t]}</i>
                  </div>
                );
              })}
            </div>
          ))}
        </div>
      </div>
      <div className="dvpFoot">
        <span>Average per player game for the top {A.players_sampled} players, shown for {gname ? gname.toLowerCase() : ''}. Pulled toward the league average on thin samples. Rank 1 is the softest defense. Tap a column to sort.</span>
        <span>{dayTxt ? 'Next game under each team' : ''}</span>
      </div>
    </section>
  );
}


// ---- Matchup cards: one clean card per game --------------------------------------------
const NDVP_MODES = [['cards', 'Matchups'], ['table', 'All teams']];
const NDVP_ST = [['pts', 'Points'], ['reb', 'Rebounds'], ['ast', 'Assists'], ['fg3', 'Threes']];
const NDVP_GN = { G: 'guards', F: 'forwards', C: 'centers' };
function ndvpOrd(n) {
  const s = ['th', 'st', 'nd', 'rd'], v = n % 100;
  return n + (s[(v - 20) % 10] || s[v] || s[0]);
}

const NDVP_CARD_CSS = `
.ndWrap{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px;margin-top:18px}
.dvp .dvpWk{margin:4px 0 14px}
.ndGame{background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:16px;padding:14px 14px 10px}
.ndHead{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:8px;padding:2px 2px 12px;border-bottom:1px solid var(--line)}
.ndTm{display:flex;align-items:center;gap:8px;min-width:0}
.ndTm.r{justify-content:flex-end;text-align:right}
.ndTm b{font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;font-size:21px;letter-spacing:.02em;line-height:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ndAt{display:flex;flex-direction:column;align-items:center;gap:3px}
.ndAt span{font-family:var(--num);font-size:10px;letter-spacing:.14em;color:var(--ink3)}
.ndAt em{font-style:normal;font-family:var(--num);font-size:10px;color:var(--ink2);white-space:nowrap}
.ndBlock{padding-top:12px}
.ndTitle{display:flex;align-items:center;gap:8px;font-family:var(--num);font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink2);margin:0 2px 8px}
.ndTitle i{flex:1;height:1px;background:var(--line2)}
.ndRow{display:grid;grid-template-columns:62px 1fr auto;align-items:center;gap:12px;padding:9px 10px;margin-bottom:6px;border-radius:10px;background:rgba(0,0,0,.28);border:1px solid var(--line2)}
.ndRank{display:flex;flex-direction:column;align-items:center;justify-content:center;height:46px;border-radius:8px}
.ndRank b{font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;font-size:24px;line-height:1}
.ndRank i{font-style:normal;font-family:var(--num);font-size:8.5px;letter-spacing:.1em;margin-top:2px}
.ndRow.soft .ndRank{background:var(--posBg);color:var(--pos);box-shadow:inset 0 0 0 1px var(--posLine)}
.ndRow.tough .ndRank{background:var(--negBg);color:var(--neg);box-shadow:inset 0 0 0 1px var(--negLine)}
.ndMid{min-width:0;display:flex;flex-direction:column;gap:3px}
.ndMid b{font-size:14.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ndMid span{font-size:11.5px;color:var(--ink3)}
.ndVal{text-align:right}
.ndVal b{display:block;font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;font-size:28px;line-height:1}
.ndVal i{font-style:normal;font-family:var(--num);font-size:9.5px;color:var(--ink3)}
.ndNone{font-size:12px;color:var(--ink3);padding:8px 4px 12px}
@media(max-width:420px){.ndWrap{grid-template-columns:1fr}.ndTm b{font-size:20px}}
`;

function NbaDvpCards({ DATA, A, G, mode, setMode }) {
  const days = Array.from(new Set((G.games || []).map(g => g.day))).sort().slice(0, 4);
  const [day, setDay] = useState(days[0] || null);
  const teams = Object.keys(A.teams).filter(t => MU_TEAMS[t]);
  const n = teams.length;
  // rank 1 is the defense that gives up the most of that stat to that position group
  const rank = {};
  NDVP_GRP.forEach(([gk]) => {
    rank[gk] = {};
    NDVP_ST.forEach(([sk]) => {
      const s = teams.filter(t => A.teams[t][gk] && A.teams[t][gk][sk] != null)
        .sort((a, b) => A.teams[b][gk][sk] - A.teams[a][gk][sk]);
      rank[gk][sk] = {};
      s.forEach((t, i) => { rank[gk][sk][t] = i + 1; });
    });
  });
  const flags = (DATA.daily && DATA.daily.nba && DATA.daily.nba.flags) || [];
  const out = new Set(flags.filter(f => f.status === 'Out' || f.status === 'Doubtful').map(f => f.player));
  const players = (DATA.nba && DATA.nba.players) || [];
  // the opposing offense's best available player at that position group, by projection
  const star = (team, gk, sk) => {
    let best = null;
    players.forEach(p => {
      if (p.team !== team || p.grp !== gk || out.has(p.name)) return;
      if (p.avail != null && p.avail < 0.5) return;
      if (!p.proj || p.proj[sk] == null) return;
      if (!best || p.proj[sk] > best.proj[sk]) best = p;
    });
    return best;
  };
  // the three spots where a defense sits closest to either end of the league, one per stat
  const rowsFor = (d, o) => {
    const cand = [];
    NDVP_GRP.forEach(([gk]) => NDVP_ST.forEach(([sk, sl]) => {
      const r = rank[gk][sk][d], x = A.teams[d][gk];
      if (!r || !x) return;
      cand.push({ gk, sk, sl, r, dev: Math.min(r, n + 1 - r), v: x[sk], soft: r <= n / 2 });
    }));
    cand.sort((a, b) => a.dev - b.dev);
    const picked = [], seen = {}, per = {};
    cand.forEach(c => {
      if (picked.length >= 3 || c.dev > 8 || seen[c.sk] || (per[c.gk] || 0) >= 2) return;
      picked.push(c); seen[c.sk] = 1; per[c.gk] = (per[c.gk] || 0) + 1;
    });
    return picked.map(c => Object.assign({}, c, { p: star(o, c.gk, c.sk) }));
  };
  const nick = t => (muTeam(t)[1] || t);
  const dayLab = d => new Date(d + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
  const tip = g => new Date(g.date).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', timeZone: 'America/New_York' }) + ' ET';
  const games = (G.games || []).filter(g => g.day === day).sort((a, b) => a.date.localeCompare(b.date));
  const block = (d, o) => {
    const rows = rowsFor(d, o);
    return (
      <div className="ndBlock">
        <div className="ndTitle">{nick(d)} allow<i /></div>
        {rows.length === 0 ? <div className="ndNone">Nothing near either end of the league here.</div> : rows.map((c, i) => (
          <div key={i} className={'ndRow ' + (c.soft ? 'soft' : 'tough')}>
            <div className="ndRank"><b>{ndvpOrd(c.soft ? c.r : n + 1 - c.r)}</b><i>{c.soft ? 'MOST' : 'FEWEST'}</i></div>
            <div className="ndMid">
              <b>{c.p ? c.p.name : 'Opposing ' + NDVP_GN[c.gk]}</b>
              <span>{c.sl} allowed to {NDVP_GN[c.gk]}</span>
            </div>
            <div className="ndVal"><b>{c.v.toFixed(1)}</b><i>PER GAME</i></div>
          </div>
        ))}
      </div>
    );
  };
  return (
    <section className="view on dvp">
      <style>{NDVP_CARD_CSS}</style>
      <div className="dvpHead">
        <div>
          <h2 className="tsH" style={{ margin: 0 }}>Defense vs Position</h2>
          <div className="dvpWk">Green: a defense that gives up the most. Red: one that gives up the fewest.</div>
        </div>
      </div>
      <SegBar v={mode} set={setMode} items={NDVP_MODES} />
      {days.length > 1 ? <SegBar v={day} set={setDay} items={days.map(d => [d, dayLab(d)])} /> : null}
      <div className="ndWrap">
        {games.map(g => (
          <div className="ndGame" key={g.away + g.home}>
            <div className="ndHead">
              <div className="ndTm"><MuLogo t={g.away} size={30} /><b>{nick(g.away)}</b></div>
              <div className="ndAt"><span>AT</span><em>{tip(g)}</em></div>
              <div className="ndTm r"><b>{nick(g.home)}</b><MuLogo t={g.home} size={30} /></div>
            </div>
            {block(g.away, g.home)}
            {block(g.home, g.away)}
          </div>
        ))}
      </div>
      {games.length === 0 ? <div className="empty">No games on the schedule for this day.</div> : null}
      <div className="dvpFoot">
        <span>Per game allowed to the top {A.players_sampled} players at each position group, pulled toward the league average on thin samples. The name is the opposing team's best available player at that group by projection. Out and doubtful players are skipped.</span>
      </div>
    </section>
  );
}
