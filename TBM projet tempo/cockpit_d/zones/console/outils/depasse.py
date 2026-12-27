# -*- coding: utf-8 -*-
"""depasse.py [cage] : endroits ou la forme haute passe devant la forme basse de plus que la distance de depart des rayons de cuisson (0,8 mm). La, les rayons partent derriere la surface et la carte garde un trou comble par etalement"""
import sys, json, numpy as np
from scipy.spatial import cKDTree
exec(open("ecart_bas_haut.py", encoding="utf-8").read().split("rng = ")[0]); cage = float(sys.argv[1]) if len(sys.argv) > 1 else .8; rng = np.random.default_rng(1); mal = 0
for k in JB:
    if k not in JA: continue
    v, T, M = tri(A, k); V, TT, MH = tri(B, k); fins = JB[k][2]; P3 = v[T]; N_ = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); a = np.linalg.norm(N_, axis=1); N_ = N_ / np.maximum(a, 1e-12)[:, None]; n = np.clip((a * 1.2).astype(int), 3, 4000); ix = np.repeat(np.arange(len(T)), n); r = rng.random((len(ix), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; S = P3[ix, 0] + (P3[ix, 1] - P3[ix, 0]) * r[:, :1] + (P3[ix, 2] - P3[ix, 0]) * r[:, 1:]
    H = V[TT].mean(1); NH = np.cross(V[TT[:, 1]] - V[TT[:, 0]], V[TT[:, 2]] - V[TT[:, 0]]); aH = np.linalg.norm(NH, axis=1) / 2; NH = NH / np.maximum(2 * aH, 1e-12)[:, None]; d, j = cKDTree(S).query(H); t = ix[j]; h = ((H - S[j]) * N_[t]).sum(1); z = (h > cage) & ((NH * N_[t]).sum(1) > .5) & (d < 4) & (h > .7 * d)
    for i, x in enumerate(fins):
        q = z & (MH == i)
        if aH[q].sum() > 1: mal += 1; w = np.argmax(np.where(q, h, -9)); print("%-15s %-18s %6.1f mm2 devant de plus de %.1f mm, au pire %.2f vers %s" % (k, x, aH[q].sum(), cage, h[w], H[w].round(0).tolist()))
print("endroits :", mal)
