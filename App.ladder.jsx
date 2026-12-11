// ============ The Ladder ============
// A doubling ladder of parlays. Each rung is one parlay of at most 5 overs that pays at least double the stake:
// $10 -> $20 -> $40 and so on for 10 rungs. The model picks the legs from today's pool (nba_picks.py, "pool"):
// every leg carries a real DraftKings price and a modest win chance. This page finds the combination of 1 to 5 legs,
// one per player and at most 2 per game, that pays at least 2.0x with the highest chance of hitting.
// Saved to the "ladder" collection (doc "state_" + owner). A placed rung is also saved as a parlay in "bets",
// so the Bet tracker and the daily grading runs see it like any other ticket.
const LAD_RUNGS = 10;
const LAD_MAX_LEGS = 5;
const LAD_CSS = `
.ladRoot .rcMain{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;min-width:0}
.ladRoot .rcName{font-size:17px;font-weight:700;letter-spacing:-.2px}
.ladRoot .rcSub{font-size:13px;color:var(--ink2);margin-top:3px;line-height:1.45}
.ladRoot .calcOut{border-top:1px solid var(--line);padding-top:10px;font-size:14px}
.ladRoot .calcOut div{display:flex;justify-content:space-between;gap:10px;padding:3px 0}
.ladRoot .calcOut span{color:var(--ink2)}
.ladRoot .calcOut b{font-variant-numeric:tabular-nums;text-align:right}
.ladTop{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 4px}
.ladStep{flex:1 1 52px;min-width:52px;border:1px solid var(--line);border-radius:9px;padding:6px 4px;text-align:center;font-size:12px;color:var(--ink2);background:var(--card)}
.ladStep b{display:block;font-size:14px;color:var(--ink);font-variant-numeric:tabular-nums}
.ladStep.done{border-color:var(--pos);background:var(--posBg)}.ladStep.done b{color:var(--pos)}
.ladStep.now{border-color:var(--ink);box-shadow:0 0 0 1px var(--ink) inset}
.ladLeg{display:flex;gap:10px;align-items:baseline;justify-content:space-between;padding:9px 0;border-top:1px solid var(--line)}
.ladLeg:first-of-type{border-top:0}
.ladLeg .nm{font-weight:700;font-size:15px}.ladLeg .sub{font-size:12px;color:var(--ink2);margin-top:2px}
.ladLeg .rt{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums;font-size:14px}.ladLeg .rt span{display:block;font-size:12px;color:var(--ink2)}
.ladBtn{appearance:none;cursor:pointer;border-radius:10px;padding:9px 16px;font-size:13px;font-weight:700;border:1px solid var(--ink);background:var(--ink);color:#0d0f12}
.ladBtn.ghost{background:transparent;color:var(--ink);border-color:var(--line2)}
.ladBtn:disabled{opacity:.5;cursor:default}
.ladIn{background:var(--bg2);border:1px solid var(--line2);border-radius:8px;padding:8px;color:var(--ink);font-size:16px;width:96px}
.ladTab{appearance:none;cursor:pointer;border-radius:8px;padding:5px 11px;font-size:12px;font-weight:700;border:1px solid var(--line2);background:transparent;color:var(--ink2)}
.ladTab.on{border-color:var(--ink);color:var(--ink)}
.ladNote{font-size:13px;color:var(--ink2);line-height:1.5;margin:8px 0 0}
.ladTbl{width:100%;border-collapse:collapse;font-size:13px}
.ladTbl th{text-align:left;color:var(--ink2);font-weight:600;padding:4px 6px;border-bottom:1px solid var(--line)}
.ladTbl td{padding:5px 6px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
.ladWrap{overflow-x:auto}
`;
const ladStat = { pts: 'points', reb: 'rebounds', fg3: 'threes', pra: 'pts+reb+ast', ast: 'assists' };
const ladLine = l => l.name + ' over ' + l.line + ' ' + (ladStat[l.stat] || l.stat);
const ladAm = d => (d >= 2 ? '+' + Math.round((d - 1) * 100) : '-' + Math.round(100 / (d - 1)));
const ladPct = x => (x * 100).toFixed(x < 0.1 ? 1 : 0) + '%';
const ladStake = (start, rung) => start * Math.pow(2, rung - 1);
const ladCash = n => '$' + (Math.round(n * 100) / 100).toLocaleString(undefined, { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 });

