from com import *
import json
def liste(g, lab):
    for i, n in enumerate(g.nodes):
        memo = {}
        for p in g.prims(i):
            m = g.d["materials"][p["material"]]
            if m.get("alphaMode") != "BLEND": continue
            W_ = world(g, i, None, memo); X = (g.acc(p["attributes"]["POSITION"])[:, :3] @ W_[:3, :3].T + W_[:3, 3])[g.tri(p)]
            print("  %-10s %-24s %-26s %6d  boite %s %s" % (lab, g.name(i), m["name"], len(X), X.min((0,1)).round(2), X.max((0,1)).round(2)))
liste(lod("FUSELAGE", 0, REF), "ref")
for m in MODS: liste(lod(m, 0, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize()), m)
g = lod("FUSELAGE", 0, PK + "/attachments/Rays/TBM960_Fuselage/model")
for m in g.d["materials"]:
    if m.get("alphaMode") == "BLEND": print(m["name"], json.dumps({k: v for k, v in m.get("extensions", {}).items()})[:300])
