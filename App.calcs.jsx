// ============ Calculators + How it works ============
// Pure math in the browser. No feeds, no keys, nothing saved.
const CALC_CSS = `
.calcGrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
.calcBox{border:1px solid var(--line);border-radius:12px;background:var(--card);padding:16px;min-width:0}
.calcBox h3{margin:0 0 2px;font-size:16px}
.calcBox .sub{color:var(--ink2);font-family:inherit;font-size:13px;margin:0 0 12px}
.calcBox label{display:block;font-size:12px;color:var(--ink2);margin:0 0 10px}
.calcBox input,.calcBox select{display:block;width:100%;box-sizing:border-box;margin-top:4px;padding:9px 10px;font-size:16px;border-radius:8px;border:1px solid var(--line);background:var(--sunk);color:var(--ink)}
.calcOut{border-top:1px solid var(--line);padding-top:10px;font-size:14px}
.calcOut div{display:flex;justify-content:space-between;gap:10px;padding:3px 0}
.calcOut span{color:var(--ink2)}
.calcOut b{font-variant-numeric:tabular-nums;text-align:right}
.learnBox dt{font-weight:600;margin-top:10px}
.learnBox dd{margin:2px 0 0;color:var(--ink2);font-size:14px;line-height:1.5}
.learnBox p{color:var(--ink2);font-size:14px;line-height:1.55;margin:8px 0 0}
`;
const calcPct = p => (p * 100).toFixed(1) + '%';
const calcAm = d => d >= 2 ? '+' + Math.round((d - 1) * 100) : '-' + Math.round(100 / (d - 1));
const calcList = s => String(s).split(/[\s,]+/).filter(Boolean);
const calcProb = v => { const n = Number(v); return v !== '' && n > 0 && n < 100 ? n / 100 : null; };
const calcStake = v => { const n = Number(v); return n > 0 ? n : null; };

function CalcField({ label, v, set, hint }) {
  return <label>{label}<input value={v} placeholder={hint} onChange={e => set(e.target.value)} /></label>;
}
function CalcBox({ title, sub, children, rows, empty }) {
  return (
    <div className="calcBox">
      <h3>{title}</h3>
      <p className="sub">{sub}</p>
      {children}
      <div className="calcOut">
        {rows ? rows.map(([k, v]) => <div key={k}><span>{k}</span><b>{v}</b></div>) : <div><span>{empty}</span></div>}
      </div>
    </div>
  );
}
function OddsCalc() {
  const [o, setO] = useState('-110');
  const [s, setS] = useState('10');
  const d = amDec(o), st = calcStake(s);
  return (
    <CalcBox title="Odds and break-even" sub="What the price pays and how often it has to hit." empty="Enter American odds, like -110 or +150."
      rows={d && [['Decimal odds', d.toFixed(3)], ['Break-even win rate', calcPct(1 / d)], ...(st ? [['Profit if it wins', money(st * (d - 1))], ['Total returned', money(st * d)]] : [])]}>
      <CalcField label="American odds" v={o} set={setO} />
      <CalcField label="Stake ($)" v={s} set={setS} />
    </CalcBox>
  );
}
function EvCalc() {
  const [o, setO] = useState('-110');
  const [p, setP] = useState('55');
  const [s, setS] = useState('10');
  const d = amDec(o), pr = calcProb(p), st = calcStake(s);
  const ev = d && pr && st ? st * (pr * d - 1) : null;
  return (
    <CalcBox title="Expected value" sub="Average result per bet, if your win chance is right." empty="Enter odds, a win chance from 0 to 100, and a stake."
      rows={ev != null && [['Break-even win rate', calcPct(1 / d)], ['Edge over break-even', ((pr - 1 / d) * 100).toFixed(1) + ' pts'], ['Expected value', money(ev)], ['Return on stake', (ev / st * 100).toFixed(1) + '%']]}>
      <CalcField label="American odds" v={o} set={setO} />
      <CalcField label="Your win chance (%)" v={p} set={setP} />
      <CalcField label="Stake ($)" v={s} set={setS} />
    </CalcBox>
  );
}
function NoVigCalc() {
  const [a, setA] = useState('-115');
  const [b, setB] = useState('-105');
  const x = amDec(a), y = amDec(b);
  const t = x && y ? 1 / x + 1 / y : null;
  return (
    <CalcBox title="No-vig fair odds" sub="Removes the book's cut from a two-sided market." empty="Enter the American odds for both sides."
      rows={t && [['Book hold', ((1 - 1 / t) * 100).toFixed(1) + '%'], ['Side A fair chance', calcPct(1 / x / t)], ['Side A fair odds', calcAm(x * t)], ['Side B fair chance', calcPct(1 / y / t)], ['Side B fair odds', calcAm(y * t)]]}>
      <CalcField label="Side A odds" v={a} set={setA} />
      <CalcField label="Side B odds" v={b} set={setB} />
    </CalcBox>
  );
}
function ParlayCalc() {
  const [legs, setLegs] = useState('-200, -150, +100');
  const [s, setS] = useState('10');
  const ds = calcList(legs).map(amDec);
  const ok = ds.length >= 2 && ds.every(Boolean);
  const d = ok ? ds.reduce((m, x) => m * x, 1) : null, st = calcStake(s);
  return (
    <CalcBox title="Parlay" sub="Standard math for legs from separate games. Same-game prices will differ." empty="Enter two or more American odds, separated by commas."
      rows={ok && [['Legs', ds.length], ['Parlay odds', calcAm(d)], ['Break-even hit rate', calcPct(1 / d)], ...(st ? [['Profit if it wins', money(st * (d - 1))], ['Total returned', money(st * d)]] : [])]}>
      <CalcField label="Leg odds" v={legs} set={setLegs} />
      <CalcField label="Stake ($)" v={s} set={setS} />
    </CalcBox>
  );
}
function RoundRobinCalc() {
  const [legs, setLegs] = useState('+100, +100, +100');
  const [k, setK] = useState('2');
  const [s, setS] = useState('1');
  const ds = calcList(legs).map(amDec);
  const size = Number(k), st = calcStake(s);
  const ok = ds.length >= 3 && ds.length <= 10 && ds.every(Boolean) && size >= 2 && size < ds.length && st;
  let n = 0, back = 0;
  if (ok) {
    const walk = (from, count, dec) => {
      if (count === size) { n++; back += st * dec; return; }
      for (let i = from; i < ds.length; i++) walk(i + 1, count + 1, dec * ds[i]);
    };
    walk(0, 0, 1);
  }
  return (
    <CalcBox title="Round robin" sub="Every smaller parlay that can be made from your legs." empty="Enter 3 to 10 leg odds and a size smaller than the leg count."
      rows={ok && [['Parlays', n], ['Total risked', money(n * st)], ['Returned if every leg wins', money(back)], ['Profit if every leg wins', money(back - n * st)]]}>
      <CalcField label="Leg odds" v={legs} set={setLegs} />
      <CalcField label="Legs per parlay" v={k} set={setK} />
      <CalcField label="Stake per parlay ($)" v={s} set={setS} />
    </CalcBox>
  );
}
function Calculators() {
  return (
    <section>
      <style>{CALC_CSS}</style>
      <h2 className="tsH">Calculators</h2>
      <div className="calcGrid"><OddsCalc /><EvCalc /><NoVigCalc /><ParlayCalc /><RoundRobinCalc /></div>
    </section>
  );
}

