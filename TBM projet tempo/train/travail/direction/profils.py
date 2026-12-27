"""Profils de luminosite en travers d'une arete : profils.py photo x0,y0 x1,y1 n demi_longueur"""
import sys, numpy as np
from PIL import Image
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/photo/"
f, a, b, n, L = sys.argv[1], *[np.array([float(i) for i in s.split(",")]) for s in sys.argv[2:4]], int(sys.argv[4]), float(sys.argv[5])
I = np.asarray(Image.open(D + f + ".png").convert("L"), float); d = (b - a) / np.linalg.norm(b - a); m = np.array([-d[1], d[0]]); print("direction", d.round(3), "normale (vers + )", m.round(3)); q = np.arange(-L, L + .01, 1.0)
def lit(p):
    x, y = p[..., 0], p[..., 1]; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, w = x - i; 
def bil(p):
    x, y = p[:, 0], p[:, 1]; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, w = x - i, y - j; i = np.clip(i, 0, I.shape[1] - 2); j = np.clip(j, 0, I.shape[0] - 2); return I[j, i] * (1 - u) * (1 - w) + I[j, i + 1] * u * (1 - w) + I[j + 1, i] * (1 - u) * w + I[j + 1, i + 1] * u * w
print("q      ", " ".join("%4d" % i for i in q))
for t in np.linspace(0, 1, n):
    c = a + (b - a) * t; v = np.mean([bil(c + d * k + q[:, None] * m) for k in (-3, -1.5, 0, 1.5, 3)], 0); print("%3.0f,%3.0f" % tuple(c), " ".join("%4d" % i for i in v))
