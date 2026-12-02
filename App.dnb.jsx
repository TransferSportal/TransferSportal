const DNB_CSS = `
.dnWrap{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px;margin-top:14px}
.dnRow{display:grid;grid-template-columns:1fr auto;gap:10px;padding:12px 14px;border-radius:14px;background:rgba(0,0,0,.28);border:1px solid var(--line2)}
.dnRow.mine{border-color:var(--neg,#c0392b)}
.dnName{font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;font-size:22px;letter-spacing:.02em;line-height:1.05}
.dnSub{font-family:var(--num);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--ink3);margin-top:3px}
.dnWhy{font-size:12.5px;color:var(--ink2);margin-top:6px;line-height:1.4}
.dnTag{align-self:start;font-family:var(--num);font-size:10px;letter-spacing:.14em;padding:4px 8px;border-radius:8px;background:var(--negBg,rgba(192,57,43,.18));color:var(--neg,#e5604d);white-space:nowrap}
.dnChips{display:flex;gap:4px;margin-top:8px;flex-wrap:wrap}
.dnChips span{font-family:var(--num);font-size:11px;min-width:24px;text-align:center;padding:3px 5px;border-radius:6px;background:rgba(255,255,255,.06);color:var(--ink2)}
.dnChips span.lo{background:var(--negBg,rgba(192,57,43,.18));color:var(--neg,#e5604d)}
.dnNote{font-size:12px;color:var(--ink3);margin:6px 2px 0}
`;

function DnbList({ DATA }) {
  const D = DATA.dnb || null;
  const mine = (D && D.manual) || [];
  const auto = (D && D.auto) || [];
  const chips = (l10, floor) => (
    <div className="dnChips">{(l10 || []).map((v, i) => <span key={i} className={floor != null && v < floor ? 'lo' : ''}>{v}</span>)}</div>
  );
  return (
    <section className="view on dvp">
      <style>{DNB_CSS}</style>
      <h2 className="tsH" style={{ margin: 0 }}>DNB List</h2>
      <div className="dvpWk">Do not bet. Props we are leaving alone, and why. Red numbers are games under the line, oldest to newest.</div>
      <div className="ndTitle" style={{ marginTop: 18 }}>Added after a lost bet<i /></div>
      {mine.length ? (
        <div className="dnWrap">
          {mine.map((m, i) => (
            <div className="dnRow mine" key={i}>
              <div>
                <div className="dnName">{m.name}</div>
                <div className="dnSub">{m.team}{m.opp ? ' vs ' + m.opp : ''} · {m.label}{m.line != null ? ' ' + m.line + '+' : ''}</div>
                <div className="dnWhy">{m.note}</div>
                {chips(m.l10, m.line)}
              </div>
              <div className="dnTag">DNB</div>
            </div>
          ))}
        </div>
      ) : <div className="empty">Nothing on the list yet.</div>}
      <div className="ndTitle" style={{ marginTop: 22 }}>Model says leave it<i /></div>
      <div className="dnNote">Props where the model's own floor looks like a trap tonight: cold, light minutes, blowout risk or a questionable tag.</div>
      {auto.length ? (
        <div className="dnWrap">
          {auto.map((a, i) => (
            <div className="dnRow" key={i}>
              <div>
                <div className="dnName">{a.name}</div>
                <div className="dnSub">{a.team} vs {a.opp} · {a.label} {a.floor}+ · model {a.proj}</div>
                {a.why.map((w, j) => <div className="dnWhy" key={j}>{w}</div>)}
                {chips(a.l10, a.floor)}
              </div>
              <div className="dnTag">AVOID</div>
            </div>
          ))}
        </div>
      ) : <div className="empty">No traps flagged for the next slate.</div>}
    </section>
  );
}
