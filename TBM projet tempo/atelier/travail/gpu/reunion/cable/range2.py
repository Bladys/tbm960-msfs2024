# -*- coding: utf-8 -*-
"""câble rangé sur deux crochets écartés : trois passages, deux grandes boucles qui pendent, la fiche au bout, devant. Équilibre d'un câble lourd ; chaque passage a sa place en profondeur.
range2.py <longueurs entre milieux de passage : départ,b1,b2,fin> <LC> <FIN x,y,a> <yb mm> <lat mm>"""
import sys, time; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "gpu", W + "commun", W + "travail/gpu/reunion/cable"]
import numpy as np, cotes_gpu as G
from tige import *; from dessin2d import croquis
A_ = sys.argv[1:] + [None] * 9
LG = [int(q) for q in (A_[0] or "52,80,80,24").split(",")]; LC = float(A_[1] or 7.0); FIN = np.array([float(q) for q in (A_[2] or "12.2,26.0,6.1").split(",")]); YB = float(A_[3] or 848.0); LAT = float(A_[4] or 289.0)
R1, EC, RBAR = .978, .834, .276; XC, YC = LAT / 25.4, YB / 25.4; RP = RBAR + R1 + EC + .036; COL = [2.58, 4.37, 6.15]; XM = float(A_[5] or 12.85); b = G.SORTIE_CABLE["bouche"]; A = G.pt(b[2], b[1], b[0]); h = 1.0; NP = len(LG) - 1
yt = YC + RP; T = lambda k: (0, yt - .2, COL[k])
def boucle_etroite(k, l):
    r = 11.0; bas = yt - (l - 2 * XC - np.pi * r) / 2 - r + 1.5; a0, a1 = COL[k], COL[k + 1]
    return [T(k), (XC, yt, a0), (XC + 3.4, yt - 4, a0), (XC + 4.6, yt - 10, a0), (XC + 2.4, bas + 5, a0 + .1), (5, bas + .8, a0 + .5 * (a1 - a0)), (0, bas, a1), (-5, bas + .8, a1), (-XC - 2.4, bas + 5, a1), (-XC - 4.6, yt - 10, a1), (-XC - 3.4, yt - 4, a1), (-XC, yt, a1), T(k + 1)]


def boucle(k, l):
    if XC < 9: return boucle_etroite(k, l)
    larg = 2 * (XC + 1.2); bas = yt - (l - 2 * larg + 10) / 2 - 2; a0, a1 = COL[k], COL[k + 1]
    return [T(k), (XC - 1, yt, a0), (XC + 1.2, yt - 3, a0), (XC + 1.3, yt - 9, a0), (XC - 1.5, bas + 3, a0 + .15), (6, bas, a0 + .5 * (a1 - a0)), (0, bas - .5, a1), (-6, bas, a1), (-XC + 1.5, bas + 3, a1), (-XC - 1.3, yt - 9, a1), (-XC - 1.2, yt - 3, a1), (-XC + 1, yt, a1), T(k + 1)]
DEP = [tuple(A), (0, 23.6, 3.2), (-.6, 19.5, 3.4), (-3.5, 15.5, 3.1), (-8.0, 15.0, 2.6), (-11.5, 19, 2.5)]
P = [DEP + ([(-12.6, 25, COL[0]), (-XC - .8, yt - 2.5, COL[0]), (-XC + 1, yt, COL[0]), T(0)] if XC > 9 else [(-XC - 4.4, 25, COL[0]), (-XC - 3.0, yt - 4, COL[0]), (-XC, yt, COL[0]), T(0)])] + [boucle(k, LG[k + 1]) for k in range(NP - 1)] + [[T(NP - 1), (XC - 1, yt, COL[NP - 1]), (XC + (1.0 if XC > 9 else 3.0), yt - 3, COL[NP - 1] + .05), tuple(FIN)]]
X = [A[None]]
for S, l in zip(P, LG): Q, L = lisse_pts(S, .05); u = np.linspace(0, 1, l + 1)[1:]; s_ = np.linspace(0, 1, len(Q)); X.append(np.stack([np.interp(u, s_, Q[:, i]) for i in range(3)], 1)); print("tronçon tracé %.1f, voulu %d" % (L, l))
X = np.vstack(X); n = len(X) - 1; MIL = np.cumsum(LG[:-1]); print("total", n)
t = Tige(X, LC=LC, r=-5, mu=0); t.h = h; t.X0 = A.copy(); t.T = np.diff(X, axis=0); t.T /= np.linalg.norm(t.T, axis=1)[:, None]; t.Ta = np.array([0, -.72, .69]) / np.hypot(.72, .69); t.Tb = np.array([0, -1.0, 0]); t.Xb = FIN; s = np.arange(n + 1) * h
# place en profondeur voulue, le long du câble
am = np.interp(s, [0, 4.5, 7.5, 12, 24] + [q for k in range(NP - 1) for q in (MIL[k] + LG[k + 1] * .385, MIL[k] + LG[k + 1] * .525)] + [n - 14, n], [A[2], 2.9, 2.85, 2.44, COL[0]] + [q for k in range(NP - 1) for q in (COL[k], COL[k + 1])] + [COL[-1], FIN[2]]); zone = s > 7
RAID = np.array([2000.0])
def champ(X):
    g = np.zeros_like(X); E = 0.0
    for xc in (-XC, XC):                                                         # crochets
        d = X[:, :2] - np.array([xc, YC]); r = np.hypot(d[:, 0], d[:, 1]); p = np.minimum(r - RP, 0); k = RAID[0]; E += .5 * k * (p ** 2).sum(); g[:, :2] += (k * p / np.maximum(r, 1e-6))[:, None] * d
    d = np.where(zone, X[:, 2] - am, 0); k = 6.0; E += .5 * k * (d ** 2).sum(); g[:, 2] += k * d          # chaque tour a sa place
    p = np.where(~zone, np.maximum(1.3 - X[:, 2], 0), 0); E += 20 * (p ** 2).sum(); g[:, 2] -= 40 * p; m = ~zone; p = np.where(m, np.maximum(X[:, 2] - 3.15, 0), 0); E += 60 * (p ** 2).sum(); g[:, 2] += 120 * p      # le départ reste derrière les boucles
    p = np.maximum(np.abs(X[:, 0]) - XM, 0); E += 150 * (p ** 2).sum(); g[:, 0] += 300 * p * np.sign(X[:, 0])      # montants de l'arceau
    E += 20 * (X[MIL, 0] ** 2).sum(); g[MIL, 0] += 40 * X[MIL, 0]; return E, g   # frottement sur les crochets : les tours ne glissent pas
