# -*- coding: utf-8 -*-
"""Inventaire des modeles 3D de l'avion : triangles par niveau, matieres, taille et densite des textures."""
import sys, os, glob, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src"); from gltf_np import Modele
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/"; R = []
for f in sorted(glob.glob(P + "model/TBM960_*_LOD0.gltf")):
    m = os.path.basename(f)[7:-10]; niv = []
    for k in range(6):
        g = f.replace("LOD0", "LOD%d" % k)
        if os.path.exists(g): d = Modele(g); niv.append(sum(d.j["accessors"][p["indices"]]["count"] // 3 for q in d.j["meshes"] for p in q["primitives"]))
    d = Modele(f); M = {}
    for n, (i, k), ma, X, I in d.morceaux():
        p = d.j["meshes"][d.N[i]["mesh"]]["primitives"][k]; T = X[I]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; nm = ma.get("name", "?"); r = M.setdefault(nm, dict(t=0, a=0., d=[], w=[], im=None, no=False)); r["t"] += len(I); r["a"] += a.sum(); b = ma.get("pbrMetallicRoughness", {}).get("baseColorTexture"); r["no"] = r["no"] or "normalTexture" in ma
        if b and "TEXCOORD_0" in p["attributes"]:
            tx = d.j["textures"][b["index"]]; s = tx.get("source"); s = next(iter(tx["extensions"].values()))["source"] if s is None else s; u = os.path.basename(d.j["images"][s]["uri"].replace("\\", "/")); r["im"] = u; A = d.j["accessors"][p["attributes"]["TEXCOORD_0"]]; v = d.j["bufferViews"][A["bufferView"]]; ct = {5126: np.float32, 5123: np.uint16, 5122: np.int16}[A["componentType"]]; q = np.frombuffer(d.b, ct, A["count"] * 2, v.get("byteOffset", 0) + A.get("byteOffset", 0)).reshape(-1, 2); q = q.view(np.float16) if ct is np.uint16 and not A.get("normalized") else q / 65535. if ct is np.uint16 else q; q = q.astype(float)[I]; z = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])) / 2; r["d"].append(np.sqrt(z / np.maximum(a, 1e-14))); r["w"].append(a)
    print("== %-16s triangles %s" % (m, " / ".join(map(str, niv))))
    for nm, r in sorted(M.items(), key=lambda e: -e[1]["t"]):
        if r["t"] < 300: continue
        s = "sans image"
        if r["im"]:
            g = P + "texture/" + r["im"]; w = Image.open(g).size[0] if os.path.exists(g) else 0; D = np.concatenate(r["d"]); W = np.concatenate(r["w"]); o = np.argsort(D); c = np.cumsum(W[o]) / W.sum(); med = D[o][np.searchsorted(c, .5)] * w / 1000; s = "%s %d px, %.2f px/mm%s" % (r["im"][:34], w, med, ", relief" if r["no"] else ", SANS relief")
        print("     %-28s %7d t %7.2f m2  %s" % (nm[:28], r["t"], r["a"], s))
