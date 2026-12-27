# -*- coding: utf-8 -*-
"""Premieres cles (degagement du cadre) : de la bascule b0 a un point de la trajectoire haute, champ fin."""
import sys, time, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D); AR = sys.argv[1:]; sys.argv = ["x", "x"]
import plan2 as Q, mouv_fus_vitrage as M
seed, N, dur, out = int(AR[0]), int(AR[1]), float(AR[2]), AR[3]; b0, y0 = float(AR[4]), float(AR[5]); K1 = np.load(D + "cles1.npy"); sB = float(AR[6]); B1 = M.cles(K1, sB)
A0 = np.array([0, y0, 0, 0, b0, 0]); rng = np.random.default_rng(seed); u = np.linspace(0, 1, N + 2); S = np.linspace(0, 1, 26)[1:-1]
ech = np.array([.6, .6, .8, 4, 3, 1.5]); PX = Q.P; d0 = np.full(len(PX), 9.0)
for s in np.linspace(0, 1, 9): d0 = np.minimum(d0, Q.jeu(A0 + (B1 - A0) * s)[0])
Q.P = PX[d0 < 2.2]; print("points", len(Q.P))
G = np.array([(.0, 0, .92, 0, 0, 15.0, 0), (.14, .295, 1.3, -.27, -7.9, 15.5, 0), (.28, -.2, 1.2, -1.15, -9.5, 17, 0), (.40, -.2, 1.2, -2.63, -12.8, 18, 0)])
B0 = np.array([M.cles(np.r_[[[0] + list(A0)], G[1:], [[.55] + list(B1)]], v * .55) for v in u[1:-1]])
cle = lambda B: np.c_[u, np.r_[[A0], B, [B1]]]


def cout(B, det=False):
    K = cle(B); c = 0; J = []
    for s in S:
        d, _ = Q.jeu(M.cles(K, s)); m = max(d.min(), 0); J.append(m); w = .11 + .14 * min(1, s / .6); c += 60 * max(0, w - m) ** 2 + (.6 * (d < .03).mean() * 50 if m < .03 else 0)
    v = np.diff(K[:, 1:] / ech, axis=0) / np.diff(u)[:, None]; return (c + .00012 * (np.diff(v, axis=0) ** 2).sum()) if not det else J


best = B0; cb = cout(best); sg = 1.0; t = time.time(); n = 0; print("depart", round(cb, 3))
while time.time() - t < dur:
    j = rng.integers(0, N, 1) if rng.random() < .5 else np.arange(N); B = best.copy(); B[j] += rng.normal(size=(len(j), 6)) * ech * .3 * sg * (rng.random(6) < .6); c = cout(B); n += 1
    if c < cb: best, cb = B, c; sg = min(sg * 1.3, 2)
    else: sg = max(sg * .98, .03)
K = cle(best); np.save(D + out, K); Q.P = PX; print("essais", n, "cout %.4f" % cb, "jeux", " ".join("%.2f" % v for v in cout(best, True))); print(np.array2string(K, precision=3, suppress_small=True, separator=", "))
