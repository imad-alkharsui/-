"""Original music bed + sound effects for the SAYARAT video, synthesised with numpy (no samples, no licences).
Reads the beat times from build/assets/timing.js and writes build/assets/music.wav (36 s, 44.1 kHz stereo).
python3 music.py <timing.js> <out.wav>
"""
import re, sys, wave
import numpy as np

SR = 44100
src = open(sys.argv[1], encoding='utf-8').read()
B = {k: float(v) for k, v in re.findall(r'(\w+)\s*:\s*([\d.]+)', src.split('window.B=')[1].split('}')[0])}
DUR = B['end']
N = int(DUR * SR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)
BPM = 120.0; BEAT = 60 / BPM          # 0.5 s, so 17.0 (the brand drop) and 32.0 (the close) sit on the grid

def t_(n): return np.arange(n) / SR
def env(n, a=0.002, d=0.2):
    t = t_(n); e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d); return e
def lp(x, fc):
    """one-pole low-pass; fc may be an array (time-varying)"""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a[i] * (x[i] - s); y[i] = s
    return y
def hp(x, fc): return x - lp(x, fc)
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[:N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.41; R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.41
def noise(n): return rng.standard_normal(n)
def saw(f, n, det=0.0):
    t = t_(n); return 2 * ((t * f * (1 + det)) % 1) - 1

# ---------- instruments ----------
def kick(g=1.0):
    n = int(.45 * SR); t = t_(n); f = 45 + 110 * np.exp(-t / .035)
    ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) * env(n, .001, .16) * g + noise(n) * env(n, .0005, .004) * .25
def clap():
    n = int(.3 * SR); x = noise(n); x = hp(lp(x, 2600), 900)
    e = np.zeros(n)
    for k, o in enumerate((0, .011, .022)): i = int(o * SR); e[i:] += env(n - i, .0005, .012 if k < 2 else .09)
    return x * e * .7
def hat(open_=False):
    n = int((.22 if open_ else .05) * SR); return hp(noise(n), 7000) * env(n, .0005, .09 if open_ else .018) * .16
def bass(freq, dur):
    n = int(dur * SR); x = saw(freq, n) + saw(freq, n, .006)
    return lp(x, 220 + 500 * env(n, .002, .08)) * env(n, .004, dur * .9) * .8
def pad(freqs, dur, fc=900):
    n = int(dur * SR); x = sum(saw(f, n, d) for f in freqs for d in (-.004, .004)) / (2 * len(freqs))
    a = np.minimum(1, t_(n) / .8) * np.minimum(1, (dur - t_(n)) / .8); return lp(x, fc) * a * .55
def impact(g=1.0):
    n = int(2.2 * SR); t = t_(n); f = 32 + 60 * np.exp(-t / .08)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .7)
    crash = hp(noise(n), 3000) * env(n, .001, .45) * .18 + lp(noise(n), 1800) * env(n, .001, .12) * .6
    return (boom * .9 + crash) * g
def whoosh(dur=.7, up=True):
    n = int(dur * SR); t = t_(n) / dur
    fc = 300 + 5500 * (t if up else 1 - t) ** 1.6
    a = np.sin(np.pi * np.clip(t, 0, 1)) ** (1.5 if up else .8)
    return hp(lp(noise(n), fc), 150) * a * .45
def riser(dur):
    n = int(dur * SR); t = t_(n) / dur; fc = 200 + 7000 * t ** 2
    tone = np.sin(2 * np.pi * np.cumsum(220 + 660 * t ** 2) / SR) * .15
    return (lp(noise(n), fc) * .5 + tone) * t ** 2
def tape_stop(dur=.55):
    n = int(dur * SR); t = t_(n); f = 330 * (1 - t / dur) ** 2 + 30
    return (saw(1, n) * 0 + np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 - t / dur) * .35 + lp(noise(n), 1200) * (1 - t / dur) * .2