t.obst = champ; t.kg = 0; t0 = time.time(); X0 = X.copy()
for k in range(140): t.prox = 3.0 * .95 ** k; RAID[0] = 300 if k < 60 else 1200 if k < 100 else 5000; Y = t.resout(tours=1 if k < 139 else 5, it=500); mv = np.linalg.norm(Y - t.ref, axis=1).max(); t.ref = Y.copy()
print("%.1f s, dernier déplacement %.4f" % (time.time() - t0, mv), "fin", np.round(Y[-1], 2), "bas", Y[:, 1].min().round(2), "haut", Y[:, 1].max().round(2), "x", Y[:, 0].min().round(2), Y[:, 0].max().round(2), "a max", Y[:, 2].max().round(2)); R = courbure(Y, h); o = np.argsort(R)[:8]; print("rayons mini", [(round(float(R[i]), 1), np.round(Y[i + 1], 1).tolist()) for i in o])
for xc in (-XC, XC): d = np.hypot(Y[:, 0] - xc, Y[:, 1] - YC); print("crochet %+.1f : distance mini à l'axe - voulu %.3f" % (xc, d.min() - RP), "aux abscisses", [int(i) for i in range(1, n) if d[i] < RP + .4 and d[i] <= d[i - 1] and d[i] <= d[i + 1]])
print("milieux des passages", [np.round(Y[i], 2).tolist() for i in MIL], "| haut du câble %.0f mm" % ((Y[:, 1].max() + R1 + EC) * 25.4), "| bas du câble %.0f mm" % ((Y[:, 1].min() - R1 - EC) * 25.4))
T_ = np.gradient(Y, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N = np.cross(T_, [0, 0, 1.0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
# écart entre tours éloignés : sections à six pans, plats de .847 en profondeur, pointes de .978 dans le plan
pire = []; idx = np.abs(np.subtract.outer(np.arange(n + 1), np.arange(n + 1))) < 12
for sa in (-EC, EC):
    for sb in (-EC, EC):
        D = np.linalg.norm((Y + sa * N)[:, None] - (Y + sb * N)[None], axis=2); D[idx] = 9
        for _ in range(3): i, j = np.unravel_index(D.argmin(), D.shape); pire.append((round(float(D[i, j]), 2), int(i), int(j), np.round(Y[i], 1).tolist(), np.round(Y[j], 1).tolist())); D[max(0, i - 8):i + 8, max(0, j - 8):j + 8] = 9
print("écarts mini entre brins de tours différents (1,694 = plats au contact)"); [print("   ", q) for q in sorted(pire)[:6]]
np.save(W + "travail/gpu/reunion/cable/essais/range.npy", Y); croquis(W + "travail/gpu/reunion/cable/essais/range.png", [(X0, (210, 210, 210)), (Y + EC * N, (0, 0, 0)), (Y - EC * N, (90, 90, 90))], [((-XC, YC, 4), (200, 0, 0)), ((XC, YC, 4), (200, 0, 0)), (Y[-1] - np.array([0, 9.4, 0]), (0, 120, 0)), ((-14.8, 30, 3), (0, 0, 200)), ((14.8, 30, 3), (0, 0, 200))], k=16, x=(-18, 20), a=(-3, 11), y=(0, 42))
