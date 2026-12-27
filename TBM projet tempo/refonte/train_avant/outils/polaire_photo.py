# -*- coding: utf-8 -*-
"""Deroule la roue d'une photo en polaire : colonnes = angle horaire (0 = haut, sens des aiguilles), lignes = rayon en pouces.  polaire_photo.py image cx cy a b [penche] sortie"""
import sys, math, numpy as np
from PIL import Image, ImageDraw
f, cx, cy, a, b, inc, out = sys.argv[1], *map(float, sys.argv[2:7]), sys.argv[7]
im = np.asarray(Image.open(f).convert("RGB"), np.float32); W, H = 1440, 520; R = 3.55; phi = np.radians(np.arange(W) * 360 / W); r = (np.arange(H)[::-1] + .5) / H * R; P, Q = np.meshgrid(phi, r)
u, v = Q / 3.25 * np.sin(P), -Q / 3.25 * np.cos(P); c, s = math.cos(math.radians(inc)), math.sin(math.radians(inc)); x = u * a; y = v * b; X, Y = cx + c * x - s * y, cy + s * x + c * y
i, j = np.clip(X, 0, im.shape[1] - 1.01), np.clip(Y, 0, im.shape[0] - 1.01); i0, j0 = i.astype(int), j.astype(int); fx, fy = (i - i0)[..., None], (j - j0)[..., None]
o = (im[j0, i0] * (1 - fx) + im[j0, i0 + 1] * fx) * (1 - fy) + (im[j0 + 1, i0] * (1 - fx) + im[j0 + 1, i0 + 1] * fx) * fy
im2 = Image.fromarray(o.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im2)
for q in np.arange(.5, R, .25): y0 = H - q / R * H; d.line((0, y0, 6 if q % .5 else 14, y0), fill=(255, 255, 0)); d.text((16, y0 - 6), "%.2f" % q, fill=(255, 255, 0)) if q % .5 == 0 else None
for q in range(0, 360, 30): x0 = q / 360 * W; d.line((x0, 0, x0, 8), fill=(0, 255, 255)); d.text((x0 + 2, 8), str(q), fill=(0, 255, 255))
im2.save(out, quality=92)
L = o.mean(2)
print("rayon : moyenne sur les angles sans fourche"); m = np.r_[int(60 / 360 * W):int(165 / 360 * W), int(195 / 360 * W):int(340 / 360 * W)]
print(" ".join("%.2f:%.0f" % (q, np.median(L[int(H - q / R * H) - 1, m])) for q in np.arange(1.0, 3.5, .1)))
