# -*- coding: utf-8 -*-
"""noeuds_np.py (Python de l'atelier, sans Blender) : range les noeuds calcules dans travail/noeuds.npz et noeuds.json, que monte.py relit dans Blender."""
import json, os
import numpy as np


def soude(V, pas=4e-3):
    """Sommets confondus a 4 microns pres (mm)."""
    _, i, inv = np.unique(np.round(V / pas).astype(np.int64), axis=0, return_index=True, return_inverse=True); return i, inv.ravel()


def coupe_faces(V, f):
    """Face de plus de quatre cotes -> triangles (oreilles, dans son plan) ; rend les positions dans la face."""
    if len(f) <= 4: return [tuple(range(len(f)))]
    from mailles import oreilles
    P = V[list(f)]; n = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(f) - 1)); n = n / np.linalg.norm(n); x = P[1] - P[0]; x = x / np.linalg.norm(x); y = np.cross(n, x); return [tuple(int(a) for a in t) for t in oreilles(np.stack([P @ x, P @ y], 1))]


def tableaux(n, UVP):
    """Un noeud -> sommets (S, mm, depuis le pivot), faces, textures 0..1, normales, matieres, exemplaire d'ilot."""
    V, F, U, N, M, I, D, k = [], [], [], [], [], [], [], 0
    for l in n.lots:
        V.append(l["v"])
        for f, uv, no, m, il, d in zip(l["f"], l["uv"], l["n"], l["m"], l["il"], l["d"]): 
            A, t = UVP[il]; uv, no = np.asarray(uv, float) @ A.T + t, np.asarray(no, float)
            for c in coupe_faces(l["v"], f): c = list(c); F.append([f[i] + k for i in c]); U.append(uv[c]); N.append(no[c]); M.append(m); I.append(il); D.append(d)
        k += len(l["v"])
    V = np.vstack(V) - n.pivot; i, inv = soude(V); G = [[int(inv[a]) for a in f] for f in F]; ok = [j for j, g in enumerate(G) if len(set(g)) == len(g)]; mats = sorted(set(M)); return dict(v=V[i], fi=np.array([a for j in ok for a in G[j]], np.int32), fn=np.array([len(G[j]) for j in ok], np.int32), uv=np.vstack([U[j] for j in ok]), n=np.vstack([N[j] for j in ok]), m=np.array([mats.index(M[j]) for j in ok], np.int32)), mats, [I[j] for j in ok]


def ecrit(N, UVP, base):
    A, J = {}, []
    for n in N:
        d, mats, il = tableaux(n, UVP)
        for k, v in d.items(): A[n.nom + "|" + k] = v
        u = sorted(set(il)); A[n.nom + "|il"] = np.array([u.index(x) for x in il], np.int32); J.append(dict(nom=n.nom, pivot=n.pivot.tolist(), parent=n.parent, mats=mats, ilots=u, cotes=list(getattr(n, "cotes", (1, -1))), noms=getattr(n, "noms", None)))
    np.savez(base + ".npz.neuf.npz", **A); os.replace(base + ".npz.neuf.npz", base + ".npz"); json.dump(J, open(base + ".json.neuf", "w"), indent=0); os.replace(base + ".json.neuf", base + ".json"); return J
