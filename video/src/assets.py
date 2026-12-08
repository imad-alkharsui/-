"""Paper-collage assets for the car-import explainer, drawn with the Claude Drawing skill (papercut.Collage).
python3 assets.py <claude-drawing-skill dir> <out dir>"""
import os, sys
sys.path.insert(0, os.path.join(sys.argv[1], 'lib'))
import numpy as np
from PIL import Image
from papercut import Collage
from core import spline, fbm1d, polygon_mask
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)

def save_rgba(c, alpha, name):
    rgb = np.clip(c.img * 255, 0, 255).astype(np.uint8) if c.img.max() <= 1.5 else np.clip(c.img, 0, 255).astype(np.uint8)
    a = np.clip(alpha * 255, 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([rgb, a]), 'RGBA').save(os.path.join(OUT, name)); print('saved', name)

def save_rgb(c, name, q=90):
    c.save(os.path.join(OUT, '_tmp.png')); Image.open(os.path.join(OUT, '_tmp.png')).convert('RGB').save(os.path.join(OUT, name), quality=q)
    os.remove(os.path.join(OUT, '_tmp.png')); print('saved', name)

class Cut:
    """Collage that also keeps an alpha mask of every glued piece, so the result can be cut out."""
    def __init__(self, W, H, seed):
        self.c = Collage(W, H, seed=seed); self.c.background('#808080', texture='paper'); self.a = np.zeros((H, W), np.float32)
    def piece(self, *args, **kw):
        kw.setdefault('shadow', 0.0); m = self.c.piece(*args, **kw); self.a = np.maximum(self.a, m); return m
    def crayon(self, *a, **k): self.c.crayon(*a, **k)
    def dot(self, x, y, r, col, soft=0.8): self.c.dot(x, y, r, col, soft); self.a = np.maximum(self.a, self.c.circle_mask(x, y, r))
    def save(self, name): save_rgba(self.c, self.a, name)

# ---------- background paper (portrait) ----------
bg = Collage(1080, 1920, seed=3); bg.background('#efe6d2', texture='paper'); save_rgb(bg, 'paper.jpg')

# ---------- hero car: side view, nose pointing LEFT (we drive right -> left) ----------
cw, ch = 900, 360
car = Cut(cw, ch, seed=11)
body = spline([(40, 250), (38, 200), (70, 170), (200, 150), (280, 80), (330, 62), (560, 62), (640, 90), (740, 150),
               (840, 168), (868, 205), (866, 252)], 18).tolist()
car.piece(body + [(866, 262), (40, 262)], '#c8102e', texture='paper', torn=0.35, rim=0.9)          # Omani red body
car.piece([(300, 148), (342, 82), (455, 78), (455, 148)], '#cfe6f2', texture='paper', torn=0.2, rim=0.5)   # front window
car.piece([(475, 148), (475, 78), (560, 80), (625, 106), (690, 148)], '#cfe6f2', texture='paper', torn=0.2, rim=0.5)   # rear window
car.piece([(40, 232), (300, 226), (866, 228), (866, 262), (40, 262)], '#8e0c22', texture='paper', torn=0.3, rim=0.6)   # sill
car.piece([(46, 178), (92, 172), (98, 196), (48, 200)], '#fff4c8', texture='paper', torn=0.1, rim=0.4)    # headlight
car.piece([(830, 176), (866, 184), (866, 206), (832, 204)], '#ff8a3d', texture='paper', torn=0.1, rim=0.4)   # tail light
car.piece([(380, 168), (420, 168), (420, 176), (380, 176)], '#f3efe6', texture='paper', torn=0.0, rim=0.0)   # door handles
car.piece([(600, 168), (640, 168), (640, 176), (600, 176)], '#f3efe6', texture='paper', torn=0.0, rim=0.0)
car.crayon([(465, 82), (468, 228)], 3, '#5e0716', 0.9); car.crayon([(300, 150), (700, 150)], 3, '#5e0716', 0.8)
for x in (190, 720):                                                                                    # dark wheel arches
    car.piece(mask=car.c.circle_mask(x, 262, 84) * (car.c.YY < 262), colour='#3a1218', texture='paper', torn=0.2, rim=0.0)
car.save('car.png')

