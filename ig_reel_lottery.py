#!/usr/bin/env python3
"""ig_reel_lottery.py  <legs.json> <data.json> <nfl_images.json> <outdir>
legs.json: {"legs":[{"name":"Josh Allen","team":"BUF"}, ...]}  (5 or 6 legs)
Reads each player's real DraftKings price and matchup from data.json, renders a 9:16 reel
(frames via Playwright, original calm synth track, ffmpeg via imageio-ffmpeg) and writes
<outdir>/reel.mp4, <outdir>/caption.txt and <outdir>/summary.json. Exits 2 if it cannot build."""
import sys, json, os, math, subprocess, wave, struct
legs_f, data_f, img_f, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
spec = json.load(open(legs_f)); D = json.load(open(data_f)); IM = json.load(open(img_f))['heads']
P = D['players']
def dec(a): return 1+a/100 if a>0 else 1+100/abs(a)
import urllib.request
def _get(u):
    for _ in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20))
        except Exception: pass
    return None
SB = _get('https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard')
ALIAS = {'WSH': 'WAS', 'JAC': 'JAX', 'LAR': 'LA', 'LA': 'LAR'}
def _norm(a): return {a, ALIAS.get(a, a)}
def game_label(team, opp):
    if not SB: return None
    for ev in SB.get('events', []):
        comp = ev['competitions'][0]['competitors']
        ab = {c['homeAway']: c['team']['abbreviation'] for c in comp}
        if _norm(team) & _norm(ab.get('home', '')) and _norm(opp) & _norm(ab.get('away', '')): return team + ' vs ' + opp
        if _norm(team) & _norm(ab.get('away', '')) and _norm(opp) & _norm(ab.get('home', '')): return team + ' at ' + opp
    return None
rows = []
for l in spec['legs']:
    c = [p for p in P if p['name'] == l['name'] and (not l.get('team') or p['team'] == l['team'])]
    if not c: print('NOT FOUND', l); sys.exit(2)
    p = c[0]
    if p.get('out_reason') or p.get('inj_status') in ('Out', 'Doubtful'): print('UNAVAILABLE', p['name']); sys.exit(2)
    odds = p.get('dk_odds')
    if odds is None or odds < -300: print('NO CLEAN PRICE', p['name'], odds); sys.exit(2)
    key = p['name'] + '|' + p['team']
    if key not in IM: print('NO HEADSHOT', key); sys.exit(2)
    opp = (p.get('next_opp') or '').strip()
    game = game_label(p['team'], opp)
    if not game: print('NO SCHEDULE MATCH', p['name'], p['team'], opp); sys.exit(2)
    rows.append(dict(name=p['name'], team=p['team'], game=game, odds=int(odds), img=IM[key]))
n = len(rows)
if n < 5: print('TOO FEW LEGS'); sys.exit(2)
tot = 1.0
for r in rows: tot *= dec(r['odds'])
am = round((tot-1)*100); pay = round(5*tot)
def fp(o): return ('+' if o > 0 else '') + str(o)
js_legs = json.dumps([[r['name'], r['game'] + ' &middot; ' + fp(r['odds']) + ' DK', r['img']] for r in rows])
html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reel_template.html')).read()
html = html.replace('__LEGS__', js_legs).replace('__N__', str(n)).replace('__AM__', '+' + str(am)).replace('__PAY__', str(pay))
open(os.path.join(out, 'reel.html'), 'w').write(html)
frames = os.path.join(out, 'fr'); os.makedirs(frames, exist_ok=True)
runner = os.path.join(out, 'render_run.py')
open(runner, 'w').write("""
from playwright.sync_api import sync_playwright
import os
out=%r
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.goto('file://'+os.path.join(out,'reel.html')); pg.wait_for_timeout(800)
    for f in range(456):
        pg.evaluate('t=>setT(t)', f/24)
        pg.screenshot(path=os.path.join(out,'fr','f_%%04d.jpg'%%f), type='jpeg', quality=82)
    b.close()
""" % out)
subprocess.run([sys.executable, runner], check=True, timeout=170)
# original calm synth pad, 19 s
sr = 44100; dur = 19.0; N = int(sr*dur)
chords = [(220.00, 277.18, 329.63), (174.61, 220.00, 261.63), (196.00, 246.94, 293.66), (164.81, 207.65, 246.94)]
buf = []
for i in range(N):
    t = i/sr; ch = chords[int(t//4.75) % 4]
    v = sum(math.sin(2*math.pi*f*t) + 0.4*math.sin(2*math.pi*f*2*t) for f in ch)/ (len(ch)*1.4)
    lfo = 0.75 + 0.25*math.sin(2*math.pi*0.15*t)
    env = min(1, t/1.5) * min(1, (dur-t)/1.5)
    buf.append(int(max(-1, min(1, v*lfo*env*0.35))*32767))
w = wave.open(os.path.join(out, 'calm.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes(struct.pack('<%dh' % len(buf), *buf)); w.close()
import imageio_ffmpeg
ff = imageio_ffmpeg.get_ffmpeg_exe()
mp = os.path.join(out, 'reel.mp4')
subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(frames, 'f_%04d.jpg'), '-i', os.path.join(out, 'calm.wav'),
    '-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '24', '-threads', '1', '-profile:v', 'high',
    '-r', '24', '-c:a', 'aac', '-b:a', '128k', '-ar', '44100', '-shortest', '-movflags', '+faststart', mp], check=True, timeout=170)
lines = ['Sunday TD lottery. %d legs.' % n, '']
lines += ['%s %s %s' % (r['name'], r['game'], fp(r['odds'])) for r in rows]
lines += ['', '%s combined. A $5 ticket pays about $%d.' % ('+' + str(am), pay), 'Small stake. Lottery ticket. Graded after the games.', '',
          'Which leg are you most on?', '', "Model's read, not a lock. 21+. 1-800-GAMBLER.", '#anytimeTD #NFLprops #parlay']
open(os.path.join(out, 'caption.txt'), 'w').write('\n'.join(lines))
json.dump(dict(legs=[(r['name'], r['game'], r['odds']) for r in rows], combined=am, pays=pay), open(os.path.join(out, 'summary.json'), 'w'))
print('REEL OK', n, am, pay, os.path.getsize(mp))
