"""Car-reactive music bed for the SAYARAT video.
A hard half-time beat (150 BPM) with a synthesised V8 woven into it: revs on the risers, gear shifts,
turbo spool and blow-off, backfire pops, tyre screech on the whip transitions, limiter bounce at the end.
Original, synthesised with numpy (no samples, no licences). The bar grid is anchored on B.brand (the logo drop).
Also writes <out>.js with the RPM curve, the kick times and the gear shifts, so the video's HUD reacts to the music.
python3 drive.py <timing.js> <out.wav> <out.js>
"""
import re, sys, wave, json
import numpy as np

SR = 44100
src = open(sys.argv[1], encoding='utf-8').read()
B = {k: float(v) for k, v in re.findall(r'(\w+)\s*:\s*([\d.]+)', src.split('window.B=')[1].split('}')[0])}
DUR = B['end']; N = int(DUR * SR); T = np.arange(N) / SR
rng = np.random.default_rng(5)
import os
CALM = os.environ.get('CALM') == '1'   # CALM=1: no engine / speed sounds, softer drums and a warm pad instead of stabs
BPM = 150.0; BEAT = 60 / BPM; S16 = BEAT / 4

def bus(): return np.zeros((2, N))
DRM, BAS, SYN, ENG, FX = bus(), bus(), bus(), bus(), bus()
def t_(n): return np.arange(n) / SR
def env(n, a=.002, d=.2):
    t = t_(n); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def lp(x, fc):
    fc = np.broadcast_to(np.asarray(fc, float), x.shape); a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a[i] * (x[i] - s); y[i] = s
    return y
def hp(x, fc): return x - lp(x, fc)
def bp(x, lo, hi): return hp(lp(x, hi), lo)
def noise(n): return rng.standard_normal(n)
def add(b, sig, at, g=1.0, pan=0.0):
    i = int(round(at * SR))
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[:N - i] * g
    b[0, i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.41; b[1, i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.41

# ---------- drums / bass / stabs ----------
def kick(g=1.0):
    n = int(.4 * SR); t = t_(n); f = 48 + 160 * np.exp(-t / .028)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .0008, .13) + noise(n) * env(n, .0004, .003) * .5
    return np.tanh(x * (1.4 if CALM else 2.8)) * .85 * g
def snare(g=1.0):
    n = int(.4 * SR); t = t_(n)
    body = np.sin(2 * np.pi * np.cumsum(200 + 80 * np.exp(-t / .02)) / SR) * env(n, .001, .06)
    x = bp(noise(n), 1500, 8000) * env(n, .0008, .14) + body * .7
    return np.tanh(x * 2) * .6 * g
def hat(g=1.0, open_=False):
    n = int((.18 if open_ else .04) * SR); return hp(noise(n), 8500) * env(n, .0004, .07 if open_ else .012) * .17 * g
def reese(f, dur):
    n = int(dur * SR); t = t_(n)
    x = sum(2 * ((t * f * (1 + d)) % 1) - 1 for d in (-.012, 0, .013)) / 3
    x = lp(x, 180 + 900 * (.5 + .5 * np.sin(2 * np.pi * 2.5 * t)))
    return np.tanh(x * (1.1 if CALM else 2.5)) * np.minimum(1, t / .01) * np.minimum(1, (dur - t) / .03) * .55
def stab(freqs, dur=.18):
    n = int(dur * SR); t = t_(n)
    x = sum(2 * ((t * f * (1 + d)) % 1) - 1 for f in freqs for d in (-.008, 0, .008)) / (3 * len(freqs))
    return lp(x, 4000) * env(n, .002, dur * .5) * .5
def impact(g=1.0):
    n = int(2.4 * SR); t = t_(n); f = 30 + 70 * np.exp(-t / .07)
    boom = np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .8) * 2.5)
    return (boom * .85 + hp(noise(n), 3500) * env(n, .001, .45) * .15 + lp(noise(n), 1500) * env(n, .001, .1) * .6) * g
def whoosh(dur=.6, up=True):
    n = int(dur * SR); t = t_(n) / dur; fc = 300 + 6000 * (t if up else 1 - t) ** 1.6
    return hp(lp(noise(n), fc), 150) * np.sin(np.pi * t) ** (1.5 if up else .8) * .5
def riser(dur):
    n = int(dur * SR); t = t_(n) / dur
    return (lp(noise(n), 200 + 8000 * t ** 2) * .5 + np.sin(2 * np.pi * np.cumsum(220 + 900 * t ** 2) / SR) * .12) * t ** 2

# ---------- car sounds ----------
def screech(dur=.7):
    n = int(dur * SR); t = t_(n); f = 2900 + 350 * np.sin(2 * np.pi * 9 * t) + 200 * np.sin(2 * np.pi * 23 * t)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + bp(noise(n), 2200, 4200) * .5
    return tone * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .6 * .5
