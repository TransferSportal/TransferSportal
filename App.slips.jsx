// ============ Bet slips ============
// A slip card for every single and parlay with a stake or legs, in TransferSportal's own style. Your own screenshot
// of a ticket is kept in the "slips" collection (doc id = bet id) and shown on request.
const SLIP_CSS = `
.bsWrap{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:12px;align-items:start;margin-top:10px}
.bs{background:#1b1d22;border:1px solid var(--line2);border-radius:16px;padding:14px 14px 10px;color:#fff;min-width:0}
.bs .top{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.bs .ttl{font-weight:800;font-size:16px}.bs .od{font-weight:800;font-size:16px;color:#d5d8de}
.bs .st{margin-left:auto;border-radius:999px;padding:4px 12px;font-size:12px;font-weight:800}
.bs .pay{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;color:#a8adb8;margin:8px 0 4px}.bs .pay b{color:#fff}
.bs .boost{display:inline-block;background:#35e08a;color:#07130c;border-radius:6px;padding:2px 8px;font-size:11.5px;font-weight:800;margin:4px 0}
.bs .sgp{font-weight:800;font-size:13px;margin:12px 0 0}
.bs .leg{display:flex;gap:10px;align-items:center;padding:10px 0;border-top:1px solid rgba(255,255,255,.08)}
.bs .dot{width:22px;height:22px;border-radius:50%;border:2px solid #f2c94c;flex:none;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:900;color:#0d0f12}
.bs .big{font-weight:800;font-size:15px}.bs .sm{font-size:12px;color:#a8adb8;margin-top:1px}
.bs .px{margin-left:auto;align-self:flex-start;font-size:12.5px;font-weight:700;color:#a8adb8}
.bs .ft{display:flex;justify-content:space-between;align-items:center;gap:8px;border-top:1px solid rgba(255,255,255,.08);padding-top:8px;font-size:11px;color:#7d828d;flex-wrap:wrap}
.bs button,.bs label{appearance:none;cursor:pointer;background:transparent;border:1px solid rgba(255,255,255,.25);border-radius:8px;color:#fff;font-size:11.5px;font-weight:700;padding:5px 9px}
.bs img{display:block;width:100%;border-radius:10px;margin:8px 0}
`;
const slipAm = o => { const n = Math.round(Number(o)); return n ? (n > 0 ? '+' : '') + n : ''; };
const SLIP_ST = { win: ['Won', '#35e08a'], loss: ['Lost', '#ff5d6c'], push: ['Push', '#a8adb8'], void: ['Void', '#a8adb8'], pending: ['Open', '#f2c94c'] };
function slipPay(b) {
  if (Number(b.payout) > 0) return Number(b.payout);
  const d = amDec(b.odds), w = Number(b.wager) > 0 ? Number(b.wager) : Number(b.stake);
  return d && w ? d * w : null;
}
function slipShrink(file) {
  return new Promise((ok, no) => {
    const url = URL.createObjectURL(file), im = new Image();
    im.onload = () => {
      let w = Math.min(640, im.width), q = 0.74, out = '';
      for (let i = 0; i < 6; i++) {
        const c = document.createElement('canvas'); c.width = w; c.height = Math.round(im.height * w / im.width);
        c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
        out = c.toDataURL('image/jpeg', q);
        if (out.length < 200000) break;
        w = Math.round(w * 0.85); q -= 0.05;
      }
      URL.revokeObjectURL(url);
      out.length < 240000 ? ok(out) : no(new Error('too big'));
    };
    im.onerror = () => { URL.revokeObjectURL(url); no(new Error('not an image')); };
    im.src = url;
  });
}
function BetSlipCard({ b, shot, db, mine }) {
  const [pic, setPic] = useState(false);
  const [msg, setMsg] = useState('');
  const legs = b.type === 'parlay' ? (b.legs || []) : [b];
  const state = betState(b), st = SLIP_ST[state] || SLIP_ST.pending;
  const stake = Number(b.stake) || 0, wager = Number(b.wager) || stake, pay = slipPay(b);
  const upload = async e => {
    const f = e.target.files && e.target.files[0];
    e.target.value = '';
    if (!f || !db) return;
    setMsg('Saving...');
    try { await db.collection('slips').doc(b.id).set({ owner: ownOf(b), img: await slipShrink(f) }); setMsg(''); setPic(true); }
    catch (err) { setMsg('Could not save that image'); }
  };
  let lastSgp = null;
  return (
    <div className="bs">
      <div className="top">
        <span className="ttl">{b.type === 'parlay' ? legs.length + ' Pick Parlay' : 'Single'}</span>
        {!!slipAm(b.odds) && <span className="od">{slipAm(b.odds)}</span>}
        <span className="st" style={{ background: st[1] + '26', color: st[1] }}>{st[0]}</span>
      </div>
      <div className="pay">
        <span>Wager: <b>{wager ? money(wager) : 'not set'}</b></span>
        {pay != null && <span>To pay: <b>{money(pay)}</b></span>}
        {stake > wager + 0.001 && <span>Total charged: <b>{money(stake)}</b></span>}
      </div>
      {b.boost && <span className="boost">{b.boost}</span>}
      {pic && shot ? <img src={shot} alt="Your uploaded ticket screenshot" /> : legs.map((l, i) => {
        const s = l.status || 'pending', c = (SLIP_ST[s] || SLIP_ST.pending)[1];
        const group = l.sgpOdds ? l.team + ' ' + l.opp : null;
        const head = group && group !== lastSgp && (!lastSgp || !lastSgp.split(' ').includes(l.team));
        if (group && head) lastSgp = group;
        const n = l.stat !== 'td' && l.side === 'over' && l.line % 1 === 0.5 ? (l.line + 0.5) + '+' : l.stat === 'td' ? 'Anytime TD' : (l.side === 'over' ? 'Over ' : 'Under ') + l.line;
        return (
          <React.Fragment key={l.key || i}>
            {head && <div className="sgp">Same game parlay {slipAm(l.sgpOdds)}</div>}
            <div className="leg">
              <span className="dot" style={{ borderColor: c, background: s === 'win' || s === 'loss' ? c : 'transparent' }}>{s === 'win' ? '✓' : s === 'loss' ? '✕' : ''}</span>
              <div style={{ minWidth: 0 }}>
                <div className="big">{n}</div>
                <div className="sm">{l.name}{l.stat !== 'td' ? ' ' + (STAT_NAME[l.stat] || l.stat) : ''}</div>
                <div className="sm">{[l.team && l.opp ? l.team + ' vs ' + l.opp : l.team, l.gameDate, l.actual != null ? 'got ' + l.actual : ''].filter(Boolean).join(' · ')}</div>
              </div>
              {!!l.price && <span className="px">{slipAm(l.price)}</span>}
            </div>
          </React.Fragment>
        );
      })}
      <div className="ft">
        <span>TransferSportal tracker · not a sportsbook receipt{b.book ? ' · placed at ' + b.book : ''}</span>
        <span style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
          {shot && <button onClick={() => setPic(!pic)}>{pic ? 'Slip view' : 'My screenshot'}</button>}
          {mine && <label>{shot ? 'Replace' : 'Add screenshot'}<input type="file" accept="image/*" onChange={upload} style={{ display: 'none' }} /></label>}
        </span>
        {msg && <span>{msg}</span>}
      </div>
    </div>
  );
}
function BetSlips() {
  const { db, bets, me, view } = useBets();
  const [shots, setShots] = useState({});
  const [n, setN] = useState(6);
  useEffect(() => {
    if (!db) return;
    return db.collection('slips').onSnapshot(q => { const o = {}; q.docs.forEach(d => { o[d.id] = d.data().img; }); setShots(o); }, () => {});
  }, [db]);
  const all = bets.filter(b => b.type === 'single' || b.type === 'parlay')
    .sort((a, b) => (betState(b) === 'pending') - (betState(a) === 'pending') || String(b.placedAt || '').localeCompare(String(a.placedAt || '')));
  if (!all.length) return null;
  return (
    <div style={{ marginTop: 12 }}>
      <style>{SLIP_CSS}</style>
      <div className="bkCardH"><span>Bet slips</span><span className="bkS" style={{ margin: 0 }}>open first, then newest</span></div>
      <div className="bsWrap">{all.slice(0, n).map(b => <BetSlipCard key={b.id} b={b} db={db} mine={view === me} shot={/^data:image\//.test(shots[b.id] || '') ? shots[b.id] : null} />)}</div>
      {all.length > n && <button className="bkBtn" style={{ marginTop: 10 }} onClick={() => setN(n + 12)}>Show more ({all.length - n})</button>}
    </div>
  );
}
