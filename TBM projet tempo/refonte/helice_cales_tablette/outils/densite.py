# -*- coding: utf-8 -*-
"""Remplissage et densite des planches d'un modele : python densite.py <a.gltf> [taille couleur] ; par matiere : part de planche couverte (dessinee en 2048), pixels par mm (mediane ponderee par l'aire, et cinquieme centile), par noeud."""
import sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils"); from gltf_np import Modele
m = Modele(sys.argv[1]); TA = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; Q = {}
for i, n in enumerate(m.N):
    if "mesh" not in n or "ROTATION" in n.get("name", "") or "OMBRE" in n.get("name", ""): continue
    for p in m.j["meshes"][n["mesh"]]["primitives"]:
        if "TEXCOORD_0" not in p["attributes"]: continue
        ma = m.j["materials"][p["material"]]["name"]
        if "CLIC" in ma or "ECRAN" in ma: continue
        X = m.lit(p["attributes"]["POSITION"]).astype(float); U = m.lit(p["attributes"]["TEXCOORD_0"]).astype(float); T = m.lit(p["indices"]).reshape(-1, 3).astype(int); x, u = X[T], U[T]; a3 = np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1) / 2; e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; a2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
        Q.setdefault(ma, []).append((n["name"], a3, a2, u))
for ma, L in Q.items():
    im = Image.new("1", (2048, 2048)); d = ImageDraw.Draw(im)
    for _, _, _, u in L:
        for t in u: d.polygon([tuple(v % 1.0000001 * 2048) for v in t], fill=1)
    a3 = np.concatenate([l[1] for l in L]); r = np.concatenate([np.sqrt(l[2] / np.maximum(l[1], 1e-14)) for l in L]) * TA / 1000; o = np.argsort(r); c = np.cumsum(a3[o]) / a3.sum(); print("%s : remplie a %.0f %%, %.2f px/mm (mediane), %.2f (5e centile) en %d" % (ma, 100 * np.asarray(im).mean(), r[o][np.searchsorted(c, .5)], r[o][np.searchsorted(c, .05)], TA))
