# -*- coding: utf-8 -*-
"""Verifie la correction proposee du pied de barre en la dessinant sur quatre images du vrai 960 (cote gauche). Rouge : tube (inchange). Orange : bras deplace. Vert : crochet en Z. Violet : goupille."""
import runpy, sys, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/bouche.py")
import numpy as np
from PIL import Image, ImageDraw
M = G["M"]; O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
S3 = lambda x, y, s: np.array([x, y, -3.85 - s]); X, Y = float(sys.argv[1]) if len(sys.argv) > 1 else 0., float(sys.argv[2]) if len(sys.argv) > 2 else 0.
o = S3(20.65 + X, 10.60, 65.6); e = S3(21.15 + X * .3, 10.45, 70.9); t = (e - o) / np.linalg.norm(e - o); u = np.array([0, 1., 0]); u = u - (u @ t) * t; u /= np.linalg.norm(u); w = np.cross(t, u); w = w if w[0] > 0 else -w
L = lambda a, b, c=0.: o + a * t + b * u + c * w
def arrondi(P, r, n=8):
    R = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; d1 = (a - b) / np.linalg.norm(a - b); d2 = (c - b) / np.linalg.norm(c - b); k = min(r, .49 * np.linalg.norm(a - b), .49 * np.linalg.norm(c - b)); p, q = b + d1 * k, b + d2 * k; R += [(1 - s) ** 2 * p + 2 * s * (1 - s) * b + s * s * q for s in np.linspace(0, 1, n)]
    return np.array(R + [P[-1]])
bras = np.array([S3(11.42, 6.86, 35.25), S3(20.01 + X * .5 + Y, 10.30, 68.4)]); bras = np.array([bras[0] + (bras[1] - bras[0]) * k for k in np.linspace(.80, 1, 14)])
crochet = arrondi([L(-.50, .32), L(-.50, -.38), L(.74, -.38), L(.74, -1.30)], .30); barre = np.array([L(-.50, 3.0, .30), L(-.50, .32)]); goupille = np.array([L(-.55, -1.28, .16), L(.30, -1.18, .16), L(1.35, -1.20, .16)])
def dessine(d, P, r, im, col, box, k, ouvert=True):
    P = np.asarray(P, float); A = np.c_[P[:, 0], P[:, 1], -3.85 - P[:, 2]]; W = M.vraie(A); q = M.Q[M.nom(im)]; c = q[3:6]; T = np.gradient(W, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.cross(T, W - c); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; x0, y0, kz = M.ZZ[im]
    for sg in (1, -1):
        U = M.pj(q, W + sg * r * n, M.nom(im)); V_ = (np.c_[(U[:, 0] - x0) * kz, (U[:, 1] - y0) * kz] - box[:2]) * k; d.line([tuple(z) for z in V_], fill=col, width=2)
    if ouvert:
        c0 = W[0]; a = np.cross(T[0], (0, 1, .2)); a /= np.linalg.norm(a); b = np.cross(T[0], a); r_ = np.array([c0 + r * (np.cos(f) * a + np.sin(f) * b) for f in np.linspace(0, 2 * np.pi, 40)]); U = M.pj(q, r_, M.nom(im)); V_ = (np.c_[(U[:, 0] - x0) * kz, (U[:, 1] - y0) * kz] - box[:2]) * k; d.line([tuple(z) for z in V_], fill=col, width=2)
R = []
for im, box, k in (("865d", (1000, 420, 1500, 820), 1.5), ("877", (1290, 0, 1790, 400), 1.5), ("874", (1450, 40, 1900, 400), 1.667), ("876", (1360, 150, 1810, 510), 1.667)):
    I = Image.open("zz%s.png" % im).convert("RGB").crop(box).resize((750, 600), Image.LANCZOS); d = ImageDraw.Draw(I); tube = np.array([L(a, 0) for a in np.linspace(0, 5.2, 10)]); dessine(d, tube, .605, im, (255, 0, 0), box, k); dessine(d, bras, .605, im, (255, 140, 0), box, k, False); dessine(d, crochet, .14, im, (0, 220, 0), box, k, False); dessine(d, barre, .175, im, (0, 200, 255), box, k, False); dessine(d, goupille, .03, im, (220, 0, 255), box, k, False); d.text((8, 580), im + " s", fill=(255, 0, 255)); R.append(I)
W = Image.new("RGB", (1506, 1206), (255, 255, 255))
for i, q in enumerate(R): W.paste(q, ((i % 2) * 756, (i // 2) * 606))
W.save(O + "propose.png"); print("crochet (x, y, s) :", [tuple(np.round([p[0], p[1], -3.85 - p[2]], 2)) for p in (L(-.50, .32), L(-.50, -.38), L(.74, -.38), L(.74, -1.30))]); print("bras a s 65,6 :", np.round(11.42 + (20.01 + X * .5 + Y - 11.42) * (65.6 - 35.25) / 33.15, 2), " ecart des axes", np.round(np.hypot(20.65 + X - (11.42 + (20.01 + X * .5 + Y - 11.42) * (65.6 - 35.25) / 33.15), 10.60 - (6.86 + 3.44 * (65.6 - 35.25) / 33.15)), 2))
