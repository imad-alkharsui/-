"""Drift-phonk style music bed for the SAYARAT video: cowbell riff, distorted 808, hard drums.
Original, synthesised with numpy (no samples, no licences). Beat times come from build/assets/timing.js;
the bar grid is anchored on B.brand so the drop lands exactly on the logo.
python3 phonk.py <timing.js> <out.wav>
"""
import re, sys, wave
import numpy as np

SR = 44100
src = open(sys.argv[1], encoding='utf-8').read()
B = {k: float(v) for k, v in re.findall(r'(\w+)\s*:\s*([\d.]+)', src.split('window.B=')[1].split('}')[0])}
DUR = B['end']; N = int(DUR * SR)
rng = np.random.default_rng(11)
BPM = 140.0; BEAT = 60 / BPM; S16 = BEAT / 4

def bus(): return np.zeros((2, N))
COW, DRM, SUB, FX = bus(), bus(), bus(), bus()

def t_(n): return np.arange(n) / SR
def env(n, a=.002, d=.2):
    t = t_(n); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def lp(x, fc):
    fc = np.broadcast_to(np.asarray(fc, float), x.shape); a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a[i] * (x[i] - s); y[i] = s
    return y
def hp(x, fc): return x - lp(x, fc)
def noise(n): return rng.standard_normal(n)
def sq(f, n): return np.sign(np.sin(2 * np.pi * f * t_(n)))
def add(b, sig, at, g=1.0, pan=0.0):
    i = int(round(at * SR))
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[:N - i] * g
    b[0, i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.41; b[1, i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.41

# ---------- instruments ----------
def cowbell(f, d=.22):
    n = int(.4 * SR); x = sq(f, n) * .6 + sq(f * 1.48, n) * .4
    x = hp(x, 450); return np.tanh(x * 1.5) * (env(n, .0008, .02) * .5 + env(n, .001, d) * .5) * .35
def k808(f, dur, glide=0.0):
    n = int(dur * SR); t = t_(n); fr = f * (1 + glide * np.exp(-t / .06)) * (1 + .9 * np.exp(-t / .012))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, .002, dur * .55)
    return np.tanh(x * 3.2) * .55
def kick(g=1.0):
    n = int(.35 * SR); t = t_(n); f = 50 + 140 * np.exp(-t / .03)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .0008, .11) + noise(n) * env(n, .0004, .003) * .4
    return np.tanh(x * 2.2) * .8 * g
def snare(g=1.0):
    n = int(.32 * SR); t = t_(n); body = np.sin(2 * np.pi * 190 * t) * env(n, .001, .05)
    x = hp(lp(noise(n), 6000), 1200) * env(n, .0008, .11) + body * .6
    return np.tanh(x * 1.8) * .55 * g
def hat(open_=False, g=1.0):
    n = int((.2 if open_ else .045) * SR); return hp(noise(n), 8000) * env(n, .0004, .08 if open_ else .014) * .18 * g
def impact(g=1.0):
    n = int(2.4 * SR); t = t_(n); f = 30 + 70 * np.exp(-t / .07)
    boom = np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .8) * 2.5)
    crash = hp(noise(n), 3500) * env(n, .001, .5) * .16 + lp(noise(n), 1500) * env(n, .001, .1) * .6
    return (boom * .85 + crash) * g
def whoosh(dur=.6, up=True):
    n = int(dur * SR); t = t_(n) / dur; fc = 300 + 6000 * (t if up else 1 - t) ** 1.6
    return hp(lp(noise(n), fc), 150) * np.sin(np.pi * t) ** (1.5 if up else .8) * .5
def riser(dur):
    n = int(dur * SR); t = t_(n) / dur
    tone = np.sin(2 * np.pi * np.cumsum(180 + 900 * t ** 2) / SR) * .18
    return (lp(noise(n), 200 + 8000 * t ** 2) * .5 + tone) * t ** 2
def reverse_cym(dur=1.0):
    n = int(dur * SR); t = t_(n) / dur; return hp(noise(n), 4000) * t ** 3 * .35

# ---------- grid anchored on the drop ----------
def grid(a, b, step):
    k0 = int(np.ceil((a - B['brand']) / step - 1e-9)); out = []
    while True:
        t = B['brand'] + k0 * step
        if t >= b - 1e-9: break
        out.append((k0, t)); k0 += 1
    return out
E = 82.41  # E2
semi = lambda s: 2 ** (s / 12)
# cowbell riff (16 sixteenths, two bars of variation), in E phrygian-ish minor
RIFF = [[0, None, 0, None, 3, None, 0, 7, None, 5, None, 3, None, 1, None, 0],
        [0, None, 0, None, 3, None, 0, 7, None, 8, None, 7, 5, None, 3, None]]
