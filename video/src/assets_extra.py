"""Extra torn-paper sheets (brand wipe, receipt, photo frame). python3 assets_extra.py <claude-drawing-skill dir> <out dir>"""
import os, sys
sys.path.insert(0, os.path.join(sys.argv[1], 'lib'))
import numpy as np
from PIL import Image
from papercut import Collage
OUT = sys.argv[2]
def sheet(name, W, H, col, tex, pts, seed):
    c = Collage(W, H, seed=seed); c.background('#808080', texture='paper')
    m = c.piece(pts, col, texture=tex, torn=0.9, rim=1.0, shadow=0.0)
    rgb = np.clip(c.img * 255, 0, 255).astype(np.uint8) if c.img.max() <= 1.5 else c.img.astype(np.uint8)
    Image.fromarray(np.dstack([rgb, (np.clip(m, 0, 1) * 255).astype(np.uint8)]), 'RGBA').save(os.path.join(OUT, name)); print('saved', name)
sheet('sheet_red.png', 1300, 2200, '#c8102e', 'paper', [(40, 30), (1260, 60), (1270, 2170), (30, 2150)], 61)
sheet('sheet_receipt.png', 760, 1100, '#fbf8ef', 'notebook', [(30, 20), (730, 30), (725, 1080), (36, 1070)], 62)
sheet('sheet_frame.png', 940, 700, '#fbfbf6', 'paper', [(20, 24), (920, 14), (928, 680), (14, 690)], 63)
sheet('sheet_black.png', 1300, 2200, '#141414', 'paper', [(40, 30), (1260, 60), (1270, 2170), (30, 2150)], 65)
sheet('sheet_kraft.png', 1000, 260, '#c8955c', 'kraft', [(20, 30), (980, 14), (970, 240), (30, 236)], 64)
