# -*- coding: utf-8 -*-
"""Etiquettes percees par la surface allegee qui les porte.   python etiquettes_percees.py <projet, qui contient pieces_export.npz et model/> [niveaux=0,1,2]
A chaque niveau, des points pris sur chaque etiquette : une surface tournee comme elle qui passe devant, a moins de 5 mm, la cache. Code 4 si une etiquette est cachee sur plus de 2 % de sa surface aux niveaux 0 et 1, 10 % au niveau 2."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree
import controle_moteur as C
MAX = {0: 2.0, 1: 2.0, 2: 10.0}; HAUT = .005


def niveau(z, projet, q):
    e = z["etiquette"]; X, U, K = z["X"][e].astype(float), z["U"][e].astype(float), z["atlas"][z["piece"][e]] if len(z["atlas"]) == len(z["noms"]) else z["atlas"][e]
    pi, mo = z["piece"][e], z["morceau"][e]; E, V, A = C.exporte(os.path.join(projet, "model"), q)
    let = {c: i * 10.0 for i, c in enumerate("MNIKWG?")}; cle = lambda X, U, A: np.c_[U.mean(1), [let.get(str(a), 90.0) for a in A], X.mean(1) * .2]      # meme endroit de la meme planche, a 2 cm pres dans l'avion
    d, i = cKDTree(cle(X, U, K)).query(cle(E, V, A), distance_upper_bound=.004); est = np.isfinite(d) & (np.abs(V.mean(1) - U.mean(1)[np.minimum(i, len(U) - 1)]).max(1) < 2e-4)
    p, de = C.decoupe(E[est], .004); q_ = mo[i[est]][de]; c, n, a = C.geo(p); F, _ = C.decoupe(E[~est], .010); fc, fn, _ = C.geo(F); ok = np.linalg.norm(fn, axis=1) > .5; F, fc, fn = F[ok], fc[ok], fn[ok]
    k = min(48, len(fc)); d, j = cKDTree(fc).query(c, k=k, distance_upper_bound=.012, workers=4); cache = np.zeros(len(c)); 
    for s in range(k):
        m = np.isfinite(d[:, s]); t = F[j[m, s]]; nn = fn[j[m, s]]; o = c[m]; den = (nn * n[m]).sum(1); h = ((t[:, 0] - o) * nn).sum(1) / np.where(np.abs(den) < 1e-6, 1, den); x = o + n[m] * h[:, None]; dd = (den > .5) & (h > 1e-6) & (h < HAUT)
        for u, v in ((0, 1), (1, 2), (2, 0)): dd &= (np.cross(t[:, v] - t[:, u], x - t[:, u]) * nn).sum(1) >= -1e-12
        cache[m] = np.maximum(cache[m], np.where(dd, h, 0))
    R = []
    for m in np.unique(mo):
        g = q_ == m; s = a[g].sum(); s0 = C.geo(X[mo == m])[2].sum(); f = 100 * float((a[g] * (cache[g] > 0)).sum() / max(s, 1e-12)) if g.any() else 0.0; R.append((f, float(cache[g].max() * 1000) if g.any() else 0.0, 100 * s / max(s0, 1e-12), str(z["noms"][pi[mo == m][0]]), X[mo == m].reshape(-1, 3).mean(0) / C.IN, s0 / C.IN ** 2))
    return sorted(R, key=lambda r: -r[0])


if __name__ == "__main__":
    A = sys.argv[1:]; z = np.load(os.path.join(A[0], "pieces_export.npz"), allow_pickle=True); L = [int(x) for a in A[1:] if a.startswith("niveaux=") for x in a[8:].split(",")] or [0, 1, 2]; mal = 0
    if "etiquette" not in z.files: sys.exit("pieces_export.npz trop ancien : relancer l'etape exporte")
    for q in L:
        R = niveau(z, A[0], q); faux = [r for r in R if r[0] > MAX.get(q, 10)]; mal += len(faux); print("niveau %d : %d etiquettes, %d cachees en partie par la tole ; la plus cachee %.1f %%" % (q, len(R), len(faux), R[0][0] if R else 0))
        for f, h, pr, n, c, s in faux[:6]: print("  %-24s %5.1f po2 cachee a %3.0f %%, de %.2f mm au plus ; presente a %3.0f %% ; centre x %.1f y %.1f station %.1f" % (n, s, f, h, pr, c[0], c[2], c[1] - 3.85))
    sys.exit(4 if mal else 0)
