# couvert.py : part de la surface visible des portes (faces dehors et dedans) cachee derriere leur propre volume de collision, porte fermee ; un rayon part de la peau, dans le sens de sa normale
import sys
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions"]
import numpy as np, volumes as v

def tire(O, D, T, loin):
    """vrai si le rayon (O, D) touche un triangle entre 0,05 et loin pouces"""
    A, E, F = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; R = np.zeros(len(O), bool); L = np.full(len(O), np.inf)
    for i in range(0, len(O), 2000):
        o, d = O[i:i + 2000, None], D[i:i + 2000, None]; p = np.cross(d, F[None]); q = np.einsum("ijk,jk->ij", p, E)
        with np.errstate(divide="ignore", invalid="ignore"):
            s = o - A; u = np.einsum("ijk,ijk->ij", s, p) / q; w = np.cross(s, E[None]); b = np.einsum("ijk,ijk->ij", np.broadcast_to(d, w.shape), w) / q; t = np.einsum("ijk,jk->ij", w, F) / q
        k = (np.abs(q) > 1e-9) & (u >= 0) & (b >= 0) & (u + b <= 1) & (t > .05) & (t < loin); R[i:i + 2000] = k.any(1); L[i:i + 2000] = np.where(k, t, np.inf).min(1)
    return R, L

def mesure(modele="TBM960_FUSELAGE", portes=(("PORTE_CABINE", "PORTE_CABINE_MESH"), ("PORTE_PILOTE", "PORTE_PILOTE_MESH"), ("ISSUE", "ISSUE_MESH"), ("PORTE_SOUTE", "PORTE_SOUTE_MESH")), n=6000):
    L = {x["porteur"]: x for x in v.volumes(modele)}; m = v.lu(modele); g = np.random.default_rng(1); S = {}
    P = {n2: X[I] / v.PO for n2, c, ma, X, I in m.morceaux(None) if n2 in [p[1] for p in portes]}
    P = {}
    for n2, c, ma, X, I in m.morceaux(None):
        if n2 in [p[1] for p in portes]: P.setdefault(n2, []).append(X[I] / v.PO)
    for por, me in portes:
        T = np.concatenate(P[me]); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(N, axis=1) / 2; k = g.choice(len(T), n, p=a / a.sum()); r = np.sqrt(g.random(n)); q = g.random(n); w = np.c_[1 - r, r * (1 - q), r * q]; O = np.einsum("ij,ijk->ik", w, T[k]); D = N[k] / (2 * a[k][:, None])
        c = np.array([0, 8, 0]) if modele == "TBM960_FUSELAGE" else np.array([0, 0, 0]); e = O - c; e[:, 2] = 0; e /= np.linalg.norm(e, axis=1, keepdims=True); cosinus = (D * e).sum(1); V, F = L[por]["V"], L[por]["F"]; t, l = tire(O, D, V[F], 4.)
        for nom, z in (("dehors", cosinus > .6), ("dedans", cosinus < -.6)):
            S[por, nom] = 100 * t[z].mean(); print("  %-14s %-7s %5.1f %% de la surface derriere le volume, de %.2f po (moyenne) et %.2f po (9 sur 10) ; %d points" % (por, nom, 100 * t[z].mean(), l[z & t].mean() if (z & t).any() else 0, np.percentile(l[z & t], 90) if (z & t).any() else 0, z.sum()))
    return S

if __name__ == "__main__":
    mesure()
