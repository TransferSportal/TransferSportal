#!/usr/bin/env python3
"""Interview-style host reel renderer.
usage: render.py BASE.png SPEC.json ENV.npy AUDIO.wav OUT.mp4 FFMPEG [--preview t1,t2]
"""
import sys, json, os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE, SPEC, ENV, AUDIO, OUT, FFMPEG = sys.argv[1:7]
PREVIEW = None
if '--preview' in sys.argv:
    PREVIEW = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]
W, H, FPS = 1080, 1920, 30
GREEN = (34, 211, 107)
spec = json.load(open(SPEC))
lines = spec['lines']
env = np.load(ENV)
DUR = float(spec.get('duration') or (lines[-1]['end'] + 0.9))
NF = int(DUR * FPS)
B = np.asarray(Image.open(BASE).convert('RGB').resize((W, H), Image.LANCZOS)).copy()

def font(size):
    for p in [os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Poppins-Bold.ttf'),
              '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/usr/local/lib/python3.13/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-Bold.ttf']:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

MX, MY = spec.get('mouth', [564, 892])
CHIN = spec.get('chin', 1068)
X0, X1, Y0, Y1 = MX - 215, MX + 215, MY - 70, CHIN + 70
yy, xx = np.mgrid[Y0:Y1, X0:X1]
wx = np.exp(-((xx - MX) / 150.0) ** 2)
ramp = np.clip((yy - (MY - 8)) / 34.0, 0, 1)
taper = 1 - np.clip((yy - (CHIN - 30)) / 70.0, 0, 1)
WARP = ramp * taper * wx

def mouth_frame(o):
    if o < 0.8:
        return B
    src = yy - o * WARP
    y0 = np.clip(np.floor(src).astype(int), 0, H - 2)
    f = (src - y0)[..., None]
    reg = (B[y0, xx].astype(np.float32) * (1 - f) + B[y0 + 1, xx].astype(np.float32) * f)
    out = B.copy()
    out[Y0:Y1, X0:X1] = reg.astype(np.uint8)
    if o > 3:
        im = Image.fromarray(out[Y0:Y1, X0:X1])
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx, cy = MX - X0, (MY - Y0) + 4 + o * 0.42
        rx = 58 + 14 * min(1, o / 22)
        ry = max(3, o * 0.50)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(46, 14, 20, 255))
        if o > 9:
            d.rectangle([cx - rx * 0.62, cy - ry + 1, cx + rx * 0.62, cy - ry + ry * 0.38], fill=(226, 220, 208, 235))
        if o > 14:
            d.ellipse([cx - rx * 0.4, cy + ry * 0.15, cx + rx * 0.4, cy + ry * 0.85], fill=(150, 62, 66, 200))
        lay = lay.filter(ImageFilter.GaussianBlur(2.2))
        im = Image.alpha_composite(im.convert('RGBA'), lay).convert('RGB')
        out[Y0:Y1, X0:X1] = np.asarray(im)
    return out

def rounded(d, box, r, fill):
    d.rounded_rectangle(box, r, fill=fill)

def wrap(d, text, fnt, maxw):
    words, cur, out = text.split(), '', []
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def centered(d, text, fnt, y, fill, cx=W // 2, shadow=True):
    w = d.textlength(text, font=fnt)
    if shadow:
        d.text((cx - w / 2 + 3, y + 4), text, font=fnt, fill=(0, 0, 0, 200))
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)

def header():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for y in range(0, 300):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * (1 - y / 300))))
    d.ellipse([48, 66, 76, 94], fill=GREEN + (255,))
    d.text((92, 58), 'TRANSFERSPORTAL', font=font(40), fill=(255, 255, 255, 255))
    return lay

HEAD = header()

