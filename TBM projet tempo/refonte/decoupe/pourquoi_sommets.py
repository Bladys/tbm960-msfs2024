# -*- coding: utf-8 -*-
"""Pourquoi tant de sommets ? Niveau 0 de chaque module : sommets si seules les places comptaient, avec les coutures de l'image, avec les aretes nettes, et reels. Puis les noeuds les plus chers en coutures.
    python pourquoi_sommets.py <dossier des modeles> [MODELE...]"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "avion", "src"))
import numpy as np, decoupe as DC
from gltf_np import Modele
D = sys.argv[1]; QUI = sys.argv[2:] or DC.MODELES; tot = np.zeros(5)
print("%-20s %9s %8s | sommets par triangle : places seules, + coutures de l'image, + aretes nettes seules, reels" % ("module", "triangles", "sommets"))
for m in QUI:
    g = Modele(os.path.join(D, m + "_LOD0.gltf")); S = np.zeros(5); N = {}
    for n in g.N:
        if "mesh" not in n: continue
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            a = p["attributes"]; I = g.lit(p["indices"]).reshape(-1); X = np.round(g.lit(a["POSITION"]).astype(float) * 2e5).astype(np.int64); u = np.round(g.lit(a["TEXCOORD_0"]).astype(float) * 65536).astype(np.int64) if "TEXCOORD_0" in a else np.zeros((len(X), 2), int); no = np.round(g.lit(a["NORMAL"]).astype(float) * 300).astype(np.int64); q = lambda *c: len(np.unique(np.concatenate(c, 1), axis=0)); s = np.array([len(I) // 3, q(X), q(X, u), q(X, no), len(X)]); S += s; N[n["name"]] = N.get(n["name"], 0) + s
    tot += S; print("%-20s %9d %8d | %.2f  %.2f  %.2f  %.2f" % (m, S[0], S[4], *(S[1:] / S[0])))
    for k, s in sorted(N.items(), key=lambda x: -(x[1][2] - x[1][1]))[:5]: print("      %-26s %7d triangles : %.2f  %.2f  %.2f  %.2f" % (k, s[0], *(s[1:] / s[0])))
print("%-20s %9d %8d | %.2f  %.2f  %.2f  %.2f" % ("ensemble", tot[0], tot[4], *(tot[1:] / tot[0])))
