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

# ---- mouth: driven by the speech sounds, not only loudness ----
CX, HW = 575.0, 86.0            # mouth centre x, half width
LX, LY, RX, RY = 492.0, 876.0, 658.0, 860.0   # mouth corners
SAG = 11.0                      # how far the lip line dips at the centre
CHIN = spec.get('chin', 1068)
X0, X1, Y0, Y1 = 380, 770, 820, CHIN + 80
yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
U = (xx - CX) / HW
SPLIT = LY + (xx - LX) * (RY - LY) / (RX - LX) + SAG * np.clip(1 - U ** 2, 0, 1)
G = np.clip(1 - U ** 2, 0, 1) ** 0.8          # jaw travel across the mouth
G = np.where(np.abs(U) < 1, G, 0)
SIDE = np.exp(-((xx - CX) / 150.0) ** 2)      # chin and beard follow the jaw
TAPER = np.clip((CHIN + 70 - yy) / (CHIN + 70 - SPLIT), 0, 1)
WGT = np.exp(-((xx - CX) / 115.0) ** 2 - ((yy - 884) / 46.0) ** 2)
Bf = B.astype(np.float32)

def sample(sx, sy):
    sx = np.clip(sx, 0, W - 2); sy = np.clip(sy, 0, H - 2)
    x0 = np.floor(sx).astype(int); y0 = np.floor(sy).astype(int)
    fx = (sx - x0)[..., None]; fy = (sy - y0)[..., None]
    return (Bf[y0, x0] * (1 - fx) * (1 - fy) + Bf[y0, x0 + 1] * fx * (1 - fy)
            + Bf[y0 + 1, x0] * (1 - fx) * fy + Bf[y0 + 1, x0 + 1] * fx * fy)

def mouth_frame(d, wd):
    """d = jaw travel in px (negative closes the lips), wd = -1 rounded .. +1 wide."""
    if abs(d) < 0.4 and abs(wd) < 0.05:
        return B
    sx = CX + (xx - CX) / (1 + 0.10 * wd * WGT)
    below = yy >= SPLIT
    dj = d * np.where(d >= 0, np.maximum(G, 0.55 * SIDE * (yy > SPLIT + 26)), G)
    sy = np.where(below, yy - dj * TAPER, yy)
    reg = sample(sx, sy)
    if d > 0.8:
        gap = d * G
        t = (yy - SPLIT) / np.maximum(gap, 1e-3)          # 0 at upper teeth, 1 at lower lip
        inside = np.clip((yy - SPLIT) / 1.6, 0, 1) * np.clip((SPLIT + gap - yy) / 1.6, 0, 1) * (gap > 0.6)
        cav = np.empty_like(reg)
        cav[..., 0] = 34 + 26 * t; cav[..., 1] = 10 + 8 * t; cav[..., 2] = 14 + 10 * t
        if d > 12:                                        # tongue shows on open vowels
            tg = np.clip((t - 0.55) / 0.3, 0, 1) * np.clip(1 - (U / 0.62) ** 2, 0, 1) * min(1.0, (d - 12) / 8)
            cav = cav * (1 - tg[..., None]) + np.array([150, 66, 72], np.float32) * tg[..., None]
        reg = reg * (1 - inside[..., None]) + cav * inside[..., None]
    out = B.copy()
    out[Y0:Y1, X0:X1] = np.clip(reg, 0, 255).astype(np.uint8)
    return out

def speech_track():
    """Per frame: jaw travel d (px) and width wd, read from the voice itself."""
    import wave
    n = NF
    e = np.zeros(n); c1 = np.full(n, 500.0); c2 = np.full(n, 1500.0); hi = np.zeros(n)
    try:
        w = wave.open(AUDIO); sr = w.getframerate(); ch = w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768; w.close()
        if ch > 1: a = a.reshape(-1, ch).mean(1)
        N = 1024; win = np.hanning(N); fr = np.fft.rfftfreq(N, 1.0 / sr)
        m1 = (fr > 250) & (fr < 1000); m2 = (fr > 800) & (fr < 2600); mh = fr > 3500; ma = fr > 120
        for i in range(n):
            c = int((i + 0.5) / FPS * sr); seg = a[max(0, c - N // 2):c + N // 2]
            if len(seg) < N: seg = np.pad(seg, (0, N - len(seg)))
            p = np.abs(np.fft.rfft(seg * win)) ** 2
            tot = p[ma].sum() + 1e-12
            e[i] = np.sqrt(tot); hi[i] = p[mh].sum() / tot
            c1[i] = (fr[m1] * p[m1]).sum() / (p[m1].sum() + 1e-12)
            c2[i] = (fr[m2] * p[m2]).sum() / (p[m2].sum() + 1e-12)
        e = e / (np.percentile(e, 95) + 1e-9)
    except Exception:
        e = np.resize(env, n).astype(float)
    e = np.clip(e, 0, 1)
    d = np.zeros(n); wd = np.zeros(n)
    for i in range(n):
        if e[i] < 0.09:
            d[i] = -9; wd[i] = 0                         # lips together between words
        elif hi[i] > 0.45:
            d[i] = 2.5; wd[i] = 0.7                      # s, f, sh: teeth close, lips wide
        else:
            vow = np.clip((c1[i] - 380) / 330.0, 0, 1)   # ee/oo small, ah large
            d[i] = 4 + (e[i] ** 0.6) * (7 + 17 * vow)
            wd[i] = float(np.clip((c2[i] - 1450) / 420.0, -1, 1))
    ds = np.zeros(n); ws = np.zeros(n); pd, pw = -9.0, 0.0
    for i in range(n):
        k = 0.78 if d[i] > pd else 0.55                  # open fast, close a touch slower
        pd += k * (d[i] - pd); pw += 0.45 * (wd[i] - pw)
        ds[i] = pd; ws[i] = pw
    emph = np.convolve(e, np.ones(9) / 9, mode='same')
    return ds, ws, emph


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

TRACK_D, TRACK_W, EMPH = speech_track()

def render(fi):
    t = fi / FPS
    k = min(fi, NF - 1)
    im = Image.fromarray(mouth_frame(float(TRACK_D[k]), float(TRACK_W[k])))
    # small head movement: slow sway plus a nod on stressed words
    ang = 0.45 * math.sin(t * 1.1) + 0.25 * math.sin(t * 2.3 + 1) - 0.5 * float(EMPH[k])
    im = im.rotate(ang, resample=Image.BICUBIC, center=(540, 1500), translate=(0, 5 * float(EMPH[k])))
    z = 1.035 + 0.05 * (t / DUR)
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
