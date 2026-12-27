# -*- coding: utf-8 -*-
"""Définition et étirement des textures, mesurés sur le fichier exporté (niveau 0) : pour chaque triangle, les deux échelles de l'image sur la surface (pixels par millimètre).
    python densite.py <dossier model> [cote=4096] [mini=2.0]
Tout est pondéré par l'aire. étirement = grande échelle / petite échelle ; 1 = aucun."""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "..", "commun")]; sys.dont_write_bytecode = True
import chemin, numpy as np
from verifier_export import G

A = sys.argv[1:]; D = A[0]; Q = dict(a.split("=", 1) for a in A[1:]); COTE, MINI = float(Q.get("cote", 4096)), float(Q.get("mini", 2.0))
g = G(os.path.join(D, "TBM960_GROUPE_PARC_LOD0.gltf")); R = {}
for i, n in enumerate(g.N):
    if "mesh" not in n or n["name"].startswith("CLIC_"): continue
    for p in g.j["meshes"][n["mesh"]]["primitives"]:
        m = g.j["materials"][p["material"]]["name"] if "material" in p else "sans"; a = p["attributes"]
        if "TEXCOORD_0" not in a or "GB23" not in m: continue
        X, U, T = g.acc(a["POSITION"]).astype(float) * 1000, g.acc(a["TEXCOORD_0"]).astype(float) * COTE, g.acc(p["indices"])[:, 0].astype(int).reshape(-1, 3)
        E1, E2 = X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]; aire = np.linalg.norm(np.cross(E1, E2), axis=1) / 2; ok = aire > 1e-3; E1, E2, T, aire = E1[ok], E2[ok], T[ok], aire[ok]; u = E1 / np.linalg.norm(E1, axis=1, keepdims=True); w = np.cross(np.cross(E1, E2), u); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-12)
        P = np.stack([np.stack([np.einsum("ij,ij->i", E1, u), np.einsum("ij,ij->i", E2, u)], 1), np.stack([np.zeros(len(E1)), np.einsum("ij,ij->i", E2, w)], 1)], 1); V = np.stack([U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]], 2); s = np.linalg.svd(V @ np.linalg.inv(P), compute_uv=False); R.setdefault(m, []).append(np.c_[aire, s, np.full(len(aire), i)])
def q(v, p, c): o = np.argsort(v); w = np.cumsum(c[o]); return [float(v[o][np.searchsorted(w, k * w[-1])]) for k in p]
for m, L in sorted(R.items()):
    Z = np.concatenate(L); c, s0, s1 = Z[:, 0], Z[:, 1], Z[:, 2]; d = np.sqrt(s0 * s1); e = s0 / np.maximum(s1, 1e-9); a, b, h = q(d, (.1, .5, .9), c); print("%-28s aire %6.2f m2 ; définition (pixels par mm) : moyenne %.2f, 10 %% %.2f, médiane %.2f, 90 %% %.2f ; %.0f %% de l'aire à %.1f ou plus ; étirement : médiane %.2f, 95 %% %.2f, %.2f %% de l'aire au-delà de 1,5" % (m, c.sum() / 1e6, np.sqrt((d * d * c).sum() / c.sum()), a, b, h, 100 * c[d >= MINI].sum() / c.sum(), MINI, *q(e, (.5, .95), c), 100 * c[e > 1.5].sum() / c.sum()))
    if Q.get("pires"):
        k = np.argsort(-1.0 * (e > 1.5) * c * e)[:int(Q["pires"])]; print("   plus étirés :", "; ".join("%s aire %.0f mm2 x%.1f" % (g.N[int(Z[j, 3])]["name"], c[j], e[j]) for j in k if e[j] > 1.5))
