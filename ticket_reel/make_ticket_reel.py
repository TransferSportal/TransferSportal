#!/usr/bin/env python3
"""TransferSportal ticket reel: a short vertical video of the day's Ladder rung on our OWN ticket card.
It is a brand graphic, not a sportsbook slip: no sportsbook logo, layout or 'bet placed' wording.
usage: make_ticket_reel.py SPEC.json OUT.mp4 FFMPEG [--preview]
SPEC = {"day": 4, "rung": 4, "record": "3 for 3", "stake": "$80", "pays": "$160", "combined": "-108",
        "legs": [{"name": "Desmond Bane", "pick": "12+ points", "price": "-840", "game": "PHI at ORL", "time": "7:10 PM ET", "img": "4066320"}],
        "images": "nba_images.json", "question": "DOES IT HIT?"}
Every price must be a real DraftKings price; leave "price" out when there is none. No sound: a sound is added in the app.
"""
import sys, json, os, io, base64, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SPEC, OUT, FF = sys.argv[1:4]
PREVIEW = '--preview' in sys.argv
sp = json.load(open(SPEC)); legs = sp['legs'][:8]
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
GREEN, INK, CARD, ROW, MUTE = (43, 224, 138), (8, 10, 9), (20, 24, 22), (30, 36, 33), (150, 170, 160)
def F(s):
    for p in [os.path.join(HERE, 'Poppins-Bold.ttf'), '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p, s)
    return ImageFont.load_default()
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
heads = {}
try:
    imgs = json.load(open(os.path.join(os.path.dirname(os.path.abspath(SPEC)), sp.get('images', 'nba_images.json'))))
    heads = imgs.get('heads', imgs)
except Exception: pass
def head(key, size):
    try:
        raw = base64.b64decode(heads[str(key)].split(',', 1)[1]); im = Image.open(io.BytesIO(raw)).convert('RGBA')
        w, h = im.size; s = min(w, h); im = im.crop(((w - s) // 2, 0, (w - s) // 2 + s, s)).resize((size, size), Image.LANCZOS)
    except Exception:
        return None
    bg = Image.new('RGBA', (size, size), (16, 60, 40, 255)); bg.alpha_composite(im)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255); bg.putalpha(m); return bg
# ---- the ticket card, drawn once ----
RH = 232 if len(legs) <= 3 else (190 if len(legs) <= 5 else (142 if len(legs) == 6 else 100))
TIGHT = len(legs) > 6
LADDER = bool(sp.get('stake'))
CW, HEADH = 980, ((290 if TIGHT else 330) if LADDER else 160)
CH = HEADH + RH * len(legs) + 40
card = Image.new('RGB', (CW, CH), CARD); d = ImageDraw.Draw(card)
d.rounded_rectangle([40, 40, 116, 116], 18, fill=GREEN); d.text((53, 52), 'TS', font=F(40), fill=(6, 20, 14))
d.text((136, 48), sp.get('title', 'THE LADDER'), font=F(50), fill=(255, 255, 255))
rt = sp.get('tag') or f"RUNG {sp['rung']} OF 10"; d.text((CW - 40 - d.textlength(rt, font=F(34)), 60), rt, font=F(34), fill=GREEN)
if LADDER:
    d.text((40, 150), 'STAKE', font=F(30), fill=MUTE); d.text((40, 188), sp['stake'], font=F(76), fill=(255, 255, 255))
    x2 = 400; d.text((x2, 150), 'PAYS', font=F(30), fill=MUTE); d.text((x2, 188), sp['pays'], font=F(76), fill=GREEN)
if LADDER and sp.get('combined'):
    ct = sp['combined']; w = d.textlength(ct, font=F(52)); d.rounded_rectangle([CW - 40 - w - 44, 190, CW - 40, 280], 26, outline=GREEN, width=4); d.text((CW - 40 - w - 22, 198), ct, font=F(52), fill=GREEN)
BLOCKS = []
for i, lg in enumerate(legs):
    y = HEADH + i * RH; BLOCKS.append((y - 6, y + RH - 14))
    d.rounded_rectangle([24, y, CW - 24, y + RH - 20], 30, fill=ROW)
    if TIGHT:
        hs = 64; hd = head(lg.get('img'), hs)
        if hd: card.paste(hd, (44, y + 8), hd)
        tx = 128; pw = d.textlength(lg.get('price', ''), font=F(36)); fs = 36
        while d.textlength(lg['name'], font=F(fs)) > CW - tx - pw - 90 and fs > 24: fs -= 2
        d.text((tx, y + 1), lg['name'], font=F(fs), fill=(255, 255, 255))
        d.text((tx, y + 41), lg['pick'], font=F(27), fill=GREEN)
        sub = '  ·  '.join(v for v in [lg.get('game'), lg.get('time')] if v); sx = tx + d.textlength(lg['pick'], font=F(27)) + 24
        if sub: d.text((sx, y + 45), sub, font=F(23), fill=MUTE)
        if lg.get('price'): d.text((CW - 52 - pw, y + 14), lg['price'], font=F(36), fill=(225, 235, 230))
        assert sx + d.textlength(sub, font=F(23)) < CW - 60 - pw, 'row too wide: ' + lg['name']
        continue
    hs = RH - 76; hd = head(lg.get('img'), hs)
    if hd: card.paste(hd, (48, y + 28), hd)
    else:
        d.ellipse([48, y + 28, 48 + hs, y + 28 + hs], fill=(16, 60, 40)); ini = ''.join(p[0] for p in lg['name'].split()[:2]); d.text((48 + hs / 2 - d.textlength(ini, font=F(48)) / 2, y + 28 + hs / 2 - 34), ini, font=F(48), fill=GREEN)
    tx = 48 + hs + 30; fs = 50
    while d.textlength(lg['name'], font=F(fs)) > CW - tx - 210 and fs > 30: fs -= 2
    ty = 26 if RH >= 232 else 12; fs = fs if RH >= 232 else min(fs, 44)
    d.text((tx, y + ty), lg['name'], font=F(fs), fill=(255, 255, 255))
    d.text((tx, y + ty + fs + (12 if RH >= 232 else 8)), lg['pick'], font=F(40 if RH >= 232 else 36), fill=GREEN)
    sub = '  ·  '.join(v for v in [lg.get('game'), lg.get('time')] if v)
    if sub: d.text((tx, y + ty + fs + (68 if RH >= 232 else 56)), sub, font=F(28 if RH >= 232 else 26), fill=MUTE)
    if lg.get('price'):
        pw = d.textlength(lg['price'], font=F(44)); d.text((CW - 56 - pw, y + 30), lg['price'], font=F(44), fill=(225, 235, 230))
mask = Image.new('L', (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, CW - 1, CH - 1], 54, fill=255)
bg = Image.new('RGB', (W, H), INK); g = Image.new('L', (W, H), 0); dg = ImageDraw.Draw(g)
dg.ellipse([-300, -500, 1380, 700], fill=70); dg.ellipse([200, 1500, 1500, 2500], fill=45)
bg = Image.composite(Image.new('RGB', (W, H), (20, 120, 74)), bg, g.filter(ImageFilter.GaussianBlur(220)))
n = len(legs); T0 = 2.4; PER = float(sp.get('per') or (1.35 if n <= 3 else 1.05)); T1 = T0 + PER * n; DUR = round(T1 + 2.3, 1)
CY = 460 + CH // 2 if TIGHT or 460 + CH < 1560 else (460 + 1560) // 2
def tc(d, txt, f, y, fill): d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=fill)
def frame(t):
    im = bg.copy(); d = ImageDraw.Draw(im)
    if t < 1.75:
        k = ease(t / 0.28); s = lerp(1.7, 1.0, k); a = 1 - ease((t - 1.45) / 0.3)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); hk = sp.get('hook') or f"DAY {sp['day']}"
        f = F(int((300 if len(hk) <= 6 else 1500 // len(hk)) * s)); w = dl.textlength(hk, font=f); dl.text(((W - w) / 2, 620 - 150 * (s - 1)), hk, font=f, fill=(255, 255, 255, int(255 * a)))
        if t > 0.35:
            f2 = F(86); tx = sp.get('hook_sub', '$10 to $10,000'); dl.text(((W - dl.textlength(tx, font=f2)) / 2, 1010), tx, font=f2, fill=GREEN + (int(255 * ease((t - 0.35) / 0.25) * a),))
        if t > 0.7 and (sp.get('record') or sp.get('hook_line')):
            f3 = F(52); tx = sp.get('hook_line') or f"One parlay a day. {sp['record']}."; dl.text(((W - dl.textlength(tx, font=f3)) / 2, 1150), tx, font=f3, fill=(210, 225, 218, int(255 * ease((t - 0.7) / 0.25) * a)))
        im = Image.alpha_composite(im.convert('RGBA'), lay).convert('RGB'); d = ImageDraw.Draw(im)
    if t >= 1.45:
        s = 1.0 if t < T1 else lerp(1.0, 0.84, ease((t - T1) / 0.4)); cy = CY if t < T1 else lerp(CY, CY + 110, ease((t - T1) / 0.4))
        sw, sh = int(CW * s), int(CH * s); c = card if s == 1.0 else card.resize((sw, sh), Image.LANCZOS); m = mask if s == 1.0 else mask.resize((sw, sh))
        x = (W - sw) // 2; y = int(cy - sh / 2 + (1 - ease((t - 1.45) / 0.45)) * 1500)
        im.paste(c, (x, y), m); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
        do.rounded_rectangle([x - 5, y - 5, x + sw + 5, y + sh + 5], int(58 * s), outline=GREEN + (150,), width=5); tag = None
        for i, lg in enumerate(legs):
            a_, b_ = T0 + i * PER, T0 + (i + 1) * PER
            if a_ <= t < b_:
                k = ease((t - a_) / 0.22) * (1 - ease((t - (b_ - 0.18)) / 0.18)); top = y + BLOCKS[i][0]; bot = y + BLOCKS[i][1]
                do.rectangle([x, y + HEADH - 10, x + sw, top], fill=(0, 0, 0, int(150 * k))); do.rectangle([x, bot, x + sw, y + sh], fill=(0, 0, 0, int(150 * k)))
                do.rounded_rectangle([x + 16, top, x + sw - 16, bot], 34, outline=GREEN + (int(255 * k),), width=8); tag = (lg.get('data') or f"LEG {i + 1} OF {n}", k)
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
        if ease((t - 1.7) / 0.3) > 0:
            d.rectangle([0, 0, W, 440 if t < T1 else 600], fill=INK)
            if t < T1 + 1.1:
                f = F(64); tx = sp.get('bar') or f"DAY {sp['day']}  ·  $10 to $10,000"; w = d.textlength(tx, font=f); d.text(((W - w) / 2, 205), tx, font=f, fill=(255, 255, 255)); d.rectangle([(W - w) / 2, 305, (W + w) / 2, 311], fill=GREEN)
            else:
                q = sp.get('question', 'DOES IT HIT?'); fs = int(lerp(150, 118, ease((t - T1 - 1.1) / 0.2)))
                while d.textlength(q, font=F(fs)) > W - 80: fs -= 4
                tc(d, q, F(fs), 175, (255, 255, 255))
        if tag and t < T1:
            lab, k = tag; fs = 46
            while d.textlength(lab, font=F(fs)) > W - 150 and fs > 26: fs -= 2
            f = F(fs); w = d.textlength(lab, font=f); bx = int(lerp(-900, (W - w - 70) / 2, k)); d.rounded_rectangle([bx, 340, bx + w + 70, 424], 28, fill=GREEN); d.text((bx + 35, 350), lab, font=f, fill=(6, 20, 14))
        if t >= T1 + 0.1:
            tc(d, sp.get('final_big') or f"{sp['stake']} to {sp['pays']}", F(120 if LADDER else 96), 350, GREEN if t >= T1 + 1.0 else (255, 255, 255))
            fsub = sp.get('final_sub') or (f"{n} legs. {sp['combined']} combined." if sp.get('combined') else '')
            if fsub: tc(d, fsub, F(44), 508, (200, 215, 208))
    return im
if PREVIEW:
    ts = [0.9, 2.1] + [T0 + PER * (i + 0.5) for i in range(n)] + [T1 + 0.6, DUR - 0.3]
    sh = Image.new('RGB', (270 * len(ts), 480))
    for i, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), (270 * i, 0))
    sh.save(OUT.replace('.mp4', '_preview.jpg'), quality=88); print('preview', len(ts), 'frames, duration', DUR); sys.exit(0)
p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-f', 'lavfi', '-t', str(DUR + 0.5), '-i', 'anullsrc=r=44100:cl=stereo', '-c:v', 'libx264', '-crf', '18', '-preset', 'ultrafast', '-threads', '1',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
try:
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
except BrokenPipeError:
    pass
p.wait()
if p.returncode != 0: print('FAILED: ffmpeg exit', p.returncode); sys.exit(1)
print('done', OUT, os.path.getsize(OUT), 'duration', DUR)
