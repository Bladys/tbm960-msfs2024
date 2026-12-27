from com import *
def stats(g):
    tri = 0; acc = {}; lots = 0; mats = set(); tric = 0
    for i, n in enumerate(g.nodes):
        for p in g.prims(i):
            nm = g.matname(p); t = len(g.tri(p))
            if nm == "TBM960_COLLISION": tric += t; continue
            pos = p["attributes"]["POSITION"]; base = p.get("extras", {}).get("ASOBO_primitive", {}).get("BaseVertexIndex", 0)
            tri += t; lots += 1; mats.add(nm)
            T = g.tri(p)
            acc.setdefault(g.d["accessors"][pos]["bufferView"], set()).update(np.unique(T).tolist()) if False else None
            acc[pos] = g.d["accessors"][pos]["count"]
    used = {}
    for i, n in enumerate(g.nodes):
        for p in g.prims(i):
            if g.matname(p) == "TBM960_COLLISION": continue
            a = g.d["accessors"][p["attributes"]["POSITION"]]; key = (a["bufferView"], a.get("byteOffset", 0))
            used.setdefault((i, a["bufferView"]), set()).update(np.unique(g.tri(p)).tolist())
    return tri, sum(len(v) for v in used.values()), sum(acc.values()), lots, len(mats), tric
for lab, ms, root in [("ref", ["FUSELAGE"], lambda m: REF), ("new", MODS, lambda m: PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize())]:
    tot = {}
    for m in ms:
        for k in range(5):
            g = lod(m, k, root(m)); r = stats(g)
            print(lab, m, k, "tri %d  sommets_utilises %d  somme_accesseurs %d  lots %d  matieres %d  tri_collision %d" % r)
            tot[k] = tot.get(k, 0) + r[1]
    print(lab, "sommets tous niveaux", sum(tot.values()), "niveau0", tot[0])
