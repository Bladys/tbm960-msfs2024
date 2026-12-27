# -*- coding: utf-8 -*-
"""Teinte de chaque face des ouvrants dans la livree noire et dans les textures de base : ilots de faces voisines de meme classe, tries par aire. Porte fermee."""
from rendu import *
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
W3 = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float); W3 /= W3.sum(1, keepdims=True)


def teinte_faces(s, livree):
    im = tex(s["albd"], livree); q = np.einsum("ab,nbc->nac", W3, s["UV"]).reshape(-1, 2); return (lis(im, q)[:, :3] * 255).reshape(-1, 4, 3).mean(1)


def classe(c):
    v = c.mean(1); sat = c.max(1) - c.min(1); k = np.where(v < 50, 0, np.where(v < 85, 1, np.where(v < 140, 2, 3))); return np.where(sat > 60, 4, k)
NOMS = ["noir", "gris fonce", "gris moyen", "clair", "colore"]


def ilots(s, titre, aire_min=2e-4, seules=(1, 2, 3, 4), eps=2e-4):
    V = s["V"]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(n, axis=1) / 2; c = teinte_faces(s, LIVREE); b = teinte_faces(s, None); k = classe(c); X = np.round(V.reshape(-1, 3) / eps).astype(np.int64); u, inv = np.unique(X, axis=0, return_inverse=True); T3 = inv.reshape(-1, 3); m = len(u) * 5; I = T3 + (k * len(u))[:, None]; g = coo_matrix((np.ones(len(I) * 2), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), shape=(m, m)); _, l = connected_components(g, False); L = l[I[:, 0]]; R = []
    print("== %s : aire par classe (cm2) : %s" % (titre, ", ".join("%s %.0f" % (NOMS[q], a[k == q].sum() * 1e4) for q in range(5) if (k == q).any())))
    for q in np.unique(L):
        g = L == q; A = a[g].sum(); kk = k[g][0]
        if A < aire_min or kk not in seules: continue
        P_ = V[g].reshape(-1, 3); ce = (V[g].mean(1) * a[g][:, None]).sum(0) / A; no = n[g].sum(0) / 2 / A; R.append((A, kk, g.sum(), ce, no, P_.min(0), P_.max(0), (c[g] * a[g][:, None]).sum(0) / A, (b[g] * a[g][:, None]).sum(0) / A))
    for A, kk, nb, ce, no, lo, hi, cl, ba in sorted(R, key=lambda r: -r[0]):
        print("   %-10s %7.1f cm2 %5d t  centre %6.3f %6.3f %6.3f  normale %5.2f %5.2f %5.2f  boite %.2f %.2f %.2f  livree %3.0f %3.0f %3.0f  base %3.0f %3.0f %3.0f" % (NOMS[kk], A * 1e4, nb, *ce, *no, *(hi - lo), *cl, *ba))


if __name__ == "__main__":
    q = sys.argv[1]
    if q == "carenage":
        S = charge(["FUSELAGE"], {}, garde=lambda n, m, V: np.ones(len(V), bool) if n == "PORTE_CABINE_MESH" and m.endswith("FUSELAGE_AR") else ((V[:, :, 0].min(1) > .40) & (V[:, :, 1].max(1) < -.20) & (V[:, :, 1].min(1) > -.75) & (V[:, :, 2].max(1) < -4.88) & (V[:, :, 2].min(1) > -5.30)) if n == "FUSELAGE_MESH" else np.zeros(len(V), bool))
        for s in S: ilots(s, s["noeud"] + " " + s["mat"])
    if q == "cabine":
        S = charge(["FUSELAGE"], {}, garde=lambda n, m, V: np.ones(len(V), bool) if n == "PORTE_CABINE_MESH" and m.endswith("OUVRANTS") else np.zeros(len(V), bool))
        for s in S: ilots(s, s["noeud"] + " " + s["mat"], 3e-4)
    if q == "pilote":
        S = charge(["FUSELAGE"], {}, garde=lambda n, m, V: np.ones(len(V), bool) if n == "PORTE_PILOTE_MESH" and m.endswith("OUVRANTS") else np.zeros(len(V), bool))
        for s in S: ilots(s, s["noeud"] + " " + s["mat"], 3e-4)
    if q == "soute":
        S = charge(["FUSELAGE"], {}, garde=lambda n, m, V: np.ones(len(V), bool) if n in ("PORTE_SOUTE_MESH", "GPU_TRAPPE_MESH") and m.endswith("OUVRANTS") else np.zeros(len(V), bool))
        for s in S: ilots(s, s["noeud"] + " " + s["mat"], 2e-4)
