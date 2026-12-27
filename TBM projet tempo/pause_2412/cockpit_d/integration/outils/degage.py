# -*- coding: utf-8 -*-
"""degage.py : ce qui cache chaque ecran a l'oeil du pilote, sur la copie integration/projet (tous les modules accroches au poste, au repos). Lance des rayons de l'oeil vers une grille de points de chaque vitre et nomme les noeuds touches avant la vitre.
python degage.py [x,y,a de l'oeil]"""
import glob, json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]
import gltf_ecrit, morceaux as MO
MOD = ICI + "/../projet/model/"; OEIL = (12.6, 22.3, -142.5)


def triangles(f):
    """(sommets de triangle en pouces H, numero de noeud, noms) ; noeuds a rotation au repos nulle ou ignoree"""
    d = gltf_ecrit.Doc(MOD + f); j = d.j; t = MO.positions(d); V, K, N, M = [], [], [], []
    for n in j["nodes"]:
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            m = j["materials"][p["material"]]; nom = m["name"]
            X = np.asarray(d.D[p["attributes"]["POSITION"]], float) / .0254 + t[n["name"]]; I = np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(int); V.append(X[I]); K.append(np.full(len(I), len(N))); N.append(n["name"]); M.append(nom)
    return np.vstack(V), np.concatenate(K), N, M


def touche(o, C, V):
    """pour chaque rayon o -> C : distances (0..1) des triangles V touches, liste (rayon, triangle)"""
    e1, e2 = V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]; R = []
    for i, c in enumerate(C):
        d = c - o; h = np.cross(d, e2); a = np.einsum("ij,ij->i", e1, h); ok = np.abs(a) > 1e-9; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s = o - V[:, 0]; u = f * np.einsum("ij,ij->i", s, h); q = np.cross(s, e1); v = f * np.einsum("j,ij->i", d, q); t = f * np.einsum("ij,ij->i", e2, q); g = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .01) & (t < .995); R += [(i, k, t[k]) for k in np.nonzero(g)[0]]
    return R


def regarde(oeil=OEIL, n=7, m=5):
    F = ["TBM960_COCKPIT_LOD0.gltf", "TBM960_FUSELAGE_LOD0.gltf", "TBM960_TABLETTE_LOD0.gltf"]; V, K, N, M = [], [], [], []
    for f in F: v, k, x, y = triangles(f); g = (v[..., 2].max(1) > oeil[2] - 1) & (v[..., 2].min(1) < -96) & (np.abs(v[..., 0]).min(1) < 26); V.append(v[g]); K.append(k[g] + len(N)); N += x; M += y
    V, K = np.vstack(V), np.concatenate(K); R = {}; sans = {i for i, x in enumerate(N) if M[i] in ("CKP_COLLISION", "CKP_OCCULTEUR") or x.startswith(("TAB_ZONE", "TBM960_COL_")) or "COLLISION" in x}; g = ~np.isin(K, list(sans)); V, K = V[g], K[g]
    for i, x in enumerate(N):
        if not M[i].startswith("TBM960_ECRAN"): continue
        P = V[K == i].reshape(-1, 3)
        if not len(P): continue
        g, dr = P[:, 0].max(), P[:, 0].min(); h = P[P[:, 1] > P[:, 1].mean()].mean(0); b = P[P[:, 1] <= P[:, 1].mean()].mean(0); u, w = np.meshgrid((np.arange(n) + .5) / n, (np.arange(m) + .5) / m); C = np.c_[g + (dr - g) * u.ravel(), (h[1] + (b[1] - h[1]) * w.ravel()), (h[2] + (b[2] - h[2]) * w.ravel())]; q = K != i; T = touche(np.array(oeil, float), C, V[q]); kk = K[q]; par = {}
        for r, t, _ in T: par.setdefault(N[kk[t]], set()).add(r)
        R[M[i] + " " + x] = (len({r for r, _, _ in T}) / len(C), {a: len(s) / len(C) for a, s in sorted(par.items(), key=lambda e: -len(e[1]))})
    return R


if __name__ == "__main__":
    o = tuple(float(v) for v in sys.argv[1].split(",")) if len(sys.argv) > 1 else OEIL
    for k, (c, p) in regarde(o).items(): print("%-46s cache a %3.0f %%  %s" % (k, 100 * c, ", ".join("%s %.0f %%" % (a, 100 * b) for a, b in list(p.items())[:8])))
