const DNB_CSS = `
.dnWrap{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px;margin-top:14px}
.dnRow{display:grid;grid-template-columns:1fr auto;gap:10px;padding:14px 16px;border-radius:14px;background:rgba(0,0,0,.28);border:1px solid var(--negLine,#5b2121)}
.dnName{font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;font-size:24px;letter-spacing:.02em;line-height:1.05}
.dnSub{font-family:var(--num);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--ink3);margin-top:3px}
.dnWhy{font-size:12.5px;color:var(--ink2);margin-top:8px;line-height:1.4}
.dnTag{align-self:start;font-family:var(--num);font-size:10px;letter-spacing:.14em;padding:4px 8px;border-radius:8px;background:var(--negBg,rgba(192,57,43,.18));color:var(--neg,#e5604d);white-space:nowrap}
`;

function DnbList({ DATA }) {
  const rows = (DATA.dnb && DATA.dnb.players) || [];
  return (
    <section className="view on dvp">
      <style>{DNB_CSS}</style>
      <h2 className="tsH" style={{ margin: 0 }}>DNB List</h2>
      <div className="dvpWk">Do not bet. Players we never bet on, on any prop. They are also kept out of the NBA Best 5.</div>
      {rows.length ? (
        <div className="dnWrap">
          {rows.map((m, i) => (
            <div className="dnRow" key={i}>
              <div>
                <div className="dnName">{m.name}</div>
                <div className="dnSub">{m.team || ''}</div>
                {m.note ? <div className="dnWhy">{m.note}</div> : null}
              </div>
              <div className="dnTag">DNB</div>
            </div>
          ))}
        </div>
      ) : <div className="empty">Nobody on the list yet.</div>}
    </section>
  );
}