def title_layer(title):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    small, big = title
    sf = font(40)
    tw = d.textlength(small, font=sf)
    rounded(d, [W // 2 - tw / 2 - 28, 140, W // 2 + tw / 2 + 28, 206], 33, GREEN + (255,))
    d.text((W // 2 - tw / 2, 146), small, font=sf, fill=(8, 12, 10, 255))
    size = 170
    bf = font(size)
    while d.textlength(big, font=bf) > W - 90 and size > 60:
        size -= 6; bf = font(size)
    centered(d, big, bf, 215, (255, 255, 255, 255))
    return lay

def cards_layer(cards):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y = 1120
    nf = font(40)
    for label, right in cards:
        rounded(d, [60, y, W - 60, y + 78], 22, (8, 12, 10, 215))
        d.rectangle([60, y + 14, 68, y + 64], fill=GREEN + (255,))
        d.text((92, y + 17), label, font=nf, fill=(255, 255, 255, 255))
        rw = d.textlength(right, font=nf)
        d.text((W - 92 - rw, y + 17), right, font=nf, fill=GREEN + (255,))
        y += 92
    return lay

def caption_layer(text):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cf = font(58)
    rows = wrap(d, text, cf, W - 200)
    hbox = 40 + 76 * len(rows)
    y0 = 1640 - hbox
    rounded(d, [50, y0, W - 50, 1640], 34, (0, 0, 0, 175))
    yy_ = y0 + 22
    for r in rows:
        centered(d, r, cf, yy_, (255, 255, 255, 255), shadow=False)
        yy_ += 76
    return lay

def footer():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    centered(d, "Model's read, not a lock. 21+. 1-800-GAMBLER.", font(26), 1660, (255, 255, 255, 190), shadow=True)
    return lay

FOOT = footer()
layers = []
for ln in lines:
    L = Image.alpha_composite(HEAD, FOOT)
    if ln.get('title'):
        L = Image.alpha_composite(L, title_layer(ln['title']))
    if ln.get('cards'):
        L = Image.alpha_composite(L, cards_layer(ln['cards']))
    L = Image.alpha_composite(L, caption_layer(ln['text']))
    layers.append(L)
IDLE = Image.alpha_composite(HEAD, FOOT)
if lines[0].get('title'):
    IDLE = Image.alpha_composite(IDLE, title_layer(lines[0]['title']))

def layer_at(t):
    for i, ln in enumerate(lines):
        if ln['start'] - 0.05 <= t <= ln['end'] + 0.25:
            return layers[i]
    return None

def render(fi):
    t = fi / FPS
    e = float(env[min(fi, len(env) - 1)]) if len(env) else 0.0
    o = 0.0 if e < 0.10 else 3 + 23 * min(1.0, e)
    im = Image.fromarray(mouth_frame(o))
    z = 1.0 + 0.05 * (t / DUR)
    cw, ch = W / z, H / z
    cx = W / 2 + 7 * math.sin(t * 0.9)
    cy = H / 2 + 5 * math.sin(t * 0.7 + 1)
    l = min(max(cx - cw / 2, 0), W - cw)
    tp = min(max(cy - ch / 2, 0), H - ch)
    im = im.crop((int(l), int(tp), int(l + cw), int(tp + ch))).resize((W, H), Image.BILINEAR).convert('RGBA')
    L = layer_at(t)
    if L is None:
        L = IDLE if t < lines[0]['start'] else Image.alpha_composite(HEAD, FOOT)
    return Image.alpha_composite(im, L).convert('RGB')

if PREVIEW:
    for k, pt in enumerate(PREVIEW):
        render(int(pt * FPS)).save(OUT.replace('.mp4', '_p%d.jpg' % k), quality=88)
    sys.exit(0)

cmd = [FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
       '-i', AUDIO, '-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '23',
       '-threads', '2', '-c:a', 'aac', '-b:a', '128k', '-t', '%.2f' % DUR, '-movflags', '+faststart', OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for fi in range(NF):
    p.stdin.write(np.asarray(render(fi)).tobytes())
p.stdin.close()
p.wait()
print('done', OUT, os.path.getsize(OUT))
