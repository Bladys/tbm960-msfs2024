# -*- coding: utf-8 -*-
"""Remet au propre les modeles exportes dans travail/ : triangles sans surface retires, normales nulles refaites, coordonnees de texture des vitres sans image ramenees pres de zero (outil verres_uv de l'avion : au-dela de 8, le compilateur perd en finesse).
python propre.py <dossier model>"""
import glob, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [ICI + "/../../socle", ICI]
import lieux; sys.path.append(lieux.SRC_AVION)
import gltf_ecrit, verres_uv


def propre(f):
    d = gltf_ecrit.Doc(f); j = d.j; nt = nn = 0; vus = set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            if p["indices"] in vus: continue
            vus.add(p["indices"]); X = d.D[p["attributes"]["POSITION"]].astype(float); I = d.D[p["indices"]].reshape(-1, 3).astype(int); a = np.linalg.norm(np.cross(X[I[:, 1]] - X[I[:, 0]], X[I[:, 2]] - X[I[:, 0]]), axis=1) / 2; z = a < 1e-12
            if z.any() and not z.all(): gltf_ecrit.garde(d, p, ~z); nt += int(z.sum())
            N = d.D[p["attributes"]["NORMAL"]].astype(float); L = np.linalg.norm(N, axis=1); q = ~(np.abs(L - 1) < 1e-3)
            if q.any():
                X = d.D[p["attributes"]["POSITION"]].astype(float); I = d.D[p["indices"]].reshape(-1, 3).astype(int); F = np.cross(X[I[:, 1]] - X[I[:, 0]], X[I[:, 2]] - X[I[:, 0]]); S = np.zeros_like(X); [np.add.at(S, I[:, k], F) for k in range(3)]; l = np.linalg.norm(S, axis=1); S = np.where(l[:, None] > 0, S / np.maximum(l, 1e-300)[:, None], (0, 1, 0)); N[q] = np.where((L[q] > .1)[:, None], N[q] / np.maximum(L[q], 1e-9)[:, None], S[q]); d.remplace(p["attributes"]["NORMAL"], N); nn += int(q.sum())
    if nt or nn: d.ecrit(f)
    u, r = verres_uv.traite(f, True); return nt, nn, u


def tout(dossier):
    for f in sorted(glob.glob(dossier + "/*.gltf")):
        nt, nn, u = propre(f)
        if nt or nn or u: print("  mis au propre : %s, %d triangles nuls retires, %d normales refaites, %d vitres" % (os.path.basename(f), nt, nn, u))


if __name__ == "__main__": tout(sys.argv[1])