BASS = [[0, None, None, 0, None, None, 3, None, None, None, 0, None, -2, None, None, None],
        [0, None, None, 0, None, None, 5, None, None, 3, None, None, 1, None, None, None]]

sections = [  # (from, to, level) 0 intro, 1 groove, 2 full, 3 build, 4 drop, 5 break
    (0, B['ask'], 0), (B['ask'], B['team'], 1), (B['team'], B['ship'], 2),
    (B['ship'], B['brand'], 3), (B['brand'], B['yard'], 4), (B['yard'], B['close'], 5), (B['close'], DUR - 1.2, 4)]

for a, b, lvl in sections:
    for k, t in grid(a, b, S16):
        st = k % 16; bar = (k // 16) % 2
        n = RIFF[bar][st]
        if n is not None:
            add(COW, cowbell(587.3 * semi(n), .18 if lvl < 4 else .24), t, .9 if lvl >= 2 else .7, .15 if st % 2 else -.15)
            if lvl == 4: add(COW, cowbell(587.3 * 2 * semi(n), .12), t, .25, .4)
        if lvl >= 1 and lvl != 5:
            if st in (0, 10) or (lvl >= 2 and st == 7): add(DRM, kick(1.0 if lvl >= 2 else .8), t)
            if lvl >= 2 and st == 8: add(DRM, snare(), t)
            hg = .9 if st % 4 == 2 else .55
            if lvl >= 2 or st % 2 == 0: add(DRM, hat(g=hg), t, 1, .25 if st % 4 == 2 else -.2)
            if lvl >= 2 and bar == 1 and st >= 12: add(DRM, hat(g=.5), t + S16 / 2, 1, .3)      # hat roll
        if lvl in (2, 4):
            bn = BASS[bar][st]
            if bn is not None: add(SUB, k808(E / 2 * semi(bn), S16 * 5, glide=.35 if st == 6 else 0), t, 1.0)
        if lvl == 5 and st == 0: add(SUB, k808(E / 2, BEAT * 3), t, .8)
        if lvl == 3 and st % 2 == 0:
            add(DRM, snare(.25 + .75 * (t - a) / (b - a)), t)                                  # snare build
            if t > b - BEAT * 2: add(DRM, snare(.6), t + S16)

# intro: 808 hits on the footage cuts, riser into the question
add(SUB, k808(E / 2, 1.2, glide=.5), 0, .9); add(FX, impact(.6), 0)
add(SUB, k808(E / 2 * semi(3), 1.0, glide=.5), B['cut2'], .8)
add(FX, riser(1.8), B['ask'] - 1.8, .7); add(FX, whoosh(.6, False), B['ask'], .9, -.3)
# build -> drop
add(FX, riser(2.0), B['brand'] - 2.0, .9); add(FX, reverse_cym(1.2), B['brand'] - 1.2, 1)
add(FX, impact(1.2), B['brand'])
# scene effects
for k_, g in (('cut2', .6), ('team', .7), ('team2', .5), ('team3', .5), ('calc', .5), ('ship', .7), ('auction', .6), ('sea', .7), ('oman', .6), ('yard', .6), ('yard2', .5)):
    if k_ in B: add(FX, whoosh(.5), B[k_] - .25, g, .3)
add(FX, impact(.9), B['gavel']); add(FX, impact(.7), B['pin'] + .1)
add(FX, riser(1.0), B['close'] - 1.0, .8); add(FX, impact(1.2), B['close'] + .35)
add(SUB, k808(E / 2, 2.5), DUR - 1.2, .9); add(FX, impact(.8), DUR - 1.2)

# ---------- mix ----------
fc = np.interp(np.arange(N) / SR, [0, B['ask'] - .1, B['ask'], B['team'], B['brand'] - .05, B['brand']], [700, 1800, 2600, 5000, 5000, 12000])
COW = np.stack([lp(COW[0], fc), lp(COW[1], fc)])
# 808 ducks under the kick
kd = np.abs(DRM).sum(0); kd = lp(kd, 25); duck = 1 - .5 * np.clip(kd / (kd.max() + 1e-9) * 3, 0, 1)
mix = COW * 1.0 + DRM * 1.0 + SUB * duck * 1.15 + FX * .8
mix /= np.max(np.abs(mix)) + 1e-9; mix = np.tanh(mix * 1.8) / np.tanh(1.8)
fo = int(1.2 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
pcm = (mix.T * .9 * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('saved', sys.argv[2], f'{DUR}s')
