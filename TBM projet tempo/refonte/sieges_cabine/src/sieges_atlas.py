# -*- coding: utf-8 -*-
"""Ou est chaque piece du siege dans la carte CKP_SIEGES, densite par piece, et statistiques des cartes (relief, rugosite, ombre, couleur)."""
import sys, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
from gltf_np import Modele
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; M = T + "cockpit_d/integration/projet/"; O = T + "refonte/sieges_cabine/images/"
d = Modele(M + "model/TBM960_COCKPIT_LOD0.gltf"); W = d.mondes()
R = {}
for i, n in enumerate(d.N):
    if "mesh" not in n: continue
    for p in d.j["meshes"][n["mesh"]]["primitives"]:
        if d.j["materials"][p["material"]]["name"] != "CKP_SIEGES": continue
        P = d.lit(p["attributes"]["POSITION"]).astype(float) @ W[i][:3, :3].T + W[i][:3, 3]; UV = d.lit(p["attributes"]["TEXCOORD_0"]).astype(float); I = d.lit(p["indices"]).astype(int).reshape(-1, 3)
        R.setdefault(n["name"], []).append((P[I], UV[I], p["attributes"].keys()))
print("attributs :", sorted(next(iter(R.values()))[0][2]))
tot = 0
for n in sorted(R):
    P = np.concatenate([r[0] for r in R[n]]); U = np.concatenate([r[1] for r in R[n]]) * 4096
    a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2 * 1e6; e1, e2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; b = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; k = a > .5; q = np.sqrt(b[k] / a[k]); o = np.argsort(q); med = q[o][np.searchsorted(np.cumsum(a[k][o]), a[k].sum() / 2)]
    tot += len(P); print("%-28s %6d t  %.3f m2  %.2f px/mm (4096)  uv %s %s" % (n, len(P), a.sum() / 1e6, med, U.min((0, 1)).round().astype(int), U.max((0, 1)).round().astype(int)))
print(tot)
for f in ("ALBD", "NORM", "COMP"):
    im = Image.open(M + "texture/CKP_SIEGES_%s.png" % f).convert("RGB"); im.resize((1100, 1100), Image.LANCZOS).save(O + "atlas_sieges_%s.png" % f)
