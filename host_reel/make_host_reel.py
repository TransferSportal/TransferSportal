#!/usr/bin/env python3
"""Build a host reel: TTS voice, mouth envelope, calm bed, then render.py.
usage: make_host_reel.py LINES.json OUTDIR FFMPEG
LINES.json = [{"text": caption words, "say": optional spoken spelling, "title": [small, big], "cards": [[label, right], ...]}]
Writes OUTDIR/reel.mp4, OUTDIR/spec.json. Needs: pip install edge-tts, numpy, pillow.
"""
import sys, os, json, subprocess, wave, time
import numpy as np
LINES, OUT, FF = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
lines = json.load(open(LINES))
SR, FPS, GAP = 24000, 30, 0.18
VOICE = 'en-US-AndrewMultilingualNeural'
segs, t = [], 0.35
for i, ln in enumerate(lines):
    mp3 = os.path.join(OUT, f'l{i}.mp3'); wav = os.path.join(OUT, f'l{i}.wav')
    spoken = ln.get('say') or ln['text']
    ok, last = False, ''
    for attempt in range(6):
        if os.path.exists(mp3): os.remove(mp3)
        try:
            r = subprocess.run(['edge-tts', '--voice', VOICE, '--rate=+3%', '--text', spoken, '--write-media', mp3], capture_output=True, text=True, timeout=90)
            last = r.stderr[-200:]
            if r.returncode == 0 and os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
                ok = True; break
        except subprocess.TimeoutExpired:
            last = 'timeout'
        time.sleep(6 * (attempt + 1))
    if not ok:
        sys.exit('TTS FAILED after 6 tries: ' + last)
    time.sleep(2)
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', mp3, '-ar', str(SR), '-ac', '1', wav], check=True)
    w = wave.open(wav); n = w.getnframes(); a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768; w.close()
    segs.append((t, a)); ln['start'] = t; ln['end'] = t + len(a) / SR; t = ln['end'] + GAP
dur = round(t + 0.9, 2)
voice = np.zeros(int(dur * SR), dtype=np.float32)
for st, a in segs:
    s0 = int(st * SR); voice[s0:s0 + len(a)] += a
pk = np.abs(voice).max()
if pk > 0: voice = voice / pk * 0.95
# mouth envelope per frame
nf = int(dur * FPS); spf = SR // FPS
env = np.array([np.sqrt(np.mean(voice[i * spf:(i + 1) * spf] ** 2)) if i * spf < len(voice) else 0 for i in range(nf)])
env = env / (np.percentile(env, 97) + 1e-9)
env = np.clip(env, 0, 1)
env = np.convolve(env, [0.25, 0.5, 0.25], mode='same')
np.save(os.path.join(OUT, 'env.npy'), env)
# original calm bed (no copyrighted music)
tt = np.arange(len(voice)) / SR
bed = np.zeros_like(tt)
for f, g in [(110.0, 1.0), (164.81, 0.8), (220.0, 0.7), (261.63, 0.5), (329.63, 0.4)]:
    bed += g * np.sin(2 * np.pi * f * tt) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * tt + f))
bed = bed / np.abs(bed).max()
fade = np.clip(np.minimum(tt, dur - tt) / 1.2, 0, 1)
mix = np.clip(voice + 0.11 * bed * fade, -1, 1)
wp = os.path.join(OUT, 'mix.wav'); w = wave.open(wp, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
spec = {'mouth': [564, 892], 'chin': 1068, 'duration': dur, 'lines': lines}
json.dump(spec, open(os.path.join(OUT, 'spec.json'), 'w'))
r = subprocess.run([sys.executable, os.path.join(HERE, 'render.py'), os.path.join(HERE, 'host_hi.png'), os.path.join(OUT, 'spec.json'),
                    os.path.join(OUT, 'env.npy'), wp, os.path.join(OUT, 'reel.mp4'), FF], capture_output=True, text=True, timeout=900)
print(r.stdout[-300:], r.stderr[-300:])
sys.exit(0 if os.path.exists(os.path.join(OUT, 'reel.mp4')) else 'RENDER FAILED')