def blowoff(dur=.5):
    n = int(dur * SR); t = t_(n)
    whistle = np.sin(2 * np.pi * np.cumsum(5200 - 3000 * t / dur) / SR) * .12
    return (hp(noise(n), 2500) * .6 + whistle) * env(n, .003, .11) * .9
def pop(g=1.0):
    n = int(.12 * SR); return np.tanh(lp(noise(n), 900) * env(n, .0005, .02) * 4) * .5 * g
def clunk():
    n = int(.15 * SR); t = t_(n)
    return (np.sin(2 * np.pi * 70 * t) * env(n, .001, .04) + bp(noise(n), 1500, 5000) * env(n, .0005, .006) * .5) * .6

# RPM automation (keyframes) -> the engine, and the HUD gauge in the video
K = [(0, 900), (.25, 900), (.45, 4200), (.9, 1500), (B['cut2'] - .05, 1400), (B['cut2'] + .2, 5200), (B['cut2'] + .8, 1800),
     (B['ask'] - 1.2, 1900), (B['ask'] - .05, 6400), (B['ask'] + .15, 3000), (B['ask'] + 1.5, 2200),
     (B['team'] - .1, 2400), (B['team'] + 1.4, 6200), (B['team'] + 1.55, 4100), (B['team2'] + .2, 6300), (B['team2'] + .35, 4300),
     (B['calc'], 6000), (B['calc'] + .15, 4200), (B['ship'] - .3, 5200), (B['ship'] + .1, 3600),
     (B['brand'] - 1.6, 3800), (B['brand'] - .05, 7800), (B['brand'] + .15, 3400), (B['brand'] + 3, 3000),
     (B['auction'] - .4, 3200), (B['auction'] + .3, 6800), (B['auction'] + .45, 4200), (B['gavel'], 4600),
     (B['sea'] - .3, 4800), (B['sea'] + .9, 7000), (B['sea'] + 1.05, 4600), (B['oman'], 6400), (B['oman'] + .15, 3600),
     (B['pin'], 4000), (B['yard'], 2400), (B['close'] - .9, 2600), (B['close'] + .3, 7600), (DUR - 1.6, 7700), (DUR - .6, 1200), (DUR, 900)]
kt, kr = zip(*sorted(K)); RPM = np.interp(T, kt, kr)
# limiter bounce at the end
lim = (T > B['close'] + .3) & (T < DUR - 1.6); RPM[lim] = 7500 + 300 * np.abs(np.sin(2 * np.pi * 7 * T[lim]))
SHIFTS = [kt[i] for i in range(1, len(kt)) if kr[i] < kr[i - 1] - 1200 and kr[i - 1] > 5000]
def engine():
    f0 = RPM / 60 * 4                      # V8 firing frequency
    ph = 2 * np.pi * np.cumsum(f0) / SR
    x = sum(np.sin(k * ph + k * .7) / k ** .9 for k in range(1, 9)) + .6 * np.sin(.5 * ph)   # burble sub-harmonic
    fire = (.5 + .5 * np.sin(ph)) ** 6
    x = x * (.55 + .45 * fire) + bp(noise(N), 200, 1800) * fire * .35
    load = np.clip(np.gradient(RPM) * SR / 9000, 0, 1)                                         # louder under throttle
    x = lp(np.tanh(x * (1.2 + 1.5 * load)), 900 + RPM * .35)
    lvl = .35 + .45 * np.clip((RPM - 900) / 6000, 0, 1) + .25 * load
    return x * lvl * .55
if not CALM: eng = engine(); ENG[0] += eng * .98; ENG[1] += np.roll(eng, 30) * .98
# turbo spool whistle, follows RPM while it climbs
spool = np.sin(2 * np.pi * np.cumsum(2000 + RPM * .55) / SR) * np.clip(np.gradient(RPM) * SR / 6000, 0, 1) * .06
if not CALM: ENG[0] += spool; ENG[1] += spool
for s in ([] if CALM else SHIFTS):
    add(FX, clunk(), s - .02, .8); add(FX, blowoff(), s, .7, .3)
    for j in range(3): add(FX, pop(.8 - j * .2), s + .06 + j * .07 + rng.random() * .03, 1, -.3 + .3 * j)

# ---------- arrangement on the drop grid ----------
def grid(a, b, step):
    k0 = int(np.ceil((a - B['brand']) / step - 1e-9)); out = []
    while True:
        t = B['brand'] + k0 * step
        if t >= b - 1e-9: break
        out.append((k0, t)); k0 += 1
    return out
E1 = 41.2; semi = lambda s: 2 ** (s / 12)
ROOT = [0, 0, 3, -2]                                   # E E G D per bar
CH = {0: (329.6, 392.0, 493.9), 3: (392.0, 493.9, 587.3), -2: (293.7, 370.0, 440.0)}
KICKS = []
sections = [(0, B['ask'], 0), (B['ask'], B['team'], 1), (B['team'], B['ship'], 2), (B['ship'], B['brand'], 3),
            (B['brand'], B['yard'], 4), (B['yard'], B['close'], 5), (B['close'], DUR - 1.6, 4)]
