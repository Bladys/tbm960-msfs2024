# -*- coding: utf-8 -*-
"""bords libres d'une piece (aretes portees par un seul triangle) : boucles de trous avec perimetre, centre, taille. python bords.py MODULE motif_noeud [anim=sec ...]"""
from composantes import *
def boucles(V, T, tol=2e-5):
    Y, inv = soude(V[T].reshape(-1, 3), tol); J = inv.reshape(-1, 3); ok = (J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 2] != J[:, 0]); J = J[ok]
    e = np.concatenate([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]); k = np.sort(e, 1); u, c = np.unique(k, axis=0, return_counts=True); L = u[c == 1]
    if not len(L): return []
    G = coo_matrix((np.ones(len(L)), (L[:, 0], L[:, 1])), shape=(len(Y), len(Y))); n, lab = connected_components(G, directed=False); R = []
    for q in np.unique(lab[L[:, 0]]):
        g = lab[L[:, 0]] == q; P = Y[np.unique(L[g])]; R.append((float(np.linalg.norm(Y[L[g][:, 0]] - Y[L[g][:, 1]], axis=1).sum()), int(g.sum()), P.mean(0), P.max(0) - P.min(0)))
    return sorted(R, key=lambda r: -r[0])
if __name__ == "__main__":
    m, motif = sys.argv[1:3]; t = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[3:]} or None
    for c in sorted([c for c in composantes(m, t) if motif in c["noeud"]], key=lambda c: -len(c["T"])):
        B = boucles(c["V"], c["T"])
        if B and len(c["T"]) > 30:
            print("%s %d t %s : %d boucles" % (c["noeud"], len(c["T"]), c["mat"][7:], len(B)))
            for p, n, ce, ta in B[:8]: print("     contour %6.0f mm %4d aretes  centre (%.3f %.3f %.3f)  taille %s mm" % (1e3 * p, n, *ce, (1e3 * ta).round(0)))
