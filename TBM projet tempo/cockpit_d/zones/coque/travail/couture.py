# -*- coding: utf-8 -*-
"""couture.py [fichier] : jour entre entourage_porte et pb_M le long du montant (bords libres, mm)"""
import numpy as np, sys, json, collections; sys.dont_write_bytecode = True
z = np.load(sys.argv[1] if len(sys.argv) > 1 else "nappes.npz"); I = json.loads(bytes(z["info"]).decode())
def bord(ile):
    k = [i for i, n in enumerate(I) if n["ile"] == ile][0]; v, q = z["%d_b_v" % k], z["%d_b_q" % k]; c = collections.Counter(); key = [tuple(x) for x in v.round(4).tolist()]
    for f in q.tolist():
        for a, b in zip(f, f[1:] + f[:1]):
            if key[a] != key[b]: c[tuple(sorted((key[a], key[b])))] += 1
    return np.array([e for e, n in c.items() if n == 1])
def dist(P, E): a, d = E[:, 0], E[:, 1] - E[:, 0]; t = np.clip(((P[:, None] - a) * d).sum(2) / (d * d).sum(1), 0, 1); return np.linalg.norm(P[:, None] - a - t[..., None] * d, axis=2).min(1)
A, B = bord("entourage_porte"), bord("pb_M"); g = np.linspace(0, 1, 6)[:, None, None]; Q = (A[None, :, 0] * (1 - g) + A[None, :, 1] * g).reshape(-1, 3); Q = Q[(Q[:, 1] > 15) & (Q[:, 2] > -139)]; e = dist(Q, B) * 25.4; m = e < 12; k = m & (e > .02); [print("   ", Q[i].round(2), "%.2f mm" % e[i]) for i in np.flatnonzero(k)[:: max(1, k.sum() // 14)]]
print("points de couture", m.sum(), "jour maxi %.2f mm, 95 %% %.2f" % (e[m].max(), np.percentile(e[m], 95)), "pire en", Q[m][e[m].argmax()].round(1))