def tick():
    n = int(.03 * SR); return hp(noise(n), 5000) * env(n, .0003, .005) * .22

# ---------- arrangement ----------
A1, F1, C2, G1 = 55.0, 43.65, 65.41, 49.0
CH = {A1: (220, 261.6, 329.6), F1: (174.6, 220, 261.6), C2: (196, 261.6, 329.6), G1: (196, 246.9, 293.7)}
prog = [A1, F1, C2, G1]

# hook: drone + clock ticks, riser into the rewind
add(pad((110, 164.8, 220), B['ask'] + .3, 500), 0, .9)
for k in range(int(B['ask'] / (BEAT / 2))): add(tick(), k * BEAT / 2, .8 if k % 2 == 0 else .4, .3 if k % 2 else -.3)
add(riser(1.6), B['ask'] - 1.6, .6)
add(tape_stop(), B['ask'] + .05, 1.0); add(whoosh(.6, False), B['ask'], .8, -.4)

# groove 1 (ask -> brand): filtered, builds
t0 = round(B['ask'] / BEAT) * BEAT
k = 0; t = t0
while t < B['brand'] - 1e-6:
    bar_i = int((t - t0) / (4 * BEAT))
    if k % 2 == 0: add(kick(.9), t)
    if t >= B['team'] and k % 4 == 2: add(clap(), t, .7)
    add(hat(), t + BEAT / 2, .6, .25); add(hat(), t, .35, -.25)
    if k % 4 == 0:
        root = prog[bar_i % 4]; add(pad(CH[root], 4 * BEAT, 500 + 120 * bar_i), t, .7); add(bass(root, 4 * BEAT), t, .8)
    t += BEAT; k += 1
add(riser(1.4), B['brand'] - 1.4, .9)
for j in range(8): add(clap(), B['brand'] - 1.0 + j * .125, .25 + j * .05)          # snare roll into the drop

# DROP at brand: full beat until the close
add(impact(1.0), B['brand'])
k = 0; t = B['brand']
while t < B['close'] - 1e-6:
    bar_i = int((t - B['brand']) / (4 * BEAT))
    add(kick(1.0), t)
    if k % 2 == 1: add(clap(), t, .9)
    add(hat(), t + BEAT / 2, .55, .3); add(hat(k % 4 == 3), t + BEAT * .75, .3, -.3)
    if k % 4 == 0:
        root = prog[bar_i % 4]; add(pad(CH[root], 4 * BEAT, 1600), t, .7)
    add(bass(prog[bar_i % 4] * (2 if k % 2 else 1), BEAT * .9), t, .7)
    t += BEAT; k += 1

# scene effects
add(whoosh(.5), B['ship'] - .2, .9, .5)
add(whoosh(.5, False), B['auction'] - .3, .8, -.5)
add(impact(.9), B['gavel'])
add(whoosh(.7), B['sea'] - .35, 1.0, .4)
add(whoosh(.6), B['oman'] - .3, .9, -.4); add(impact(.7), B['pin'] + .1)
add(whoosh(.5), B['yard'] - .25, .7, .3)
add(riser(1.0), B['close'] - 1.0, .7)
for k_ in ('cut2','team','team2','team3','calc','yard2'):
    if k_ in B: add(whoosh(.45, True), B[k_] - .2, .75, .3); add(impact(.45), B[k_], .6)
add(impact(1.1), B['close'] + .35)
add(pad(CH[A1], DUR - B['close'], 1200), B['close'], .9)                     # outro chord
for j in range(4): add(kick(.8), B['close'] + .35 + j * BEAT * 2)

# master: soft clip + fade out
mix = np.stack([L, R], 1)
mix /= np.max(np.abs(mix)) + 1e-9; mix = np.tanh(mix * 1.6) / np.tanh(1.6)
fo = int(1.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
pcm = (mix * .89 * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('saved', sys.argv[2], f'{DUR}s')
