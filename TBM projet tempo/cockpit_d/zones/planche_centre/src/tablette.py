# -*- coding: utf-8 -*-
"""tablette.py : triangles de la tablette (lecture seule de T/tablette) dans le repere « bandeau », rangee et pendant sa sortie. Ecrit travail/tablette.npz."""
import sys, json, os
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0] = [T + "poste/outils", T + "cockpit_d/socle"]
import numpy as np, gltf_np as G, repere as R
m = G.Modele(T + "tablette/sortie/model/TBM960_TABLETTE_LOD0.gltf"); B = R.PLANS["bandeau"]
print("noeuds :", [(n["name"], "maille" if "mesh" in n else "") for n in m.N]); print("animations :", [(a["name"], [m.N[c["target"]["node"]]["name"] + "." + c["target"]["path"] for c in a["channels"]], [round(float(m.lit(a["samplers"][0]["input"])[k]), 3) for k in (0, -1)]) for a in m.j.get("animations", [])])
print([x for x in dir(m) if not x.startswith("_")])
D = {}; temps = np.linspace(0, 3.333, 21)
def local(X): return B.uv(X / .0254)
for n, k, mat, X, I in m.morceaux():
    q = local(X); print("%-18s %5d triangles  u %.1f %.1f  v %.1f %.1f  n %.1f %.1f  %s" % (n, len(I), *np.stack([q.min(0), q.max(0)], 1).ravel(), mat.get("name")))
    if n in ("TAB_LOGEMENT", "TAB_ZONE_LOGEMENT"): D["%s_%d_v" % (n, k[1])] = q; D["%s_%d_t" % (n, k[1])] = I
for j, t in enumerate(temps):
    V, F, o = [], [], 0
    for n, k, mat, X, I in m.morceaux({"TAB_CORPS": t, "TAB_GRIFFES": t}):
        if n in ("TAB_CORPS", "TBM960_ECRAN_T"): q = local(X); V.append(q); F.append(I + o); o += len(q)
    V = np.vstack(V); D["corps_%02d_v" % j] = V; D["corps_%02d_t" % j] = np.vstack(F); print("t %.2f  u %.1f %.1f  v %.1f %.1f  n %.1f %.1f" % (t, *np.stack([V.min(0), V.max(0)], 1).ravel()))
np.savez_compressed("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/tablette.npz", temps=temps, **D)