w = Cut(180, 180, seed=5)
w.piece(mask=w.c.circle_mask(90, 90, 84), colour='#22252b', texture='crayon', torn=0.25, rim=0.7)
w.piece(mask=w.c.circle_mask(90, 90, 46), colour='#c9ced6', texture='paper', torn=0.15, rim=0.6)
for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
    w.crayon([(90, 90), (90 + np.cos(a) * 40, 90 + np.sin(a) * 40)], 7, '#7b818c', 0.95)
w.dot(90, 90, 12, '#3b3f46')
w.save('wheel.png')

# ---------- car-carrier truck: cab on the LEFT, flatbed behind ----------
tk = Cut(1500, 420, seed=21)
tk.piece([(380, 300), (1480, 300), (1480, 336), (380, 336)], '#5b6470', texture='paper', torn=0.2, rim=0.6)    # flatbed
tk.piece([(40, 330), (40, 150), (90, 70), (330, 64), (350, 330)], '#f2b632', texture='paper', torn=0.3, rim=0.9)  # cab
tk.piece([(100, 160), (130, 96), (240, 94), (240, 160)], '#cfe6f2', texture='paper', torn=0.2, rim=0.5)
tk.piece([(40, 300), (360, 300), (360, 336), (40, 336)], '#9a6a12', texture='paper', torn=0.2, rim=0.4)
tk.piece([(44, 250), (70, 250), (70, 272), (44, 272)], '#fff4c8', texture='paper', torn=0.1, rim=0.3)
for x in (150, 560, 760, 1260, 1420):
    tk.piece(mask=tk.c.circle_mask(x, 340, 60), colour='#22252b', texture='crayon', torn=0.25, rim=0.7)
    tk.dot(x, 340, 26, '#c9ced6')
tk.save('truck.png')

# ---------- gavel ----------
gv = Cut(520, 520, seed=31)
gv.piece([(240, 140), (290, 140), (300, 500), (250, 500)], '#8a5a2b', texture='kraft', torn=0.2, rim=0.6)      # handle
gv.piece([(90, 40), (440, 40), (440, 170), (90, 170)], '#6b3f1d', texture='kraft', torn=0.3, rim=0.8)         # head
gv.piece([(90, 40), (130, 40), (130, 170), (90, 170)], '#d9a441', texture='paper', torn=0.1, rim=0.4)
gv.piece([(400, 40), (440, 40), (440, 170), (400, 170)], '#d9a441', texture='paper', torn=0.1, rim=0.4)
gv.save('gavel.png')

# ---------- ship (for the map) ----------
sp = Cut(420, 220, seed=41)
sp.piece([(10, 110), (410, 110), (360, 200), (50, 200)], '#1f3b5c', texture='paper', torn=0.3, rim=0.8)
for i, col in enumerate(['#c8102e', '#f2b632', '#2a9d8f', '#e9e3d6', '#c8102e', '#2a9d8f']):
    x = 70 + i * 50; sp.piece([(x, 60), (x + 44, 60), (x + 44, 110), (x, 110)], col, texture='paper', torn=0.15, rim=0.5)
sp.piece([(330, 20), (380, 20), (380, 110), (330, 110)], '#f3efe6', texture='paper', torn=0.15, rim=0.5)
sp.save('ship.png')

# ---------- world strips (wide, scroll right->left once per location) ----------
def strip(name, Wd, Ht, seed, draw):
    s = Cut(Wd, Ht, seed=seed); draw(s, s.c.rng, Wd, Ht); s.save(name)

