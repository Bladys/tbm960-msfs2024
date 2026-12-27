# -*- coding: utf-8 -*-
"""Dessous de la jupe : photo et rendu deroules en polaire autour du cercle de la bouche, rayon rapporte a celui de la bouche."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
from PIL import Image, ImageDraw
from tracef import VueF
D = os.path.dirname(H)
def polaire(im, c, r0, n=1800, m=620, r1=.70, r2=1.45):
    A = np.asarray(im.convert("RGB")).astype(float); t = np.linspace(0, 2 * np.pi, n); r = np.linspace(r2, r1, m); T, R = np.meshgrid(t, r); x = c[0] + R * r0[0] * np.sin(T); y = c[1] - R * r0[1] * np.cos(T); x0, y0 = np.clip(x.astype(int), 0, A.shape[1] - 1), np.clip(y.astype(int), 0, A.shape[0] - 1); return Image.fromarray(A[y0, x0].astype(np.uint8))
V = VueF("D", 1.0); P = V.im; print("photo", P.size); R = Image.open(D + "/vues/tr_D.png").convert("RGB").resize(P.size, Image.LANCZOS)
# photo tournee de 180 : avant en haut, +X a droite de l'image
P, R = P.rotate(180), R.rotate(180); W, Hh = P.size
if len(sys.argv) > 1: cp, rp, cm, rm = [tuple(float(v) for v in q.split(",")) for q in sys.argv[1:5]]
else:
    w = Image.new("RGB", (2 * W, Hh)); w.paste(P, (0, 0)); w.paste(R, (W, 0)); d = ImageDraw.Draw(w)
    for x in range(0, 2 * W, 100): d.line([(x, 0), (x, Hh)], fill=(255, 0, 0) if x % 500 == 0 else (90, 40, 40))
    for y in range(0, Hh, 100): d.line([(0, y), (2 * W, y)], fill=(255, 0, 0) if y % 500 == 0 else (90, 40, 40))
    w.save(D + "/ref/w39.jpg", quality=90); print(w.size); sys.exit()
a, b = polaire(P, cp, rp), polaire(R, cm, rm); w = Image.new("RGB", (1800, 2 * 626)); w.paste(a, (0, 0)); w.paste(b, (0, 626)); d = ImageDraw.Draw(w)
for q in range(0, 360, 30): d.line([(q * 5, 0), (q * 5, 1252)], fill=(255, 60, 60)); d.text((q * 5 + 4, 4), str(q), fill=(255, 255, 0))
for v in (1.0, 1.1, 1.2): 
    y = (1.45 - v) / .75 * 620
    for o in (0, 626): d.line([(0, o + y), (1800, o + y)], fill=(0, 255, 60) if v == 1 else (0, 160, 255))
w.save(D + "/ref/w39.jpg", quality=91); print(w.size)
