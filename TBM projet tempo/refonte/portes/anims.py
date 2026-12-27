# -*- coding: utf-8 -*-
"""Liste les animations des portes : noeuds touches, chemin, duree, parent."""
import sys, json, numpy as np
sys.dont_write_bytecode = True
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/model/TBM960_%s_LOD0.gltf"
m = sys.argv[1]; mot = sys.argv[2:]
j = json.load(open(P % m, encoding="utf-8"))
N = j["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
b = open((P % m).replace(".gltf", ".bin"), "rb").read() if False else None
for a in j.get("animations", []):
    if mot and not any(q in a["name"] for q in mot): continue
    print("==", a["name"], len(a["channels"]), "canaux")
    for c in a["channels"]:
        t = c["target"]; s = a["samplers"][c["sampler"]]; ac = j["accessors"][s["input"]]
        i = t.get("node")
        if i is None: print("   ", c); continue
        ch = []; k = i
        while k in par: k = par[k]; ch.append(N[k].get("name"))
        print("   %-34s %-12s n=%d t %.2f..%.2f  parent %s" % (N[i].get("name"), t["path"], ac["count"], (ac.get("min") or [0])[0], (ac.get("max") or [0])[0], " < ".join(x or "?" for x in ch[:3])))
