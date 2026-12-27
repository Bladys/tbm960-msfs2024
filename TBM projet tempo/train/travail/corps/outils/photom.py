# -*- coding: utf-8 -*-
"""Photometrie de la vue R : harmoniques spheriques d'ordre 2 ajustees sur des surfaces de forme connue (fut, tubes des bras), puis lecture de l'orientation des peaux arriere des goussets."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/outils")
import numpy as np, sept as S
from PIL import Image, ImageFilter
from t71 import VueF
S.CAMS = S.charge("sym")
def bil(G, p):
    x, y = p; i, j = int(np.floor(x)), int(np.floor(y)); a, b = x - i, y - j; return (G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b
def B(n): x, y, z = np.asarray(n, float).T; return np.stack([1 + 0 * x, x, y, z, x * y, x * z, y * z, x * x - y * y, 3 * z * z - 1], -1)
def charge(k): return (np.asarray(VueF(k, 1.0).im.convert("L").filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255) ** 2.2
Y0r = 21.79 + (27.30 - 21.95) / .94
def echantillons(k):
    G = charge(k); C = S.CAMS[k][1]; N, I, T = [], [], []
    def met(P, n, t):
        P, n = np.array(P, float), np.array(n, float); v = C - P; v /= np.linalg.norm(v)
        if v @ n > .25: N.append(n); I.append(bil(G, S.proj(k, P)[0])); T.append(t)
    for Y in (27.45, 27.55, 27.65):
        for a in range(-85, 86, 5): r = np.radians(a); n = (np.sin(r), 0, -np.cos(r)); met((1.83 * n[0], Y, 1.83 * n[2]), n, "fut")
    for x in (-4.6, -4.45, -4.3):
        for a in range(20, 175, 7): r = np.radians(a); n = (0, np.cos(r), -np.sin(r)); met((x, Y0r + 1.0 * n[1], 1.85 + 1.0 * n[2]), n, "tube d")
    for x in (4.5, 4.7, 4.9):
        for a in range(20, 175, 7): r = np.radians(a); n = (0, np.cos(r), -np.sin(r)); met((x, Y0r + .79 * n[1], 1.85 + .79 * n[2]), n, "tube g")
    return G, np.array(N), np.array(I), np.array(T)
if __name__ == "__main__":
    k = "R"; G, N, I, T = echantillons(k); A = B(N); L = np.diag([0, .02, .02, .02, .3, .1, .1, .1, .1]); c = np.linalg.solve(A.T @ A + len(I) * L * .02, A.T @ I); e = A @ c - I; print("coefs", np.round(c, 3), "ecart type", e.std().round(4), "sur", I.std().round(3))
    for t in ("fut", "tube d", "tube g"):
        m = T == t; print(t, " ".join("(%+.2f %+.2f %+.2f) %.2f/%.2f" % (*n, i, j) for n, i, j in list(zip(N[m], I[m], (A @ c)[m]))[::4]))
    p = lambda ph, ta: float((B([[np.sin(np.radians(ph)) * np.cos(np.radians(ta)), np.sin(np.radians(ta)), -np.cos(np.radians(ph)) * np.cos(np.radians(ta))]]) @ c)[0])
    print("prevision (lineaire) selon l'angle en plan phi (colonnes) et l'inclinaison (lignes : + = regarde vers le haut)"); print("        " + " ".join("%5d" % f for f in range(-60, 81, 10)))
    for ta in (30, 20, 10, 0, -10, -20, -30): print("  %+4d  " % ta + " ".join("%5.2f" % p(f, ta) for f in range(-60, 81, 10)))
    for s, nom in ((1, "gauche"), (-1, "droit")):
        print("lu sur la peau", nom)
        for Y in (27.8, 27.5, 27.2, 26.9, 26.6, 26.3, 26.0, 25.7): print("  Y %.1f " % Y + " ".join("%.2f" % bil(G, S.proj(k, (s * x, Y, .4))[0]) for x in np.arange(1.8, 4.01, .1)))
