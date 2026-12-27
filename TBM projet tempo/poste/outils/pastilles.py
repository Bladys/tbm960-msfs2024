# -*- coding: utf-8 -*-
"""Cherche dans l'atlas de la cabine des endroits unis (couleur, relief, matiere) pour habiller les pieces neuves : le centre du cercle inscrit du plus grand triangle de chaque composante."""
import numpy as np, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import composantes as K
T = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/texture/"
m, cle, X, I, k = K.charge(0); i, pr = cle; p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][pr]; UV = m.lit(p["attributes"]["TEXCOORD_0"]).astype(float); W = 4096
A = np.asarray(Image.open(T + "TBM960_CABINE_ALBD.png").convert("RGB")).astype(int); C = np.asarray(Image.open(T + "TBM960_CABINE_COMP.png").convert("RGB")).astype(int); N = np.asarray(Image.open(T + "TBM960_CABINE_NORM.png").convert("RGB")).astype(int)
def inscrit(u):
    a, b, c = np.linalg.norm(u[:, 1] - u[:, 2], axis=1), np.linalg.norm(u[:, 2] - u[:, 0], axis=1), np.linalg.norm(u[:, 0] - u[:, 1], axis=1); s = a + b + c; e = (a[:, None] * u[:, 0] + b[:, None] * u[:, 1] + c[:, None] * u[:, 2]) / s[:, None]; d1, d2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; ar = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2; return e, 2 * ar / s
def fen(im, c, r): h = im.shape[0]; x, y, q = int(c[0] * h), int(c[1] * h), max(1, int(r * h)); return im[y - q:y + q + 1, x - q:x + q + 1].reshape(-1, im.shape[2])
for nom, L in {"noir_peint": [1023, 765, 907, 871, 1067], "caoutchouc": [715, 971, 748, 958], "aluminium": [671, 655, 619], "chrome": [675, 701, 670], "rouge": [612, 1030], "jaune": [654, 669, 1006], "blanc": [716, 731, 610, 930], "gris_cuir": [640], "noir_mat": [650, 660, 663]}.items():
    for c in L:
        J = I[k == c]
        if not len(J): continue
        e, r = inscrit(UV[J]); z = np.argsort(-r)[:1]
        for t in z:
            R = r[t] * .6; a, cc, nn = fen(A, e[t], R), fen(C, e[t], R), fen(N, e[t], R); print("%-11s comp %4d uv (%.5f, %.5f) rayon %5.1f texels | albedo %s +-%s | comp %s +-%s | norm %s +-%s" % (nom, c, e[t][0], e[t][1], r[t] * W, a.mean(0).round(0), a.std(0).round(1).max(), cc.mean(0).round(0), cc.std(0).round(1).max(), nn.mean(0).round(0), nn.std(0).round(1).max()))
