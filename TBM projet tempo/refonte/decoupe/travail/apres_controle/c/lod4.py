from com import *
from raster import Scene, newg
import numpy as np
for m in MODS:
    g = lod(m, 4, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize())
    s = Scene([g]); A = np.linalg.norm(s.N, axis=1)/2
    e = np.linalg.norm(s.X - np.roll(s.X, 1, 1), axis=2).max(1)
    tiny = np.nonzero(e < .0012)[0]
    print(m, "LOD4 tri", len(s.X), "boite", s.lo.min(0).round(3), s.hi.max(0).round(3), "minuscules", len(tiny))
    for i in tiny: print("     ", s.node[i], s.mat[i], s.X[i].mean(0).round(3), "arete max mm", round(float(e[i])*1000,3))
    k = np.ones(len(s.X), bool); k[tiny] = False
    print("      boite sans les minuscules", s.lo[k].min(0).round(3), s.hi[k].max(0).round(3))
    # bornes declarees des accesseurs, tous niveaux
    for L in range(5):
        g = lod(m, L, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize())
        lo = np.full(3, 1e9); hi = -lo
        for i, n in enumerate(g.nodes):
            for p in g.prims(i):
                a = g.d["accessors"][p["attributes"]["POSITION"]]
                if "min" in a:
                    W = world(g, i); c = np.array([(x, y, z) for x in (a["min"][0], a["max"][0]) for y in (a["min"][1], a["max"][1]) for z in (a["min"][2], a["max"][2])]) @ W[:3, :3].T + W[:3, 3]; lo = np.minimum(lo, c.min(0)); hi = np.maximum(hi, c.max(0))
        print("      LOD%d bornes declarees" % L, lo.round(3), hi.round(3))
# emprise de chaque module, ouvrants ouverts, tous etats intermediaires
for m in MODS:
    lo = np.full(3, 1e9); hi = -lo
    for f in (0, .25, .5, .75, 1):
        for g_ in (0, 1):
            fr = {k: f for k in ("PORTE_CABINE","PORTE_PILOTE","PORTE_COFFRE","ISSUE_SECOURS","TRAPPE_GPU","TRAPPE_OXYGENE")}
            fr.update(GOUVERNE_DIRECTION=g_, GOUVERNE_PROFONDEUR=g_, COMPENSATEUR_DIRECTION=g_, COMPENSATEUR_PROFONDEUR=g_)
            s = Scene([lod(m, 0, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize())], fr, skip=()); lo = np.minimum(lo, s.lo.min(0)); hi = np.maximum(hi, s.hi.max(0))
    print(m, "emprise LOD0 tous etats", lo.round(3), hi.round(3))