def usa(s, rng, Wd, Ht):
    xs = np.linspace(-20, Wd + 20, 90)
    s.piece([(x, 420 - 40 * np.sin(x / 260) - 18 * fbm1d(90, 14, 3, 1)[i]) for i, x in enumerate(xs)] + [(Wd + 20, Ht), (-20, Ht)], '#9fbf8a', torn=0.8, rim=0.9)
    for i in range(10):                                                   # tall trees
        x = 120 + i * 330 + (i % 3) * 40; s.piece(mask=s.c.cloud_mask(x, 360, 170, 150, puffs=4, seed=i), colour='#5f8f5a', texture='crayon', torn=0.6, rim=0.8)
    s.piece([(-20, 600), (Wd + 20, 600), (Wd + 20, Ht), (-20, Ht)], '#cdbf9e', texture='kraft', torn=0.4, rim=0.6)   # lot
    for i in range(int(Wd / 46)):                                          # chain-link fence posts
        x = i * 46; s.crayon([(x, 470), (x, 600)], 3, '#7a7f86', 0.8)
    s.crayon([(0, 480), (Wd, 480)], 4, '#7a7f86', 0.9); s.crayon([(0, 540), (Wd, 540)], 3, '#7a7f86', 0.7)
    cols = ['#2f5d8a', '#e9e3d6', '#3a3f47', '#b9a27a', '#8fb3d0', '#d06b3a', '#f1efe8']
    for i in range(int(Wd / 150)):                                         # rows of auction cars (back row)
        x = 30 + i * 150; c = cols[i % len(cols)]
        s.piece([(x, 600), (x + 10, 562), (x + 40, 548), (x + 100, 548), (x + 128, 566), (x + 132, 600)], c, torn=0.3, rim=0.7)
    for k, x0 in enumerate(range(200, Wd, 900)):                           # stars & stripes banners on poles
        s.crayon([(x0, 600), (x0, 230)], 6, '#5b4636', 0.95)
        for j in range(7):
            s.piece([(x0, 240 + j * 18), (x0 + 220, 240 + j * 18), (x0 + 220, 258 + j * 18), (x0, 258 + j * 18)], '#c8102e' if j % 2 == 0 else '#f6f1e6', torn=0.1, rim=0.0)
        s.piece([(x0, 240), (x0 + 96, 240), (x0 + 96, 312), (x0, 312)], '#1f3b78', torn=0.1, rim=0.3)

def road(s, rng, Wd, Ht):
    xs = np.linspace(-20, Wd + 20, 90)
    s.piece([(x, 380 - 70 * np.sin(x / 420 + 1) - 20 * fbm1d(90, 14, 3, 2)[i]) for i, x in enumerate(xs)] + [(Wd + 20, Ht), (-20, Ht)], '#c9b58a', torn=0.8, rim=0.9)
    s.piece([(x, 470 - 40 * np.sin(x / 300 + 2) - 12 * fbm1d(90, 12, 3, 3)[i]) for i, x in enumerate(xs)] + [(Wd + 20, Ht), (-20, Ht)], '#a3b97a', torn=0.8, rim=0.9)
    for i in range(int(Wd / 380)):                                         # power poles
        x = 80 + i * 380; s.crayon([(x, 600), (x, 300)], 7, '#5b4636', 0.95); s.crayon([(x - 50, 320), (x + 50, 320)], 6, '#5b4636', 0.95)
        if i: s.crayon(spline([(x - 380, 322), (x - 190, 350), (x, 322)], 10).tolist(), 2, '#3a3f47', 0.6)
    s.piece([(-20, 600), (Wd + 20, 600), (Wd + 20, Ht), (-20, Ht)], '#4a4f57', texture='crayon', torn=0.3, rim=0.6)   # asphalt
    for i in range(int(Wd / 200)):
        x = i * 200; s.piece([(x, 700), (x + 110, 700), (x + 110, 716), (x, 716)], '#f2e7c9', torn=0.1, rim=0.0)
    for x0 in range(500, Wd, 1100):                                        # green highway sign
        s.crayon([(x0 + 40, 600), (x0 + 40, 360)], 8, '#6b6f76', 0.95); s.crayon([(x0 + 260, 600), (x0 + 260, 360)], 8, '#6b6f76', 0.95)
        s.piece([(x0, 250), (x0 + 300, 250), (x0 + 300, 380), (x0, 380)], '#1f6b45', torn=0.15, rim=0.6)
        s.piece([(x0 + 26, 280), (x0 + 120, 280), (x0 + 120, 300), (x0 + 26, 300)], '#f6f1e6', torn=0.05, rim=0.0)
        s.piece([(x0 + 26, 320), (x0 + 220, 320), (x0 + 220, 336), (x0 + 26, 336)], '#f6f1e6', torn=0.05, rim=0.0)

