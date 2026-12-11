"""TransferSportal Instagram carousel builder.
Look: plain brand title slide (no photos), then slides with round headshots.
Usage: python ig_slides.py spec.json out.html   (headshots loaded from nba_images.json / nfl_images.json beside this file or in --heads dir)
Spec: {"slides":[{"type":"title","k":"..","big":"..","sub":".."},
                 {"type":"rows","k":"..","heading":"..","rows":[{"name":"","sub":"","right":"","chip":"","img":{"src":"nba|nfl","key":".."}}],
                  "note":"","bigline":"","closer":""}]}
No win-probability numbers, no SAMPLE badges. Footer is always the standard disclaimer."""
import json, sys, os, html, re

CSS = """*{box-sizing:border-box;margin:0;padding:0}
body{background:#000;font-family:'Inter','Helvetica Neue',Arial,sans-serif;color:#fff}
.s{width:1080px;height:1350px;background:#000;position:relative;overflow:hidden;padding:80px 84px;display:flex;flex-direction:column}
.s:before{content:'';position:absolute;inset:0;background:radial-gradient(700px 520px at 85% -5%,rgba(34,197,94,.28),transparent 65%),radial-gradient(600px 500px at -10% 105%,rgba(34,197,94,.14),transparent 65%)}
.s>*{position:relative}
.top{display:flex;align-items:center;justify-content:space-between}
.mark{display:flex;align-items:center;gap:18px;font-weight:800;font-size:34px;letter-spacing:-.5px}
.ts{width:64px;height:64px;border-radius:16px;background:#16c060;color:#000;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:30px}
.pg{font-size:26px;color:#6b7280;font-weight:600}
.g{color:#22d36b}
.k{font-size:30px;letter-spacing:.28em;font-weight:700;color:#22d36b}
.big{font-weight:900;letter-spacing:-.03em;line-height:.92}
.foot{margin-top:auto;font-size:23px;color:#6b7280;line-height:1.45}
.hs{border-radius:50%;overflow:hidden;border:3px solid #22d36b;background:radial-gradient(circle at 50% 30%,#14532d,#04140a);flex:none;display:flex;align-items:center;justify-content:center;color:#22d36b;font-weight:900}
.hs img{width:100%;height:100%;object-fit:cover;object-position:50% 12%;display:block}
.rw{display:flex;align-items:center;gap:22px;border-bottom:2px solid #161b22}
.rw .nm{flex:1;font-weight:800;letter-spacing:-.01em}.rw .nm span{display:block;color:#9ca3af;font-weight:600}
.rw .tg{font-weight:800;color:#22d36b;text-align:right}
.rw .ch{font-weight:800;color:#000;background:#22d36b;border-radius:999px}
"""
FOOT = "Model's read, not a lock.<br/>21+ · 1-800-GAMBLER"

def esc(s): return html.escape(str(s), quote=True)

class Heads:
    def __init__(self, nba=None, nfl=None):
        self.nba = (nba or {}).get('heads', nba or {})
        self.nfl = (nfl or {}).get('heads', nfl or {})
    def get(self, img):
        if not img: return None
        d = self.nba if img.get('src') == 'nba' else self.nfl
        v = d.get(str(img.get('key')))
        if v and not v.startswith('data:'): v = 'data:image/webp;base64,' + v
        return v

def initials(n):
    p = [w for w in re.split(r'\s+', n.strip()) if w]
    return (p[0][0] + (p[-1][0] if len(p) > 1 else '')).upper()

def shell(pg, inner):
    return ('<div class="s"><div class="top"><div class="mark"><div class="ts">TS</div>TransferSportal</div>'
            f'<div class="pg">{pg}</div></div>{inner}<div class="foot">{FOOT}</div></div>')

