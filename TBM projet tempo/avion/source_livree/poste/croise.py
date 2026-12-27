# -*- coding: utf-8 -*-
"""Pieces mobiles contre pieces fixes : paires de triangles qui se coupent, en pouces.
python croise.py            controle de toutes les commandes, a toutes leurs butees et entre elles"""
import json, os, sys
import numpy as np
import vue as V, etats as E, composantes as C
from gltf_np import Modele


def boites(T): return T.min(1), T.max(1)


def coupe_seg(P, Q, T):
    """segments P-Q contre triangles T (memes indices) ; rend t (nan si pas de croisement)"""
    d = Q - P; a, b, c = T[:, 0], T[:, 1], T[:, 2]; e1, e2 = b - a, c - a; h = np.cross(d, e2); det = np.einsum("ij,ij->i", e1, h); ok = np.abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = P - a; u = f * np.einsum("ij,ij->i", s, h); q = np.cross(s, e1); v = f * np.einsum("ij,ij->i", d, q); t = f * np.einsum("ij,ij->i", e2, q); e = 1e-6; ok &= (u >= -e) & (v >= -e) & (u + v <= 1 + e) & (t >= 0) & (t <= 1); return np.where(ok, t, np.nan)


def paires(A, B, marge=0.):
    la, ha = boites(A); lb, hb = boites(B); g = (hb >= la.min(0) - marge).all(1) & (lb <= ha.max(0) + marge).all(1); ib = np.flatnonzero(g); la, ha = la - marge, ha + marge; I, J = [], []
    for d in range(0, len(A), 256):
        m = (la[d:d + 256, None] <= hb[ib][None]).all(2) & (ha[d:d + 256, None] >= lb[ib][None]).all(2); i, j = np.nonzero(m); I.append(i + d); J.append(ib[j])
    return np.concatenate(I), np.concatenate(J)


def croisements(A, B):
    """A, B : (n,3,3). Rend indices de A, de B, et points de croisement."""
    i, j = paires(A, B)
    if not len(i): return i, j, np.zeros((0, 3))
    Ri, Rj, Pt = [], [], []
    for d in range(0, len(i), 200000):
        a, b = A[i[d:d + 200000]], B[j[d:d + 200000]]; ii, jj = i[d:d + 200000], j[d:d + 200000]
        for x, y in ((a, b), (b, a)):
            for k in range(3): P, Q = x[:, k], x[:, (k + 1) % 3]; t = coupe_seg(P, Q, y); z = ~np.isnan(t); Ri.append(ii[z]); Rj.append(jj[z]); Pt.append(P[z] + (Q[z] - P[z]) * t[z][:, None])
    return np.concatenate(Ri), np.concatenate(Rj), np.concatenate(Pt)


class Fixe:
    """Fuselage allege : triangles, et pour chacun une etiquette lisible (noeud, ou composante de CABINE_MESH)."""
    def __init__(s):
        m = Modele(os.path.join(V.SORTIE_F, "TBM960_FUSELAGE_LOD0.gltf")); T, L = [], []
        for n, cle, mat, X, I in m.morceaux():
            if V.etiquette(mat): continue
            X = X / .0254; t = X[I]
            if n == "CABINE_MESH":
                w = C.soude(X, 1e-5); k = np.unique(C.composantes(w[I], w.max() + 1), return_inverse=True)[1].reshape(-1); L += ["cab%d" % q for q in k]
            else: L += [n + ("/verre" if V.verre(mat) else "")] * len(I)
            T.append(t)
        s.T = np.concatenate(T); s.L = np.array(L); b = (s.T.max(1) > (-22, -12, -145)).all(1) & (s.T.min(1) < (22, 36, -96)).all(1); s.T, s.L = s.T[b], s.L[b]


def pieces(etat, niv=0):
    """{noeud: triangles} du poste dans cet etat (pourcentages)"""
    m = Modele(os.path.join(V.SORTIE_M, "TBM960_POSTE_LOD%d.gltf" % niv)); R = {}
    for n, cle, mat, X, I in m.morceaux(E.temps(etat, niv)):
        if V.etiquette(mat) or mat.get("name") in ("TBM960_POSTE_COLLISION", "TBM960_POSTE_CLIC"): continue
        R.setdefault(n, []).append(X[I] / .0254)
    return {n: np.concatenate(L) for n, L in R.items()}


def decrit(P): return "x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f" % tuple(np.c_[P.min(0), P.max(0)].ravel())


def anime_de(niv=0):
    """{animation: noeuds entraines, descendants compris}"""
    j = json.load(open(os.path.join(V.SORTIE_M, "TBM960_POSTE_LOD%d.gltf" % niv), encoding="utf-8")); N = j["nodes"]

    def desc(i): return [N[i]["name"]] + [x for c in N[i].get("children", []) for x in desc(c)]
    return {a["name"]: sorted({x for c in a["channels"] for x in desc(c["target"]["node"])}) for a in j["animations"]}


def controle(anims=None, pas=range(0, 101, 10), etat=None, seuil=0.):
    F = Fixe(); A = anime_de(); e0 = dict(E.REPOS if etat is None else etat); base = pieces(e0); R = {}
    for a in anims or sorted(A):
        for p in pas:
            e = dict(e0); e[a] = p; M = pieces(e); mob = [n for n in A[a] if n in M]; fx = [n for n in M if n not in mob]; TF = np.concatenate([F.T] + [M[n] for n in fx]); LF = np.concatenate([F.L] + [np.array([n] * len(M[n])) for n in fx])
            for n in mob:
                i, j, P = croisements(M[n], TF); L = LF[j]
                for l in np.unique(L): Q = P[L == l]; R.setdefault((a, n, str(l)), {})[p] = (Q.min(0), Q.max(0))
    return R, F


def boite_de(F, l):
    t = F.T[F.L == l].reshape(-1, 3); return decrit(t) if len(t) else ""


if __name__ == "__main__":
    R, F = controle(sys.argv[1:] or None)
    for (a, n, l), d in sorted(R.items()):
        lo, hi = np.min([v[0] for v in d.values()], 0), np.max([v[1] for v in d.values()], 0); print("%-26s %-24s contre %-22s a %s %% : %s   [piece fixe : %s]" % (a, n, l, ",".join(map(str, sorted(d))), decrit(np.array([lo, hi])), boite_de(F, l)))
