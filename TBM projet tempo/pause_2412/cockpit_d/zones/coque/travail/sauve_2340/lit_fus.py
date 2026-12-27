# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/poste/outils")
from gltf_np import Modele
M=Modele("H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/TBM960_FUSELAGE_LOD0.gltf")
for i,n in enumerate(M.N):
    print(i,n["name"],{k:v for k,v in n.items() if k not in("name","children")}, "enf",[M.N[c]["name"] for c in n.get("children",[])][:12])
print("animations",[a["name"] for a in M.j.get("animations",[])])
print("mats",[m["name"] for m in M.j["materials"]])
