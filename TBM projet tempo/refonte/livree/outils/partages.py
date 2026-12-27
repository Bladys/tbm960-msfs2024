# -*- coding: utf-8 -*-
"""Une planche du decor ne supporte pas que deux pieces occupent les memes texels : la bande de l'une sortirait sur l'autre. Compte, pour chaque planche des flancs, les texels (2048) pris par deux noeuds differents, et les paires en cause.
partages.py ; code de sortie 1 si une planche depasse 0,5 % (les modeles actuels sont a moins). livree.py le fait avant de peindre et s'arrete. Lecture seule."""
import sys
import numpy as np
import avion as A, peintre as P, uvmap as U

def jumelles(L, nn, a, b, alb):
    """gouvernes gauche et droite, memes texels expres (« jumeau » dans construire_fus.py) : admis si le decor y est le meme des deux cotes (d'ordinaire : aucun)"""
    if a == b or a.replace("_D_", "_G_") != b.replace("_D_", "_G_"): return False
    global _M
    if _M is None: _M = P.K.lit()
    T, N, UV, g = P.triangles(alb); r = [P.couvre(T[nn == k], N[nn == k], UV[nn == k], 2048, _M, "")[:2] for k in (a, b)]; e = max(int((np.abs(x.astype(int) - y.astype(int)) > 8).sum()) for x, y in zip(*r)); t = [int(((x > 0) | (y > 0)).sum()) for x, y in r]
    print("   jumelles %s / %s : decor %d et %d texels, ecart %d : %s" % (a, b, *t, e, "ADMIS" if e == 0 else "DIFFERENT")); return e == 0


_M = None


def controle():
    """rend la liste des planches fautives"""
    mal = []
    for alb in P.FLANCS:
        L = A.complet(modules=("TBM960_CAPOT", *A.FUS), garde=lambda m, n, ma, al: al == alb)
        if not len(L.P): print("%-28s aucune face" % alb[7:-9]); continue
        n = 2048; nn = np.array([g["noeud"] for g in L.groupes])[L.g]; deja = np.full((n, n), -1, np.int32); noms = sorted(set(nn)); paire = {}; tot = 0
        for i, k in enumerate(noms):
            C = U.remplit(L.UV[nn == k], n) >= 0; d = C & (deja >= 0)
            for j, q in zip(*np.unique(deja[d], return_counts=True)): paire[(noms[j], k)] = int(q)
            tot += int(d.sum()); deja[C & (deja < 0)] = i
        for k in [k for k in paire if paire[k] > 40 and jumelles(L, nn, *k, alb)]: tot -= paire.pop(k)
        pc = 100 * tot / max((deja >= 0).sum(), 1); mal += [alb] if pc > .5 else []; print("%-28s %6.2f %% des texels pris par deux pieces%s" % (alb[7:-9], pc, "   DECOR IMPOSSIBLE A CET ENDROIT" if pc > .5 else ""), "; ".join("%s / %s %d" % (*k, v) for k, v in sorted(paire.items(), key=lambda v: -v[1])[:4] if v > 40), flush=True)
    return mal


if __name__ == "__main__": sys.exit(bool(controle()))
