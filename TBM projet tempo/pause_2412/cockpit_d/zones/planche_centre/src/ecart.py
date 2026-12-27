# -*- coding: utf-8 -*-
"""ecart.py : distance entre forme basse et forme haute, piece par piece (points semes, precision 0,1 mm) ; la cuisson part de 0,8 mm devant et va 4 mm derriere."""
import sys
sys.dont_write_bytecode = True
import essai as ES, construit as CN, numpy as np
from scipy.spatial import cKDTree
CN.HAUTES = True; CN.construit(); g = np.random.default_rng(1); H = {}
def tri(p, S=None): return p.v[np.array([(f[0], f[k], f[k + 1]) for f, m in zip(p.f, p.m) if S is None or m not in S for k in range(1, len(f) - 1)])]
def seme(T, pas, nmax, nmin=3000):
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; n = int(min(nmax, max(nmin, a.sum() / pas ** 2))); q = g.choice(len(T), n, p=a / a.sum()); w = g.dirichlet((1, 1, 1), n); return np.einsum("nk,nkc->nc", w, T[q]), q
B = {o.name: o for o in ES.OBJ if o.ou == "BAS"}; L = [o for o in ES.OBJ if o.ou == "HAUT" and not o.get("copie")]
for h in L:
    n = h.name[:-3]; b = B.get(n)
    if b is None: print("haute sans basse :", h.name); continue
    Pb, _ = seme(tri(b.piece), .8, 40000); Ph, _ = seme(tri(h.piece), .16, 2500000, 60000); d, _ = cKDTree(Ph).query(Pb, workers=2); k = np.argsort(-d)[:3]; d2, _ = cKDTree(seme(tri(b.piece), .2, 1500000, 60000)[0]).query(Ph[::max(1, len(Ph) // 40000)], workers=2); pj = Ph[::max(1, len(Ph) // 40000)]; z = np.argsort(-d2)[:2]
    print("%-18s basse->haute : 99 %% %.2f max %.2f en %s ; haute->basse : 99 %% %.2f max %.2f en %s" % (n, np.percentile(d, 99), d.max(), [Pb[i].round(1).tolist() for i in k[:2]], np.percentile(d2, 99), d2.max(), pj[z[0]].round(1).tolist()))
