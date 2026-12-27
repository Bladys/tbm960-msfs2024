# -*- coding: utf-8 -*-
"""Triangles du fond et des cotes du logement vide dans chaque niveau du fuselage, avec leurs UV."""
import numpy as np, geo as G, os
np.set_printoptions(precision=5, suppress=True, linewidth=200)
for lod in range(5):
    m = G.Modele(os.path.join(G.MOD, "TBM960_FUSELAGE_LOD%d.gltf" % lod))
    for i, n in enumerate(m.N):
        if n["name"] != "CABINE_MESH": continue
        for k, p in enumerate(m.j["meshes"][n["mesh"]]["primitives"]):
            P = m.lit(p["attributes"]["POSITION"]); I = m.lit(p["indices"]).reshape(-1, 3); U = m.lit(p["attributes"]["TEXCOORD_0"]); N = m.lit(p["attributes"]["NORMAL"]); T = P[I]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(g, axis=1) + 1e-15; g = g / a[:, None]
            q = (g[:, 2] < -.99) & (T[:, :, 0].max(1) > -.40) & (T[:, :, 0].min(1) < -.16) & (T[:, :, 1].min(1) > .44) & (T[:, :, 1].max(1) < .56) & (T[:, :, 2].min(1) > -2.92) & (T[:, :, 2].max(1) < -2.84)
            print("LOD", lod, "attributs", {k_: m.j["accessors"][v]["componentType"] for k_, v in p["attributes"].items()}, "indices", m.j["accessors"][p["indices"]]["componentType"], len(I), "tri ; plans de face :", sorted({round(float(z), 4): int((np.round(T[q][:, 0, 2], 4) == round(float(z), 4)).sum()) for z in T[q][:, 0, 2]}.items()))
            f = q & (T[:, 0, 2] > -2.875)
            if f.any() and lod < 2:
                for t in np.flatnonzero(f): print("   tri", t, I[t], (P[I[t]] * 1000).round(2).tolist(), U[I[t]].tolist(), N[I[t][0]])