def title_slide(sl, pg):
    big = sl['big']  # html allowed (we escape pieces upstream); plain text gets wrapped
    size = sl.get('size', 235)
    inner = (f'<div class="k" style="margin-top:260px">{esc(sl["k"])}</div>'
             f'<div class="big" style="font-size:{size}px;margin-top:20px">{big}</div>'
             f'<div style="font-size:38px;color:#d1d5db;margin-top:46px;font-weight:700;line-height:1.3">{sl.get("sub","")}</div>')
    return shell(pg, inner)

def rows_slide(sl, pg, heads):
    rows = sl['rows']
    if rows and all(r.get('rank') for r in rows): rows = sorted(rows, key=lambda r: int(re.sub(r'\D', '', str(r['rank'])) or 0))
    n = len(rows)
    # sizes so rows never reach the footer
    if n <= 3:   ph, fn, fs, pad = 150, 44, 28, 26
    elif n <= 4: ph, fn, fs, pad = 130, 40, 27, 22
    elif n <= 6 and (sl.get('bigline') or sl.get('closer')) and n == 6: ph, fn, fs, pad = 80, 30, 20, 8
    elif n <= 6: ph, fn, fs, pad = 104, 34, 24, 14
    elif n <= 8: ph, fn, fs, pad = 74, 30, 21, 10
    else:        ph, fn, fs, pad = 70, 28, 21, 8
    out = f'<div class="k" style="margin-top:70px">{esc(sl["k"])}</div>'
    hsz = 80 if n > 4 else 90
    out += f'<div class="big" style="font-size:{hsz}px;margin:14px 0 {24 if n>4 else 34}px">{esc(sl["heading"])}</div>'
    for r in rows:
        src = heads.get(r.get('img'))
        face = f'<img src="{src}"/>' if src else f'<span style="font-size:{ph//3}px">{esc(initials(r["name"]))}</span>'
        right = ''
        if r.get('chip'): right = f'<div class="ch" style="font-size:{max(22,fn-8)}px;padding:8px 20px">{esc(r["chip"])}</div>'
        elif r.get('right'): right = f'<div class="tg" style="font-size:{fn+2 if n<=3 else fs+2}px">{esc(r["right"])}</div>'
        rk = f'<div style="width:56px;font-weight:900;font-size:{fn}px;color:#22d36b">{esc(r["rank"])}</div>' if r.get('rank') else ''
        out += (f'<div class="rw" style="padding:{pad}px 0">{rk}<div class="hs" style="width:{ph}px;height:{ph}px">{face}</div>'
                f'<div class="nm" style="font-size:{fn}px">{esc(r["name"])}<span style="font-size:{fs}px">{esc(r.get("sub",""))}</span></div>{right}</div>')
    if sl.get('bigline'): out += f'<div style="font-size:64px;font-weight:900;color:#22d36b;margin-top:{44 if n<=4 else 20}px">{esc(sl["bigline"])}</div>'
    if sl.get('note'): out += f'<div style="font-size:25px;color:#6b7280;margin-top:16px">{esc(sl["note"])}</div>'
    if sl.get('closer'): out += f'<div style="margin-top:{34 if n<=4 else 16}px;font-size:{34 if n<=4 else 28}px;color:#d1d5db;font-weight:700;line-height:1.3">{sl["closer"]}</div>'
    return shell(pg, out)

def build(spec, heads):
    sl = spec['slides']; n = len(sl); parts = []
    for i, s in enumerate(sl):
        pg = f'{i+1}/{n}'
        body = title_slide(s, pg) if s['type'] == 'title' else rows_slide(s, pg, heads)
        parts.append(f'<div id="s{i+1}">{body}</div>')
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"/>'
            '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800;900&display=swap" rel="stylesheet"/>'
            f'<style>{CSS}</style></head><body>' + ''.join(parts) + '</body></html>')

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    here = os.path.dirname(os.path.abspath(__file__))
    def load(p):
        p = os.path.join(here, p)
        return json.load(open(p)) if os.path.exists(p) else {}
    open(sys.argv[2], 'w').write(build(spec, Heads(load('nba_images.json'), load('nfl_images.json'))))