// The best 1 to 5 leg combinations that pay at least `target` times the stake, ranked by the chance they all hit.
function ladBuild(legs, target, nowMs) {
  const ok = (legs || []).filter(l => amDec(l.price) && Date.parse(l.tip) > nowMs).map(l => ({ ...l, dec: amDec(l.price) }));
  const byPlayer = {};
  ok.forEach(l => { (byPlayer[l.pid] = byPlayer[l.pid] || []).push(l); });
  const players = Object.values(byPlayer).map(a => {
    a.sort((x, y) => y.p - x.p);
    const keep = a.slice(0, 3);
    const hi = a.slice().sort((x, y) => y.dec - x.dec)[0];
    if (keep.indexOf(hi) < 0) keep.push(hi);
    return keep;
  }).sort((a, b) => b[0].p - a[0].p).slice(0, 12);
  const found = [];
  const walk = (i, pick, prod, pj, games) => {
    if (pick.length && prod >= target - 1e-9) { found.push({ legs: pick, dec: prod, p: pj }); return; }   // doubled: more legs only lower the chance
    if (pick.length === LAD_MAX_LEGS) return;
    for (let j = i; j < players.length; j++) {
      for (const l of players[j]) {
        const g = [l.team, l.opp].sort().join('@');
        if ((games[g] || 0) >= 2) continue;
        walk(j + 1, pick.concat([l]), prod * l.dec, pj * l.p, Object.assign({}, games, { [g]: (games[g] || 0) + 1 }));
      }
    }
  };
  walk(0, [], 1, 1, {});
  found.sort((a, b) => b.p - a.p || a.legs.length - b.legs.length);
  const out = [], seen = new Set();
  for (const f of found) {
    const key = f.legs.map(l => l.pid).sort().join(',');
    if (seen.has(key)) continue;
    seen.add(key); out.push(f);
    if (out.length === 3) break;
  }
  return { combos: out, usable: ok.length, players: players.length };
}

function useLadder() {
  const { db, ok, me, mine } = useBets();
  const [st, setSt] = useState(null);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    if (!db) return undefined;
    const off = db.collection('ladder').onSnapshot(
      q => { const d = q.docs.find(x => x.id === 'state_' + me); setSt(d ? d.data() : null); setReady(true); },
      () => setReady(true));
    return () => { try { off(); } catch (e) { /* closed */ } };
  }, [db, me]);
  const state = Object.assign({ start: 10, rung: 1, attempt: 1, current: null, history: [], done: false }, st || {});
  const save = async patch => {
    if (!db) return false;
    try { await db.collection('ladder').doc('state_' + me).set(Object.assign({}, state, patch, { owner: me })); return true; } catch (e) { return false; }
  };
  return { db, ok, me, mine, state, ready, save };
}

