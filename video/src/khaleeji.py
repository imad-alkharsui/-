"""Arabic / Khaleeji trap music bed for the SAYARAT video: plucked oud-like melody in maqam Hijaz,
darbuka on a maqsum rhythm, 808 sub, trap hats and a string drone.
Original, synthesised with numpy (no samples, no licences). Beat grid anchored on B.brand (the logo drop).
python3 khaleeji.py <timing.js> <out.wav>
"""
import re, sys, wave
import numpy as np

SR = 44100
src = open(sys.argv[1], encoding='utf-8').read()
B = {k: float(v) for k, v in re.findall(r'(\w+)\s*:\s*([\d.]+)', src.split('window.B=')[1].split('}')[0])}
DUR = B['end']; N = int(DUR * SR)
rng = np.random.default_rng(23)
BPM = 96.0; BEAT = 60 / BPM; S16 = BEAT / 4

def bus(): return np.zeros((2, N))
OUD, PERC, SUB, PAD, FX = bus(), bus(), bus(), bus(), bus()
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
def add(b, sig, at, g=1.0, pan=0.0):
    i = int(round(at * SR))
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[:N - i] * g
    b[0, i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.41; b[1, i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.41

# ---------- instruments ----------
def pluck(f, dur=.9, bright=.55):
    """Karplus-Strong string, plus a short pick click: reads as oud / qanun"""
    n = int(dur * SR); p = max(2, int(SR / f)); buf = lp(noise(p), 2500 + 5000 * bright); out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]; j = (i + 1) % p
        buf[i % p] = .5 * (buf[i % p] + buf[j]) * .996
    click = hp(noise(int(.006 * SR)), 2000) * .3
    out[:len(click)] += click
    return np.tanh(out * 1.3) * env(n, .001, dur * .45) * .6
def doum(g=1.0):
    n = int(.5 * SR); t = t_(n); f = 85 + 60 * np.exp(-t / .03)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .22) + lp(noise(n), 400) * env(n, .001, .03) * .5
    return np.tanh(x * 1.6) * .75 * g
def tak(g=1.0):
    n = int(.18 * SR); t = t_(n)
    ring = np.sin(2 * np.pi * 720 * t) * env(n, .0005, .03) + np.sin(2 * np.pi * 1130 * t) * env(n, .0005, .02) * .5
    x = hp(lp(noise(n), 9000), 2500) * env(n, .0004, .018) + ring * .5
    return x * .5 * g
def k808(f, dur, glide=0.0):
    n = int(dur * SR); t = t_(n); fr = f * (1 + glide * np.exp(-t / .07)) * (1 + .7 * np.exp(-t / .012))
    return np.tanh(np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, .002, dur * .6) * 2.6) * .6
def clap():
    n = int(.3 * SR); x = hp(lp(noise(n), 3000), 900); e = np.zeros(n)
    for k, o in enumerate((0, .012, .024)): i = int(o * SR); e[i:] += env(n - i, .0005, .012 if k < 2 else .1)
    return x * e * .6
def hat(g=1.0):
    n = int(.04 * SR); return hp(noise(n), 8000) * env(n, .0004, .012) * .17 * g
def drone(freqs, dur, fc=900):
    n = int(dur * SR); t = t_(n)
    x = sum(2 * ((t * f * (1 + d)) % 1) - 1 for f in freqs for d in (-.005, 0, .005)) / (3 * len(freqs))
    a = np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / .8); return lp(x, fc) * a * .45
def impact(g=1.0):
    n = int(2.4 * SR); t = t_(n); f = 30 + 70 * np.exp(-t / .07)
    boom = np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .8) * 2.2)
    crash = hp(noise(n), 3500) * env(n, .001, .5) * .14 + lp(noise(n), 1500) * env(n, .001, .1) * .5
    return (boom * .85 + crash) * g
def whoosh(dur=.6, up=True):
    n = int(dur * SR); t = t_(n) / dur; fc = 300 + 6000 * (t if up else 1 - t) ** 1.6
    return hp(lp(noise(n), fc), 150) * np.sin(np.pi * t) ** (1.5 if up else .8) * .5
def riser(dur):
    n = int(dur * SR); t = t_(n) / dur
    return (lp(noise(n), 200 + 7000 * t ** 2) * .5 + np.sin(2 * np.pi * np.cumsum(200 + 700 * t ** 2) / SR) * .15) * t ** 2

