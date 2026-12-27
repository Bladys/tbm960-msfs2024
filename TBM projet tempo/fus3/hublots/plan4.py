# -*- coding: utf-8 -*-
"""Trajectoire entiere : debut (deb<i>) + suite (cles1), polie : jeu d'abord, puis mouvement coule."""
import sys, time, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D); AR = sys.argv[1:]; sys.argv = ["x", "x"]
import plan2 as Q, mouv_fus_vitrage as M
seed, deb, dur, out = int(AR[0]), AR[1], float(AR[2]), AR[3]; rng = np.random.default_rng(seed)
A = np.load(D + deb); K1 = np.load(D + "cles1.npy"); T1 = .40; H = [list(k) for k in A]
for k in H: k[0] = k[0] * T1
for s, t in ((.475, .52), (.65, .68), (.825, .84), (1.0, 1.0)): H.append([t] + list(M.cles(K1, s)))
K0 = np.array(H); K0[-1, 1:] = [10.92, -6.38, -7.79, 0, 72.43, 8.43]; ts = K0[:, 0]; n = len(ts); S = np.r_[np.linspace(0, .42, 24), np.linspace(.42, 1, 22)[1:]]
ech = np.array([.8, .8, .8, 5, 5, 2.0]); PX = Q.P; d0 = np.full(len(PX), 9.0)
for s in S: d0 = np.minimum(d0, Q.jeu(M.cles(K0, s))[0])
Q.P = PX[d0 < 1.3]; print("points", len(Q.P)); mg = np.where(S < .3, .10 + .15 * S / .3, .30); mg[S > .97] = 0
fine = np.linspace(0, 1, 121)


def lisse(K):
    y = np.array([M.cles(K, s) for s in fine]) / ech; a = np.diff(y, 2, axis=0) * 120 ** 2; w = np.clip(1 - fine[1:-1], 0, 1); return (a ** 2).sum(1).mean() * 2.2e-6


def jeux(K): return np.array([max(Q.jeu(M.cles(K, s))[0].min(), 0) for s in S])


def cout(K): j = jeux(K); return 60 * (np.clip(mg - j, 0, None) ** 2).sum() + lisse(K), j


best = K0.copy(); cb, j = cout(best); sg = 1.0; t = time.time(); e = 0; print("depart %.3f (coule %.3f)" % (cb, lisse(best)))
while time.time() - t < dur:
    K = best.copy(); i = [int(rng.integers(1, n - 1))] if rng.random() < .55 else list(range(1, n - 1)); K[i, 1:] += rng.normal(size=(len(i), 6)) * ech * .3 * sg * (rng.random(6) < .6) * (1 if len(i) == 1 else .5)
    l = lisse(K)
    if l > cb: sg = max(sg * .99, .02); continue
    c, jj = cout(K); e += 1
    if c < cb: best, cb, j = K, c, jj; sg = min(sg * 1.3, 2)
    else: sg = max(sg * .98, .02)
np.save(D + out, best); Q.P = PX; print("essais", e, "cout %.4f (coule %.4f)" % (cb, lisse(best)), "jeux", " ".join("%.2f" % v for v in jeux(best))); print(np.array2string(best, precision=3, suppress_small=True, separator=", "))
