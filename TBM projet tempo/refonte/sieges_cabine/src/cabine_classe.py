# -*- coding: utf-8 -*-
"""Range les 459 morceaux de CABINE_MESH par piece (regles de place), pour donner triangles, aire et densite par piece."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from cabine_morceaux import *
V, U, N, c, ar, au, col, S = morceaux(); R = {}
def classe(x, col, n, a):
    lo, hi = x.min(0), x.max(0); m = (lo + hi) / 2; X = abs(m[0]); d = hi - lo
    if hi[2] < -6.24 or (m[2] < -6.17 and hi[1] - lo[1] < .1 and d[0] > .5): return "filet et bord de soute"
    if m[2] < -6.17 or (d[1] > .7 and m[2] < -6.4): return "soute (parois, fond, plancher)"
    if hi[1] < -.37 and d[2] > 1.2 and d[0] < .06: return "rails du plancher"
    if hi[1] < -.39: return "plancher (moquette)"
    if n in (142, 290): return "cadres de hublot"
    if lo[1] > .68 and X < .27: return "plafond : panneau et equipements"
    if X > .19 and lo[1] > .55 : return "garniture haute"
    if d[2] > 1.5 and lo[1] > .2 and d[1] > .3: return "garniture haute"
    if m[2] > -4.22 and X > .2 and hi[1] < .05 and X < .5: return "armoires (deux)"
    if X > .47 and (hi[1] <= .27 or d[2] > .4 and hi[1] < .3): return "paroi basse, tablettes, accoudoirs de paroi, table"
    if X > .47 and lo[1] > .1: return "garniture haute"
    if lo[1] > .2 and X > .42: return "garniture haute"
    if d[1] > 1.0: return "cadre de porte et arche"
    if -5.13 < m[2] < -4.22 and lo[1] < .5: return "siege intermediaire (deux)"
    if -6.18 < m[2] <= -5.13 and lo[1] < .56: return "siege arriere (deux) et accoudoir central"
    return "autre"
for k in range(c.max() + 1):
    g = c == k; x = V[g].reshape(-1, 3); q = classe(x, None, g.sum(), ar[g].sum()); r = R.setdefault(q, [0, 0., 0., 0, []]); r[0] += g.sum(); r[1] += ar[g].sum(); r[2] += au[g].sum(); r[3] += 1; r[4].append((int(g.sum()), k, x.min(0).round(2).tolist(), x.max(0).round(2).tolist()))
print(sum(r[0] for r in R.values()))
for q, r in sorted(R.items(), key=lambda e: -e[1][0]): print("%-52s %6d t  %6.2f m2  %.2f px/mm  %3d morceaux" % (q, r[0], r[1], np.sqrt(r[2] / r[1]) / 1e3, r[3]))
for q in ("autre", "garniture haute", "siege intermediaire (deux)", "siege arriere (deux) et accoudoir central", "cadre de porte et arche", "plafond : panneau et equipements"): print("--", q); [print("   ", e) for e in sorted(R.get(q, [0, 0, 0, 0, []])[4], reverse=True)[:16]]