const GLOSSARY = [
  ['American odds', 'Minus odds show what you risk to win $100. Plus odds show what $100 wins.'],
  ['Break-even win rate', 'How often a bet has to win at that price to come out even over time.'],
  ['Vig (hold)', "The book's cut, built into the prices on both sides."],
  ['Fair odds', 'The price with the vig taken out.'],
  ['Expected value (EV)', 'The average result of a bet if the win chance used is accurate. A positive number can still lose.'],
  ['Edge', "The model's win chance minus the chance the price implies."],
  ['Hit rate', 'How often a player cleared a number over a set of past games, such as the last 10.'],
  ['Alt line', 'A higher or lower number than the main line, at a different price.'],
  ['Line movement', 'The change from the opening number or price to the current one. It can come from injuries, news or betting action, and it does not say which on its own.'],
  ['Void (push)', 'The bet is canceled or ties the number, and the stake comes back under the book’s rules.'],
];
function HowItWorks() {
  return (
    <section className="learnBox">
      <style>{CALC_CSS}</style>
      <h2 className="tsH">How it works</h2>
      <div className="calcGrid">
        <div className="calcBox">
          <h3>NBA Best 5</h3>
          <p>Overs only. Each number is a floor set by the model below tonight's projection. It is not a sportsbook line, so check the real line and price before relying on it.</p>
          <p>A pick has to clear its floor in at least 8 of the last 10 games and at least 70% of the last 20, in a matchup that gives up at least a league-average amount to that position. Games with a spread over 10 are left out.</p>
          <p>The card locks at the first run at or after 4 PM Eastern. Players flagged Out, Doubtful or Questionable are left off. Every pick is graded.</p>
        </div>
        <div className="calcBox">
          <h3>NFL anytime touchdown</h3>
          <p>Built from scoring history, red zone and goal line work, yardage and the team's implied point total, with adjustments for the matchup. The About page has the testing notes and the live record.</p>
          <p>A high chance to score is not the same as a good price. Compare the model's chance with the break-even rate of the odds.</p>
        </div>
        <div className="calcBox">
          <h3>Glossary</h3>
          <dl>{GLOSSARY.map(([t, d]) => <React.Fragment key={t}><dt>{t}</dt><dd>{d}</dd></React.Fragment>)}</dl>
        </div>
      </div>
      <p>Model estimates, not guarantees. If gambling stops being fun, call 1-800-GAMBLER.</p>
    </section>
  );
}
