# -*- coding: utf-8 -*-
"""Points remarquables de nos portes, ouvertes : grappes des voyants, crochets, verins, et passage ferme -> ouvert de chaque porte."""
from rendu import *
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
IN = .0254


def matrices(module, temps, noeud):
    d = Modele(P + "model/TBM960_%s_LOD0.gltf" % module); i = [n["name"] for n in d.N].index(noeud); return d.mondes(None)[i], d.mondes(temps)[i]


def grappes(V, eps=1e-4):
    """centres des ilots de triangles relies par leurs sommets confondus."""
    X = V.reshape(-1, 3); k = np.round(X / eps).astype(np.int64); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.reshape(-1); T3 = inv.reshape(-1, 3); g = coo_matrix((np.ones(len(T3) * 2), (np.r_[T3[:, 0], T3[:, 1]], np.r_[T3[:, 1], T3[:, 2]])), shape=(len(u), len(u))); n, c = connected_components(g, False); l = c[T3[:, 0]]
    R = []
    for q in range(n):
        W = V[l == q]
        if len(W): P_ = W.reshape(-1, 3); R.append((P_.min(0) + P_.max(0)) / 2)
    return np.array(R)


if __name__ == "__main__":
    M0, M1 = matrices("FUSELAGE", dict(PORTE_CABINE=6.67), "PORTE_CABINE"); D = M1 @ np.linalg.inv(M0); print("porte cabine ferme -> ouvert\n", np.round(D, 4))
    Q0, Q1 = matrices("FUSELAGE", dict(PORTE_PILOTE=5.33), "PORTE_PILOTE"); E = Q1 @ np.linalg.inv(Q0); print("porte pilote ferme -> ouvert\n", np.round(E, 4))
    S0 = charge(["FUSELAGE", "COCKPIT"], dict(), garde=lambda n, m, V: np.ones(len(V), bool) if n.startswith(("PC_VOYANTS", "PC_CROCHETS", "PC_LEVIER_INT", "POR_01", "VERIN_CAB")) and n != "POR_013" else np.zeros(len(V), bool))
    for s in S0:
        g = grappes(s["V"]); g = g[np.lexsort((g[:, 1], g[:, 2]))]
        if len(g) > 14: g = np.array([s["V"].reshape(-1, 3).min(0), s["V"].reshape(-1, 3).max(0)])
        print(s["noeud"], "ferme :", [tuple(np.round(q, 3).tolist()) for q in g])