function Ladder({ DATA }) {
  const { db, ok, me, mine, state, ready, save } = useLadder();
  const P = DATA.nba_picks, pool = P && P.pool;
  const today = (P && P.today) || '';
  const [pick, setPick] = useState(0);
  const [stakeIn, setStakeIn] = useState('');
  const [startIn, setStartIn] = useState('');
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);
  const [showPool, setShowPool] = useState(false);
  const rung = state.rung, stake = ladStake(state.start, rung), goal = ladStake(state.start, LAD_RUNGS + 1);
  const fresh = !!(pool && pool.date === today);
  // Players used on a rung settled in the last 20 hours are left out, so back to back rungs do not stack on one game.
  const lastH = state.history[state.history.length - 1];
  const skip = useMemo(() => (lastH && Date.now() - Date.parse(lastH.at) < 20 * 3600 * 1000 ? (lastH.legs || []).map(l => l.pid).filter(Boolean) : []), [lastH]);
  const build = useMemo(() => (fresh ? ladBuild((pool.legs || []).filter(l => skip.indexOf(l.pid) < 0), 2, Date.now()) : { combos: [], usable: 0, players: 0 }), [fresh, pool, skip]);
  const combo = build.combos[Math.min(pick, Math.max(0, build.combos.length - 1))];
  const cur = state.current;
  const live = cur && mine.find(b => b.id === cur.betId);
  const liveState = live ? betState(live) : null;
  const profit = state.history.reduce((s, h) => s + (h.payout || 0) - h.stake, 0) + 0;
  const pr = combo ? combo.p : 0.5;
  const left = LAD_RUNGS - rung + 1;
  const chance = Math.pow(pr, left);
  const placed = state.history.filter(h => h.result === 'win').length;
  const flash = t => { setMsg(t); setTimeout(() => setMsg(''), 4000); };

  const place = async () => {
    if (!combo || !db || busy) return;
    const stk = Number(stakeIn) > 0 ? Number(stakeIn) : stake;
    setBusy(true);
    const betId = 'parlay_' + ownSfx(me) + Date.now();
    const odds = Math.round(Number(ladAm(combo.dec)));
    try {
      await db.collection('bets').doc(betId).set({
        type: 'parlay', owner: me, status: 'pending', placedAt: new Date().toISOString(), stake: stk, odds, book: 'DraftKings', alt: true, ladder: rung,
        legs: combo.legs.map(l => Object.assign(mkLeg({ sport: 'nba', pid: l.pid, name: l.name, team: l.team, opp: l.opp || '', gameDate: rcEt(l.tip), stat: l.stat, line: l.line, side: 'over', verdict: 'Ladder', proj: l.proj }), { status: 'pending' })),
      });
      const done = await save({ current: { betId, rung, stake: stk, odds, dec: combo.dec, p: combo.p, placedAt: new Date().toISOString(), legs: combo.legs.map(l => ({ pid: l.pid, name: l.name, stat: l.stat, line: l.line, price: l.price })) } });
      flash(done ? 'Rung saved. It is also in the Bet tracker.' : 'The bet saved but the ladder did not. Tap place again.');
    } catch (e) { flash('Could not save that.'); }
    setBusy(false);
  };
  const settle = async res => {
    if (!cur || busy) return;
    setBusy(true);
    const payout = res === 'win' ? cur.stake * cur.dec : 0;
    const history = state.history.concat([{ attempt: state.attempt, rung: cur.rung, stake: cur.stake, odds: cur.odds, payout, result: res, at: new Date().toISOString(), legs: cur.legs }]);
    let patch;
    if (res === 'win') patch = rung >= LAD_RUNGS ? { rung: LAD_RUNGS + 1, current: null, history, done: true } : { rung: rung + 1, current: null, history };
    else patch = { rung: 1, attempt: state.attempt + 1, current: null, history, done: false };
    await save(patch);
    setBusy(false);
  };
  const restart = async () => { if (busy) return; setBusy(true); await save({ rung: 1, attempt: state.attempt + 1, current: null, done: false }); setBusy(false); };
  const setStart = async () => {
    const n = Number(startIn);
    if (!(n >= 1) || state.history.length || cur) return;
    await save({ start: n }); setStartIn('');
  };

  return (
    <section className="view on ladRoot">
      <style>{LAD_CSS}</style>
      <div className="rcMain">
        <div className="rcName" style={{ fontSize: 18 }}>{ladCash(state.start)} to {ladCash(goal)} in ten doubles</div>
        <div className="rcSub">Each rung is one parlay of 1 to 5 overs that pays at least 2x. Goal: {ladCash(goal)} from {ladCash(state.start)}.</div>
        <div className="ladTop">
          {Array.from({ length: LAD_RUNGS }, (_, i) => i + 1).map(r => (
            <div key={r} className={'ladStep' + (r < rung || state.done ? ' done' : r === rung ? ' now' : '')}>{'Rung ' + r}<b>{ladCash(ladStake(state.start, r))}</b></div>
          ))}
        </div>
        <div className="calcOut" style={{ marginTop: 10 }}>
          <div><span>{state.done ? 'Ladder finished' : 'Now on'}</span><b>{state.done ? ladCash(goal) + ' reached' : 'Rung ' + rung + ' of ' + LAD_RUNGS + ', stake ' + ladCash(stake)}</b></div>
          <div><span>Attempt</span><b>{state.attempt}</b></div>
          <div><span>Rungs cleared (all attempts)</span><b>{placed}</b></div>
          <div><span>Ladder profit (all attempts)</span><b style={{ color: profit < 0 ? 'var(--neg)' : profit > 0 ? 'var(--pos)' : undefined }}>{money(profit)}</b></div>
        </div>
        {!state.done && (
          <p className="ladNote">
            <b>Straight talk:</b> even the best double on the board has about a {ladPct(pr)} shot. Winning {left} in a row from here is about 1 in {Math.max(2, Math.round(1 / chance)).toLocaleString()}. Most climbs end on a loss, so only put in money you are fine losing. The model finds the likeliest double each day. It does not make it a sure thing.
          </p>
        )}
        {ok === false && <p className="ladNote" style={{ color: 'var(--warn)' }}>Saving is off in this view, so rungs cannot be logged here. The legs below still work.</p>}
        {msg && <p className="ladNote" style={{ color: 'var(--pos)' }}>{msg}</p>}
      </div>

      {state.done && (
        <div className="rcMain" style={{ marginTop: 12 }}>
          <div className="rcName">All {LAD_RUNGS} rungs cleared.</div>
          <p className="ladNote">Take the money out. Start again from {ladCash(state.start)} if you want another run.</p>
          <button className="ladBtn" disabled={busy} onClick={restart}>Start over</button>
        </div>
      )}

      {!state.done && cur && (
        <div className="rcMain" style={{ marginTop: 12 }}>
          <div className="rcName">Rung {cur.rung} is live · stake {ladCash(cur.stake)} at {cur.odds > 0 ? '+' : ''}{cur.odds}</div>
          <div className="rcSub">Pays {ladCash(cur.stake * cur.dec)} if every leg hits. Model chance {ladPct(cur.p)}.</div>
          {cur.legs.map((l, i) => (
            <div key={i} className="ladLeg"><div><div className="nm">{ladLine(l)}</div></div><div className="rt">{l.price > 0 ? '+' : ''}{l.price}</div></div>
          ))}
          {liveState && liveState !== 'pending' && (
            <p className="ladNote" style={{ color: liveState === 'win' ? 'var(--pos)' : 'var(--neg)' }}>The tracker graded this one a {liveState === 'win' ? 'win' : liveState === 'loss' ? 'loss' : liveState}. Tap to move the ladder.</p>
          )}
          <div style={{ display: 'flex', gap: 8, marginTop: 10, flexWrap: 'wrap' }}>
            <button className="ladBtn" disabled={busy} onClick={() => settle('win')}>Rung won, go up</button>
            <button className="ladBtn ghost" disabled={busy} onClick={() => settle('loss')}>Rung lost, start over</button>
          </div>
          <p className="ladNote">A win moves the stake to {ladCash(ladStake(state.start, cur.rung + 1))}. Anything paid above the double is yours to keep. A loss sends the ladder back to rung 1.</p>
        </div>
      )}

      {!state.done && !cur && (
        <div className="rcMain" style={{ marginTop: 12 }}>
          <div className="rcName">Today's rung {rung}</div>
          {!pool || !fresh ? (
            <p className="ladNote">The Ladder comes out at 4 PM Eastern with the Best 5, once DraftKings prices are in.{pool && pool.date ? ' Last built for ' + pool.date + '.' : ''}</p>
          ) : !(pool.legs && pool.legs.length) ? (
            <p className="ladNote">{pool.note || 'No legs today.'}</p>
          ) : !combo ? (
            <p className="ladNote">{pool.note ? pool.note + ' ' : ''}{build.usable ? 'Nothing in today\'s ' + build.usable + ' priced legs reaches a double inside ' + LAD_MAX_LEGS + ' legs without going past the safety bar. Skip today and wait for a bigger slate.' : 'No usable legs left today. Games may have already started.'}</p>
          ) : (
            <>
              <div style={{ display: 'flex', gap: 6, margin: '8px 0 2px', flexWrap: 'wrap' }}>
                {build.combos.map((c, i) => <button key={i} className={'ladTab' + (pick === i ? ' on' : '')} onClick={() => setPick(i)}>{i === 0 ? 'Best' : 'Option ' + (i + 1)} · {c.legs.length} leg{c.legs.length === 1 ? '' : 's'}</button>)}
              </div>
              {combo.legs.map(l => (
                <div key={l.pid + l.stat + l.line} className="ladLeg">
                  <div>
                    <div className="nm">{ladLine(l)}</div>
                    <div className="sub">{l.team} {l.home ? 'vs' : '@'} {l.opp} · cleared {Math.round(l.hit10 * 10)} of last 10, {Math.round(l.hit20 * 20)} of last 20{l.in_card ? ' · on the Best 5' : ''}{l.b2b ? ' · back to back' : ''}</div>
                  </div>
                  <div className="rt">{l.price > 0 ? '+' : ''}{l.price}<span>{ladPct(l.p)} chance</span></div>
                </div>
              ))}
              <div className="calcOut" style={{ marginTop: 6 }}>
                <div><span>Combined price</span><b>{ladAm(combo.dec)}</b></div>
                <div><span>Pays on {ladCash(stake)}</span><b>{ladCash(stake * combo.dec)}</b></div>
                <div><span>Model chance all hit</span><b>{ladPct(combo.p)}</b></div>
                <div><span>Break-even at this price</span><b>{ladPct(1 / combo.dec)}</b></div>
              </div>
              <div style={{ display: 'flex', gap: 8, marginTop: 12, alignItems: 'center', flexWrap: 'wrap' }}>
                <label className="rcSub" style={{ display: 'flex', gap: 6, alignItems: 'center' }}>Stake $<input className="ladIn" inputMode="decimal" placeholder={String(stake)} value={stakeIn} onChange={e => setStakeIn(e.target.value)} /></label>
                <button className="ladBtn" disabled={!db || busy} onClick={place}>I placed this rung</button>
              </div>
              <p className="ladNote">Check the prices on DraftKings before you bet. They move. If the combined price falls under +100, pick another option. DraftKings charges 3% injury insurance on top; put the total charged in the stake box. Logging it here also adds it to your Bet tracker.</p>
            </>
          )}
        </div>
      )}

      {pool && fresh && pool.legs && pool.legs.length > 0 && (
        <div className="rcMain" style={{ marginTop: 12 }}>
          <div className="rcName" style={{ cursor: 'pointer' }} onClick={() => setShowPool(!showPool)}>Today's legs ({pool.legs.length}) {showPool ? '▾' : '▸'}</div>
          <div className="rcSub">Every over with a DraftKings price that cleared 7 of the last 10 and 60% of the last 20. Win chance blends his own run with the book's price. The model's graded floors have hit {ladPct(pool.rec)} ({pool.rec_n} picks).</div>
          {showPool && (
            <div className="ladWrap">
              <table className="ladTbl">
                <thead><tr><th>Player</th><th>Prop</th><th>Price</th><th>L10</th><th>L20</th><th>Chance</th></tr></thead>
                <tbody>
                  {pool.legs.slice(0, 60).map((l, i) => (
                    <tr key={i}><td>{l.name}</td><td>O {l.line} {ladStat[l.stat] || l.stat}</td><td>{l.price > 0 ? '+' : ''}{l.price}</td><td>{Math.round(l.hit10 * 10)}/10</td><td>{Math.round(l.hit20 * 20)}/20</td><td>{ladPct(l.p)}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <div className="rcMain" style={{ marginTop: 12 }}>
        <div className="rcName">Settings and history</div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap', margin: '8px 0' }}>
          <label className="rcSub" style={{ display: 'flex', gap: 6, alignItems: 'center' }}>Starting stake $<input className="ladIn" inputMode="decimal" placeholder={String(state.start)} value={startIn} onChange={e => setStartIn(e.target.value)} disabled={state.history.length > 0 || !!cur} /></label>
          <button className="ladBtn ghost" onClick={setStart} disabled={!db || state.history.length > 0 || !!cur || !(Number(startIn) >= 1)}>Set</button>
          {!state.done && (rung > 1 || state.history.length > 0) && !cur && <button className="ladBtn ghost" disabled={busy} onClick={restart}>Start over at rung 1</button>}
        </div>
        {state.history.length === 0 ? <div className="rcSub">No rungs yet.</div> : (
          <div className="ladWrap">
            <table className="ladTbl">
              <thead><tr><th>Try</th><th>Rung</th><th>Stake</th><th>Odds</th><th>Result</th><th>Profit</th></tr></thead>
              <tbody>
                {state.history.slice().reverse().map((h, i) => (
                  <tr key={i}><td>{h.attempt}</td><td>{h.rung}</td><td>{ladCash(h.stake)}</td><td>{h.odds > 0 ? '+' : ''}{h.odds}</td><td style={{ color: h.result === 'win' ? 'var(--pos)' : 'var(--neg)' }}>{h.result === 'win' ? 'Won' : 'Lost'}</td><td>{money((h.payout || 0) - h.stake)}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <p className="ladNote" style={{ marginTop: 12 }}>Model estimates, not guarantees. Legs are overs only. One leg per player and no more than two per game. Games with a spread over 10 are skipped.</p>
    </section>
  );
}