def oman(s, rng, Wd, Ht):
    xs = np.linspace(-20, Wd + 20, 120)
    s.piece([(x, 300 - 120 * np.abs(np.sin(x / 380 + .3)) - 40 * fbm1d(120, 20, 4, 4)[i]) for i, x in enumerate(xs)] + [(Wd + 20, Ht), (-20, Ht)], '#b98a5e', torn=0.9, rim=0.9)  # Hajar range
    s.piece([(x, 400 - 70 * np.abs(np.sin(x / 260 + 1.4)) - 25 * fbm1d(120, 18, 3, 5)[i]) for i, x in enumerate(xs)] + [(Wd + 20, Ht), (-20, Ht)], '#946545', torn=0.9, rim=0.9)
    for x0 in range(260, Wd, 1300):                                        # port cranes
        s.piece([(x0, 600), (x0 + 30, 600), (x0 + 30, 220), (x0, 220)], '#e2632b', torn=0.1, rim=0.5)
        s.piece([(x0 + 120, 600), (x0 + 150, 600), (x0 + 150, 220), (x0 + 120, 220)], '#e2632b', torn=0.1, rim=0.5)
        s.piece([(x0 - 160, 200), (x0 + 420, 200), (x0 + 420, 236), (x0 - 160, 236)], '#e2632b', torn=0.1, rim=0.5)
        s.crayon([(x0 + 330, 236), (x0 + 330, 360)], 3, '#3a3f47', 0.9)
    for x0 in range(900, Wd, 1300):                                        # watchtower (burj) of a fort
        s.piece([(x0, 600), (x0 + 150, 600), (x0 + 130, 330), (x0 + 20, 330)], '#e4cfa6', texture='kraft', torn=0.4, rim=0.8)
        for j in range(4): s.piece([(x0 + 14 + j * 36, 330), (x0 + 36 + j * 36, 330), (x0 + 36 + j * 36, 300), (x0 + 14 + j * 36, 300)], '#e4cfa6', texture='kraft', torn=0.2, rim=0.5)
        s.piece([(x0 + 60, 600), (x0 + 92, 600), (x0 + 92, 540), (x0 + 60, 540)], '#6b4a3a', torn=0.1, rim=0.3)
        s.crayon([(x0 + 75, 300), (x0 + 75, 190)], 4, '#5b4636', 0.95)    # Omani flag
        s.piece([(x0 + 75, 190), (x0 + 120, 190), (x0 + 120, 270), (x0 + 75, 270)], '#c8102e', torn=0.1, rim=0.3)
        s.piece([(x0 + 120, 190), (x0 + 230, 190), (x0 + 230, 217), (x0 + 120, 217)], '#f6f1e6', torn=0.1, rim=0.3)
        s.piece([(x0 + 120, 217), (x0 + 230, 217), (x0 + 230, 243), (x0 + 120, 243)], '#c8102e', torn=0.1, rim=0.3)
        s.piece([(x0 + 120, 243), (x0 + 230, 243), (x0 + 230, 270), (x0 + 120, 270)], '#1e8a3c', torn=0.1, rim=0.3)
    for i in range(int(Wd / 520)):                                         # date palms
        x = 520 + i * 520 + (i % 2) * 120; s.crayon(spline([(x, 600), (x + 10, 500), (x - 6, 420)], 10).tolist(), 12, '#7a5236', 0.95)
        for a in np.linspace(-2.6, -0.5, 6):
            s.crayon(spline([(x - 6, 420), (x - 6 + np.cos(a) * 60, 420 + np.sin(a) * 50), (x - 6 + np.cos(a) * 120, 420 + np.sin(a) * 20 + 30)], 10).tolist(), 9, '#3f8f55', 0.95)
    s.piece([(-20, 600), (Wd + 20, 600), (Wd + 20, Ht), (-20, Ht)], '#d9c39a', texture='kraft', torn=0.4, rim=0.6)
    for i in range(int(Wd / 260)):                                         # stacked containers at the port
        x = 60 + i * 260
        if i % 4 == 1: continue
        for j in range(2 - (i % 2)):
            s.piece([(x, 600 - j * 64), (x + 230, 600 - j * 64), (x + 230, 540 - j * 64), (x, 540 - j * 64)], ['#2a9d8f', '#c8102e', '#1f3b5c', '#f2b632'][(i + j) % 4], torn=0.15, rim=0.5)

strip('strip_usa.png', 3600, 760, 51, usa)
strip('strip_road.png', 3600, 760, 52, road)
strip('strip_oman.png', 3600, 760, 53, oman)