for a, b, lvl in sections:
    for k, t in grid(a, b, S16):
        st = k % 16; bar = (k // 16) % 4; r = ROOT[bar]
        if lvl == 0:
            if st == 0: add(DRM, kick(.7), t); KICKS.append(t)
            if st % 4 == 2: add(DRM, hat(.5), t)
            continue
        if lvl in (1, 2, 4):
            if st in (0, 6, 10) or (lvl >= 2 and st == 14 and bar % 2): add(DRM, kick(), t); KICKS.append(t)
            if st == 8: add(DRM, snare(.6 if CALM else 1), t)
            if lvl >= 2 and st == 15 and bar == 3: add(DRM, snare(.5), t)
            add(DRM, hat(.95 if st % 4 == 2 else .45, open_=(st == 14)), t, 1, .2 if st % 2 else -.2)
            if lvl >= 2 and bar % 2 and st >= 12: add(DRM, hat(.45), t + S16 / 2, 1, .3)
            if lvl >= 2 and st in (0, 6, 10): add(BAS, reese(E1 * semi(r), S16 * (6 if st == 0 else 4)), t)
            if lvl == 4 and not CALM and st in (2, 6, 10, 14): add(SYN, stab([f * semi(r) for f in CH.get(r, CH[0])]) if r in CH else stab(CH[0]), t, .8, .2 if st % 4 else -.2)
        if lvl == 3:                                   # launch build: snare roll accelerating
            u = (t - a) / max(b - a, 1e-3)
            if st % (2 if u < .5 else 1) == 0: add(DRM, snare(.25 + .75 * u), t)
            if st % 4 == 0: add(DRM, kick(.8), t); KICKS.append(t)
        if lvl == 5 and st == 0: add(BAS, reese(E1, BEAT * 3.5), t, .8); add(DRM, kick(.8), t); KICKS.append(t)

add(FX, riser(1.8), B['ask'] - 1.8, .6); add(FX, impact(.8), B['ask'])
add(FX, riser(2.0), B['brand'] - 2.0, .9); add(FX, impact(1.25), B['brand'])
if not CALM: add(FX, screech(.75), B['ship'] - .35, .9, -.4); add(FX, screech(.8), B['sea'] - .4, .9, .4)
else: add(FX, whoosh(.6), B['ship'] - .3, .6, -.3); add(FX, whoosh(.6), B['sea'] - .3, .6, .3)
for k_, g in (('cut2', .5), ('team', .6), ('team2', .45), ('team3', .45), ('calc', .45), ('auction', .55), ('oman', .55), ('yard', .55), ('yard2', .45)):
    if k_ in B: add(FX, whoosh(.5), B[k_] - .25, g, .3)
add(FX, impact(.9), B['gavel']); add(FX, impact(.7), B['pin'] + .1)
add(FX, riser(1.0), B['close'] - 1.0, .8); add(FX, impact(1.2), B['close'] + .35)
add(FX, impact(.8), DUR - 1.6)
if not CALM: add(FX, blowoff(.7), DUR - 1.55, .9)

kd = lp(np.abs(DRM).sum(0), 25); duck = 1 - .45 * np.clip(kd / (kd.max() + 1e-9) * 3, 0, 1)
if CALM:   # warm pad under everything, chords follow the bass roots
    def pad(freqs, dur):
        n = int(dur * SR); t = t_(n); x = sum(np.sin(2 * np.pi * f * (1 + d) * t) for f in freqs for d in (-.003, .003)) / (2 * len(freqs))
        return x * np.minimum(1, t / .6) * np.minimum(1, (dur - t) / .6) * .5
    for k, t in grid(0, DUR - 1.0, 4 * BEAT):
        r = ROOT[k % 4]; add(SYN, pad([f / 2 * semi(r) for f in CH[0]], 4 * BEAT + .6), t, .9)
    mix = DRM * .7 + BAS * duck * .8 + SYN * 1.0 + FX * .55
    mix /= np.max(np.abs(mix)) + 1e-9; mix = np.tanh(mix * 1.1) / np.tanh(1.1)
else:
    mix = DRM * 1.0 + BAS * duck * 1.05 + SYN * .7 + ENG * .85 + FX * .8
    mix /= np.max(np.abs(mix)) + 1e-9; mix = np.tanh(mix * 1.7) / np.tanh(1.7)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
pcm = (mix.T * .9 * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
fps = 30; rr = RPM[::SR // fps][:int(DUR * fps) + 1]
open(sys.argv[3], 'w').write('/* written by src/drive.py: engine RPM per frame (30 fps), kick and gear-shift times, for the HUD */\nwindow.DRIVE=' +
    json.dumps({'fps': fps, 'rpm': [int(x) for x in rr], 'kicks': [round(k, 3) for k in sorted(KICKS)], 'shifts': [round(s, 3) for s in SHIFTS]}) + ';\n')
print('saved', sys.argv[2], f'{DUR}s', len(KICKS), 'kicks', len(SHIFTS), 'shifts')
