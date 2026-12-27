# -*- coding: utf-8 -*-
"""Dessine les mesures d'un film : niveau par 1/12 d'octave au fil du temps, raies, niveau total.
usage : voir.py nom [t0 t1] [fmin fmax]   ->  images/nom_t0_t1.png"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__))
nom = sys.argv[1]
d = json.load(open(os.path.join(ICI, nom + ".json"), encoding="utf-8"))
T = np.array([x["t"] for x in d["trames"]]); B = np.array([x["b"] for x in d["trames"]], float)
t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (T.min(), T.max())
fmin, fmax = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (22.0, 19000.0)
ok = (T >= t0) & (T <= t1); L = [x for x, o in zip(d["trames"], ok) if o]
W, H, MG, MB = 1500, 760, 64, 150
im = Image.new("RGB", (W, H + MB), (18, 20, 26)); dr = ImageDraw.Draw(im)
try: F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
except Exception: F = None
X = lambda t: MG + (t - t0) / max(1e-6, t1 - t0) * (W - MG - 10)
Y = lambda f: H - 10 - (np.log2(f) - np.log2(fmin)) / (np.log2(fmax) - np.log2(fmin)) * (H - 20)
fc = d["f0"] * 2 ** (np.arange(B.shape[1] + 1) / 12)
S = B[ok]; tt = T[ok]
haut = np.percentile(S, 99.7); bas = haut - 62
for i in range(len(tt)):
    xa = X(tt[i]); xb = X(tt[i + 1]) if i + 1 < len(tt) and tt[i + 1] - tt[i] < 1 else xa + (W - MG) / max(1, (t1 - t0) * 4) + 1
    for k in range(B.shape[1]):
        if fc[k + 1] < fmin or fc[k] > fmax: continue
        v = float(np.clip((S[i, k] - bas) / (haut - bas), 0, 1))
        c = (int(255 * min(1, max(0, 2.2 * v - 0.55))), int(255 * min(1, max(0, 1.9 * v - 0.75)) + 60 * v * (1 - v)), int(255 * (0.75 * v * (1 - v) * 2 + max(0, 3 * v - 2.2))))
        dr.rectangle([xa, Y(min(fmax, fc[k + 1])), xb, Y(max(fmin, fc[k]))], fill=c)
for x in L:
    for f, a, pr in x["r"][:24]:
        if fmin < f < fmax and pr > 9 and a > haut - 40:
            y = Y(f); dr.rectangle([X(x["t"]), y - 1, X(x["t"]) + 2, y], fill=(120, 255, 220))
for f in (25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 12800):
    if fmin <= f <= fmax:
        dr.line([MG - 6, Y(f), MG, Y(f)], fill=(200, 200, 200)); dr.text((4, Y(f) - 9), "%d" % f, fill=(220, 220, 220), font=F)
tot = 10 * np.log10(np.sum(10 ** (S / 10), axis=1)); g = np.max(tot)
pts = [(X(a), H + MB - 30 - (b - (g - 60)) / 60 * (MB - 45)) for a, b in zip(tt, tot)]
dr.line(pts, fill=(255, 210, 90), width=2)
pas = max(1, int(round((t1 - t0) / 14)))
for a in range(int(np.ceil(t0)), int(t1) + 1, pas):
    dr.line([X(a), H, X(a), H + 6], fill=(200, 200, 200)); dr.text((X(a) - 10, H + MB - 24), "%d" % a, fill=(220, 220, 220), font=F)
os.makedirs(os.path.join(ICI, "images"), exist_ok=True)
s = os.path.join(ICI, "images", "%s_%d_%d.png" % (nom, t0, t1)); im.save(s); print(s, len(L), "trames, max %.1f dB" % g)
