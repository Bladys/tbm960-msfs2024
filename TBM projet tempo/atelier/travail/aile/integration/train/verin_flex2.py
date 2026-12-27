# flexible du verin : du coude (suit le corps du verin) au tuyau fixe
import sys, numpy as np
sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train"); from boucle import *
from math import comb
VF, VT = np.asarray(G.VERIN_FIXE, float), np.asarray(G.VERIN_TIGE0, float); z = (VT - VF) / np.linalg.norm(VT - VF); x = np.array([0, 1.0, 0]); x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, VF
tv = lambda *p: (M @ np.r_[np.array(p, float), 1])[:3]
S0 = tv(2.96, -.44, 1.05); print("depart au repos", S0, "ancien bout", tv(2.74, -.44, -1.35), "ancien tuyau", tv(2.80, -.44, -1.93))
BZ = lambda t: np.hstack([comb(5, k) * t ** k * (1 - t) ** (5 - k) for k in range(6)]); T = BZ(np.linspace(0, 1, 61)[:, None])
lg = lambda P: float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())
def courbe(t, F, tf, L, sens, h=.9):
    C = G.etat({**E, "train": t})["VERIN_CORPS"]; S = G.applique(C, S0); ts = G.applique(C, S0 - z) - S; Mi = (S + F) / 2; u = (F - S) / np.linalg.norm(F - S); n = np.asarray(sens, float); n = n - (n @ u) * u; n /= np.linalg.norm(n)
    def b(k): return T @ np.array([S, S + ts * h, S * .62 + F * .38 + n * k, S * .38 + F * .62 + n * k, F - tf * h, F])
    lo, hi = 0.0, 3.0
    for _ in range(40):
        k = (lo + hi) / 2
        if lg(b(k)) > L: hi = k
        else: lo = k
    return b((lo + hi) / 2), k

for F, tf, L in ((np.array([46.7, -17.10, -165.38]), np.array([-1, .10, -.18]), 4.62), (np.array([46.7, -17.10, -165.38]), np.array([-1, .22, -.18]), 4.64), (np.array([47.0, -17.12, -165.34]), np.array([-1, .22, -.18]), 4.32)):
    tf = tf / np.linalg.norm(tf)
    for h in (1.0, 1.3, 1.5):
        print("fin", F, "tf", np.round(tf, 2), "corde %.2f" % np.linalg.norm(F - S0), "L", L, "h", h, end=" : ")
        for t in (0, .45, .65, .75, 1):
            P, k = courbe(t, F, tf, L, (0, -1, -.05), h); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); c = np.linalg.norm(np.diff(d / l[:, None], axis=0), axis=1) / (.5 * (l[1:] + l[:-1])); print("[%.2f r %.2f bas %.2f L %.2f]" % (t, 1 / max(c.max(), 1e-6), P[:, 1].min(), lg(P)), end=" ")
        print()