# ---------- maqam Hijaz on D ----------
D3 = 146.83
HJ = [0, 1, 4, 5, 7, 8, 10, 12, 13, 16]          # D Eb F# G A Bb C D Eb F#
note = lambda deg, octv=0: D3 * 2 ** ((HJ[deg % 7] + 12 * (deg // 7) + 12 * octv) / 12)
# 2-bar melody, 16ths (None = rest); degrees in the scale
MEL = [[7, None, 6, 7, 5, None, 4, None, 5, 4, 2, None, 1, None, 0, None],
       [0, None, 1, 2, 4, None, 2, 4, 5, None, 4, 5, 7, None, None, None]]
MEL2 = [[9, None, 8, 9, 7, None, 6, 7, 8, None, 7, None, 5, 4, 5, None],
        [4, None, 5, 4, 2, None, 1, 2, 4, None, 2, None, 1, None, 0, None]]
BASSL = [[0, None, None, None, None, None, 0, None, None, None, 3, None, None, None, None, None],
         [5, None, None, None, None, None, 4, None, 1, None, None, None, 0, None, None, None]]
MAQSUM = {0: 'D', 2: 'T', 6: 'T', 8: 'D', 12: 'T'}          # doum / tak on the 16th grid
FILL = {4: 'k', 10: 'k', 14: 'k', 15: 'k'}

def grid(a, b, step):
    k0 = int(np.ceil((a - B['brand']) / step - 1e-9)); out = []
    while True:
        t = B['brand'] + k0 * step
        if t >= b - 1e-9: break
        out.append((k0, t)); k0 += 1
    return out

sections = [(0, B['ask'], 0), (B['ask'], B['team'], 1), (B['team'], B['ship'], 2), (B['ship'], B['brand'], 3),
            (B['brand'], B['yard'], 4), (B['yard'], B['close'], 5), (B['close'], DUR - 1.2, 4)]
for a, b, lvl in sections:
    add(PAD, drone((note(0, -1), note(4, -1), note(0)), b - a + .5, 600 if lvl < 2 else 1100), a, .55 if lvl else .7)
    for k, t in grid(a, b, S16):
        st = k % 16; bar = (k // 16) % 2; phrase = (k // 32) % 2
        mel = (MEL2 if (lvl == 4 and phrase) else MEL)[bar][st]
        if mel is not None and lvl != 3:
            add(OUD, pluck(note(mel), .9 if lvl < 4 else .7, .45 if lvl < 2 else .65), t, .8 if lvl else .6, -.2)
            if lvl == 4: add(OUD, pluck(note(mel, 1), .5, .8), t + .012, .3, .35)     # qanun double, octave up
        if lvl >= 1 and lvl != 5:
            d = MAQSUM.get(st)
            if d == 'D': add(PERC, doum(), t, 1, -.1)
            elif d == 'T': add(PERC, tak(), t, 1, .15)
            elif lvl >= 2 and st in FILL: add(PERC, tak(.45), t, 1, .3)
        if lvl in (2, 4):
            if st in (4, 12): add(PERC, clap(), t, .8)
            add(PERC, hat(.9 if st % 2 == 0 else .5), t, 1, .25)
            if bar == 1 and st >= 12: add(PERC, hat(.5), t + S16 / 3, 1, -.25); add(PERC, hat(.5), t + 2 * S16 / 3, 1, .25)
            bl = BASSL[bar][st]
            if bl is not None: add(SUB, k808(note(bl, -2), S16 * 6, glide=.3 if st == 0 and bar == 1 else 0), t)
        if lvl == 3:                                  # build: darbuka roll that speeds up
            u = (t - a) / max(b - a, 1e-3)
            add(PERC, tak(.3 + .7 * u), t, 1, .2 if st % 2 else -.2)
            if u > .5: add(PERC, tak(.4 + .6 * u), t + S16 / 2, 1, 0)
        if lvl == 5 and st == 0: add(SUB, k808(note(0, -2), BEAT * 3), t, .8)
        if lvl == 5 and st in (0, 6, 10): add(OUD, pluck(note([0, 4, 7][[0, 6, 10].index(st)]), 1.2, .4), t, .7)

# intro hits on the footage cuts
add(SUB, k808(note(0, -2), 1.4, glide=.4), 0, .9); add(FX, impact(.5), 0)
add(SUB, k808(note(1, -2), 1.0, glide=.4), B['cut2'], .8)
add(FX, riser(1.8), B['ask'] - 1.8, .6); add(FX, whoosh(.6, False), B['ask'], .8, -.3)
add(FX, riser(2.0), B['brand'] - 2.0, .8); add(FX, impact(1.2), B['brand'])
for k_, g in (('cut2', .5), ('team', .6), ('team2', .45), ('team3', .45), ('calc', .45), ('ship', .6), ('auction', .55), ('sea', .6), ('oman', .55), ('yard', .55), ('yard2', .45)):
    if k_ in B: add(FX, whoosh(.5), B[k_] - .25, g, .3)
add(FX, impact(.85), B['gavel']); add(FX, impact(.65), B['pin'] + .1)
add(FX, riser(1.0), B['close'] - 1.0, .7); add(FX, impact(1.1), B['close'] + .35)
add(SUB, k808(note(0, -2), 2.5), DUR - 1.2, .9); add(OUD, pluck(note(0), 2.0, .4), DUR - 1.2, .9); add(FX, impact(.7), DUR - 1.2)

kd = lp(np.abs(PERC).sum(0), 25); duck = 1 - .4 * np.clip(kd / (kd.max() + 1e-9) * 3, 0, 1)
mix = OUD * 1.0 + PERC * .95 + SUB * duck * 1.1 + PAD * .5 + FX * .75
mix /= np.max(np.abs(mix)) + 1e-9; mix = np.tanh(mix * 1.6) / np.tanh(1.6)
fo = int(1.2 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
pcm = (mix.T * .9 * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('saved', sys.argv[2], f'{DUR}s')
