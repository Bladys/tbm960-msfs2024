# -*- coding: utf-8 -*-
"""Bras superieur gauche sur toute sa longueur : place actuelle (rouge) et place proposee (vert), dessinees sur le vrai 960. Rayon peint .605 a .64 ; un trait tous les 5 pouces de station."""
import runpy, sys, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/bouche.py")
import numpy as np
from PIL import Image, ImageDraw
M = G["M"]; O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
D = float(sys.argv[1]) if len(sys.argv) > 1 else -.94; DA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.
def droite_(a, b): return np.array([np.array(a) + (np.array(b) - np.array(a)) * k for k in np.linspace(0, 1, 60)])
act = droite_((11.42, 6.86, 35.25), (20.95, 10.40, 68.4)); pro = droite_((11.42 + DA, 6.86, 35.25), (20.95 + D, 10.30, 68.4))
def dessine(d, A, r, im, col, box, k):
    W = M.vraie(A); q = M.Q[M.nom(im)]; c = q[3:6]; T = np.gradient(W, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.cross(T, W - c); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; x0, y0, kz = M.ZZ[im]; f = lambda P: (np.c_[(M.pj(q, P, M.nom(im))[:, 0] - x0) * kz, (M.pj(q, P, M.nom(im))[:, 1] - y0) * kz] - box[:2]) * k
    a, b = f(W + r * n), f(W - r * n); d.line([tuple(z) for z in a], fill=col, width=2); d.line([tuple(z) for z in b], fill=col, width=2)
    for s in range(40, 70, 5):
        i = int(np.argmin(abs(A[:, 2] - s))); d.line([tuple(a[i]), tuple(b[i])], fill=col, width=1)
R = []
for im, box, k in (("865d", (300, 440, 1300, 780), 1.0), ("877", (1000, 160, 1560, 560), 1.78), ("874", (1150, 90, 1750, 430), 1.667), ("876", (1050, 220, 1650, 560), 1.667)):
    I = Image.open("zz%s.png" % im).convert("RGB").crop(box); J = I.resize((1000, int(I.height * 1000 / I.width)), Image.LANCZOS); k = 1000 / I.width; d = ImageDraw.Draw(J); dessine(d, act, .605, im, (255, 0, 0), box, k); dessine(d, pro, .605, im, (0, 200, 0), box, k); d.text((8, 8), im + " s", fill=(255, 0, 255)); R.append(J)
W = Image.new("RGB", (2006, max(R[0].height, R[1].height) + max(R[2].height, R[3].height) + 6), (255, 255, 255)); y = max(R[0].height, R[1].height) + 6; W.paste(R[0], (0, 0)); W.paste(R[1], (1006, 0)); W.paste(R[2], (0, y)); W.paste(R[3], (1006, y)); W.save(O + "bras_zoom.png"); print(W.size)
