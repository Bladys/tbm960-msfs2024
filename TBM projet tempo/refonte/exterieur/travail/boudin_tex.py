"""boudin_tex.py : taches des boudins dans l'image de couleur de l'aile, livree par livree (aucun rendu)"""
import glob, os, sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
from planche import *
from gltf_np import Modele
P_ = T + "cockpit_d/integration/projet/"; d = Modele(P_ + "model/TBM960_AILE_GAUCHE_LOD0.gltf"); j = d.j
for n, (i, k), ma, X, I in d.morceaux(None):
    if n == "AILES_G_MESH" and ma["name"] == "TBM960_AILE":
        a = j["accessors"][j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]["TEXCOORD_0"]]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16, 5131: np.float16, 5122: np.int16}[a["componentType"]]; q = np.frombuffer(d.b, ct, a["count"] * 2, o).reshape(-1, 2).astype(float); q = q / (65535 if ct == np.uint16 else 32767 if ct == np.int16 else 1); c = X[I].mean(1); u = q[I].mean(1)
        arm = 1.0986 - c[:, 2]; b = (arm < 4.444 + .021 * c[:, 0] - .02) & (arm < 4.366 + .0268 * c[:, 0] + .05) & (c[:, 0] > .9) & (c[:, 0] < 4.2); print("triangles de boudin", b.sum()); U = u[b]
for L in sorted(glob.glob(P_ + "texture*")):
    for suf in ("ALBD", "COMP"):
        f = [x for x in glob.glob(L + "/TBM960_AILE_%s*" % suf) if x.lower().endswith((".png", ".dds", ".tif", ".tga"))]
        if not f: print(os.path.basename(L), suf, "absent : reprend celle de base"); continue
        im = np.asarray(Image.open(f[0]).convert("RGB")).astype(float); H, W_ = im.shape[:2]; p = im[np.clip((U[:, 1] % 1 * H).astype(int), 0, H - 1), np.clip((U[:, 0] % 1 * W_).astype(int), 0, W_ - 1)]; print(os.path.basename(L), suf, im.shape[:2], "mediane", np.median(p, 0).round(0), "du 5e au 95e centile", np.percentile(p, 5, 0).round(0), np.percentile(p, 95, 0).round(0))
