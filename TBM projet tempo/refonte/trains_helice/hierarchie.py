# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src"); from gltf_np import Modele
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/model/"
for m in sys.argv[1:]:
    d = Modele(P + "TBM960_%s_LOD0.gltf" % m); j = d.j; N = j["nodes"]
    print("=====", m, "scenes", [N[i].get("name") for i in j["scenes"][0]["nodes"]])
    def va(i, p):
        n = N[i]; t = n.get("translation"); print("%s%s%s%s" % ("  " * p, n.get("name"), " [maillage]" if "mesh" in n else "", "" if t is None else "  t=(%.3f %.3f %.3f)" % tuple(t)))
        for c in n.get("children", []): va(c, p + 1)
    for i in j["scenes"][0]["nodes"]: va(i, 0)
    for a in j.get("animations", []):
        ts = [j["accessors"][s["input"]] for s in a["samplers"]]
        print("ANIM", a["name"], "duree %.2f a %.2f s" % (min(t["min"][0] for t in ts), max(t["max"][0] for t in ts)), "cles", max(t["count"] for t in ts), "noeuds", sorted({(N[c["target"]["node"]]["name"], c["target"]["path"]) for c in a["channels"]}))
    print("materiaux", [(x["name"], x.get("alphaMode", "OPAQUE"), x.get("doubleSided", False), list(x.get("extensions", {}).keys())) for x in j["materials"]])
    print("images", [i.get("uri") for i in j.get("images", [])])
