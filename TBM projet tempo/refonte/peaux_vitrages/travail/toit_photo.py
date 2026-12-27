# -*- coding: utf-8 -*-
"""silhouette du toit : notre surface projetee dans les photos calees, et bord vrai cherche sur la photo.   python toit_photo.py <SF> <sortie.jpg> [photo] [a0 a1]"""
import sys, os, json, numpy as np
from unittest.mock import MagicMock
SF, sortie = sys.argv[1:3]; ph = sys.argv[3] if len(sys.argv) > 3 else "n330kt"; a0, a1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (-120, -270); sys.path[:0] = [SF, os.path.dirname(SF)]
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
import surface_lisse as SL
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None; D = "ailes/recherche/photos_videos/"; F = dict(n330kt="TBM960_N330KT_2024-04-09_6000.jpg", n961pg="TBM960_N961PG_2024-04-13_avant_droite_6000.jpg")
c = json.load(open(SF + "/photos_fus.json", encoding="utf-8"))["cameras"][ph]; R = np.array(c["R"], float)
def proj(P):
    q = (np.asarray(P, float) - c["pos"]) @ R.T; w = np.abs(q[..., 2:3]); u = q[..., :2] / w; r2 = (u ** 2).sum(-1, keepdims=True); u = u * (1 + c["k1"] * r2); return np.concatenate([c["w"] / 2 + c["f"] * u[..., :1], c["h"] / 2 + c["f"] * u[..., 1:]], -1)
A = np.arange(a0, a1, -.5); td = np.radians(np.linspace(-100, 100, 1601)); T_, A_ = np.meshgrid(td, A, indexing="xy"); P = SL.point(T_, A_, 0 * T_); N = SL.normale(T_, A_) ; g = (N * (P - np.array(c["pos"]))).sum(2)
sens = 1 if c["pos"][0] > 0 else -1; L = []                                      # contour apparent : la ou la surface tourne le dos a l'oeil, au-dessus du cote vu
for i in range(len(A)):
    k = np.nonzero((g[i, :-1] < 0) != (g[i, 1:] < 0))[0]
    if not len(k): continue
    j = k[np.abs(td[k]).argmin()]; w = g[i, j] / (g[i, j] - g[i, j + 1]); L.append((*(P[i, j] * (1 - w) + P[i, j + 1] * w), A[i], td[j] + w * (td[1] - td[0])))
L = np.array(L); p = proj(L[:, :3]); dk = np.linalg.norm(L[:, :3] - c["pos"], axis=1); im = Image.open(D + F[ph]).convert("RGB"); I = np.asarray(im, float).mean(2); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([t[:, 1], -t[:, 0]], 1); n[n[:, 1] > 0] *= -1; from scipy.ndimage import map_coordinates as mc; r = 24; h = np.arange(-r, r + .01, .5); G = []
for q, m, tt in zip(p, n, t):
    X = sum(mc(I, [q[1] + h * m[1] + e * tt[1], q[0] + h * m[0] + e * tt[0]], order=1) for e in (-1.5, 0, 1.5)) / 3; e = np.abs(X[4:] - X[:-4]); hh = h[2:-2]; w = e * np.exp(-(hh / 14) ** 2); j = int(w.argmax()); G.append((hh[j], e[j]))
G = np.array(G); mm = G[:, 0] / c["f"] * dk * 25.4; print(ph, "ecart = vrai - nous, le long de la normale du contour (mm)")
for lo in np.arange(a0, a1, -5.0):
    m = (L[:, 3] <= lo) & (L[:, 3] > lo - 5) & (G[:, 1] > 10)
    if m.sum() > 3: print("a %.0f..%.0f theta %4.0f  median %+5.1f (p25 %+5.1f p75 %+5.1f) force %.0f" % (lo, lo - 5, np.degrees(np.median(L[m, 4])), np.median(mm[m]), *np.percentile(mm[m], [25, 75]), np.median(G[m, 1])))
x0, x1, y0, y1 = int(p[:, 0].min()) - 40, int(p[:, 0].max()) + 40, int(p[:, 1].min()) - 60, int(p[:, 1].max()) + 60; v = im.crop((x0, y0, x1, y1)); d = ImageDraw.Draw(v); d.line([(a - x0, b - y0) for a, b in p], fill="red", width=1); [d.point(tuple(q + m * k - (x0, y0)), fill="cyan") for q, m, k in zip(p, n, G[:, 0])]; v.save(sortie, quality=92); print(v.size)
