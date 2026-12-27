# -*- coding: utf-8 -*-
import sys, os, json, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltf_np import Modele
D = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"
for f in sorted(glob.glob(D + "/*_LOD0.gltf")):
    m = Modele(f); par = {}
    for i, n in enumerate(m.N):
        if "mesh" not in n: continue
        for k, p in enumerate(m.j["meshes"][n["mesh"]]["primitives"]):
            ma = m.j["materials"][p["material"]] if "material" in p else {}
            q = ma.get("pbrMetallicRoughness", {}); t = q.get("baseColorTexture")
            im = None
            if t:
                tx = m.j["textures"][t["index"]]; s = tx.get("source")
                if s is None: s = next(iter(tx["extensions"].values()))["source"]
                im = os.path.basename(m.j["images"][s]["uri"])
            c = (ma.get("name"), im, tuple(q.get("baseColorFactor", [])), ma.get("alphaMode"))
            e = par.setdefault(c, [0, 0, []]); e[0] += m.j["accessors"][p["indices"]]["count"] // 3; e[1] += 1; e[2].append(n["name"])
    print("==", m.nom, "anims", [a["name"] for a in m.j.get("animations", [])])
    for c, e in sorted(par.items(), key=lambda x: str(x[0])): print("   ", c, e[0], "tri", e[1], "prim", sorted(set(e[2]))[:6], "..." if len(set(e[2])) > 6 else "")
