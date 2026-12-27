# -*- coding: utf-8 -*-
"""Morceaux (coques connexes) fabriques, absents du jeu et visibles portes ouvertes. perdus.py prepare | vues <debut> <fin> | bilan"""
import sys, glob; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle, scene
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def coques(tri):
    v, inv = np.unique(np.round(tri.reshape(-1, 3), 4), axis=0, return_inverse=True); f = inv.reshape(-1, 3); n = len(v); g = coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)); _, c = connected_components(g, directed=False); return c[f[:, 0]], f
def retourne(tri, f):
    """Reproduit le choix de Blender (recalc_face_normals) : True si la coque, telle que la source l'oriente, sera retournee."""
    a = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; c = (tri.mean(1) * a[:, None]).sum(0) / max(a.sum(), 1e-20); d = np.linalg.norm(tri - c, axis=2); m = d.max(); I, J = np.nonzero(d > m - 1e-5); best = None
    for i, j in zip(I, J):
        p, q, r = tri[i, j], tri[i, (j + 1) % 3], tri[i, (j + 2) % 3]; u = (p - c) / m; e0, e1 = (q - p), (r - p); l0, l1 = np.linalg.norm(e0), np.linalg.norm(e1)
        if min(l0, l1) < 1e-9: continue
        e0, e1 = e0 / l0, e1 / l1; ed = max(u @ e0, u @ e1); n = np.cross(e0, e1); n /= np.linalg.norm(n) + 1e-20; w = u @ n; k = (round(ed, 5), abs(w))
        if best is None or k > best[0]: best = (k, w < 0)
    e = np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); _, nb = np.unique(e, axis=0, return_counts=True); return (best[1] if best else False), bool((nb == 1).any())
def liste():
    G = pickle.load(open(TR + "sources.pkl", "rb")); A = pickle.load(open(TR + "absents.pkl", "rb"))["absent"]; L = []
    for n, g in G.items():
        if n.startswith("GRILLE") or not A[n].any(): continue
        c, f = coques(g["tri"]); t = g["tri"]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
        for k in np.unique(c[A[n]]):
            m = c == k; q = m & A[n]; L.append(dict(piece=n, tri=t[q], part=ar[q].sum() / max(ar[m].sum(), 1e-12), aire=ar[q].sum(), fin=max(set(np.array(g["fin"])[q]), key=list(np.array(g["fin"])[q]).count), tout=t[m], f=f[m], sens=g["sens"]))
    return [l for l in L if l["aire"] > .05]
VUES = [(c, az, el, d) for c in (1, -1) for az in (-60, -35, -12, 12, 35, 60) for el, d in ((-8, 60), (12, 48), (35, 60))]
if sys.argv[1] == "vues":
    a, b = int(sys.argv[2]), int(sys.argv[3]); L = liste(); S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); base_ = np.concatenate([s["V"] for s in S]); nb = len(base_); tri = np.concatenate([base_] + [l["tri"] * IN for l in L]); pc = np.concatenate([np.full(len(l["tri"]), i) for i, l in enumerate(L)]); R = np.zeros((36, len(L)), int)
    for i in range(a, b):
        c, az, el, d = VUES[i]; x, e = np.radians(az), np.radians(el); v = V(c * 9, 2.5, 52 - 6 * np.sin(x)); o = v + np.array([c * np.cos(x) * np.cos(e), np.sin(e), np.sin(x) * np.cos(e)]) * d * IN; X = scene.lance(tri, regarde(o, v, .52), 900, 680, "p%d" % i); t = X[..., 0].astype(int).ravel(); t = t[t >= nb] - nb; R[i] = np.bincount(pc[t], minlength=len(L))
    np.save(TR + "perdus_%02d.npy" % a, R); print(a, b, len(L), "coques", R.sum())
elif sys.argv[1] == "bilan":
    L = liste(); R = sum(np.load(f) for f in sorted(glob.glob(TR + "perdus_[0-9][0-9].npy"))); s = R.sum(0); o = np.argsort(-s)
    print("coques absentes et visibles :", (s > 40).sum(), "pour", s.sum(), "pixels")
    for i in o[:60]:
        if s[i] < 40: break
        l = L[i]; P = l["tri"].reshape(-1, 3); st = -P[:, 2] - 3.85; ret, ouv = retourne(l["tout"], l["f"]); j = R[:, i].argmax(); print("%-22s %6d px (pire %5d en %s) %-14s x %6.1f..%5.1f y %6.1f..%5.1f s %5.1f..%5.1f  absent a %3d %%  tri %4d %s %s" % (l["piece"], s[i], R[j, i], VUES[j][:3], l["fin"], P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), st.min(), st.max(), 100 * l["part"], len(l["tri"]), "OUVERTE" if ouv else "fermee", "RETOURNEE par Blender" if ret else ""))
