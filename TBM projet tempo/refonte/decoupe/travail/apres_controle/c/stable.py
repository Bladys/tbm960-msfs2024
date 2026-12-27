from com import *
import json, collections
S = W + "/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Fuselage/model"
def mats(g): 
    out = {}
    tex = lambda t: os.path.basename(g.d["images"][g.d["textures"][t]["extensions"]["MSFT_texture_dds"]["source"] if "extensions" in g.d["textures"][t] and "MSFT_texture_dds" in g.d["textures"][t]["extensions"] else g.d["textures"][t]["source"]]["uri"])
    def res(o):
        if isinstance(o, dict):
            if "index" in o and isinstance(o["index"], int): o = dict(o); o["index"] = tex(o["index"])
            return {k: res(v) for k, v in o.items() if k not in ("UniqueID","id")}
        if isinstance(o, list): return [res(v) for v in o]
        if isinstance(o, float): return round(o, 4)
        return o
    for m in g.d["materials"]:
        mm = {k: v for k, v in m.items() if k != "extensions"}; ex = dict(m.get("extensions", {})); ex.pop("ASOBO_unique_id", None)
        out[m["name"]] = res(dict(mm, extensions=ex))
    return out
for k in range(5):
    st = G(S + "/TBM960_FUSELAGE_LOD%d.gltf" % k); new = [lod(m, k, PK + "/attachments/Rays/TBM960_%s/model" % m.capitalize()) for m in MODS]
    a = set(st.names()); b = set().union(*[set(g.names()) for g in new])
    print("LOD%d noeuds du stable absents:" % k, sorted(a - b), " nouveaux:", sorted(x for x in b - a if not x.startswith("TBM960_COL_"))[:20])
    sm = mats(st); seen = set()
    for g in new:
        for nm, v in mats(g).items():
            seen.add(nm)
            if nm in sm and v != sm[nm]:
                diff = {kk: (sm[nm].get(kk), v.get(kk)) for kk in set(v) | set(sm[nm]) if sm[nm].get(kk) != v.get(kk)}
                print("  materiau different", os.path.basename(g.path), nm, json.dumps(diff)[:400])
    print("  materiaux du stable absents", sorted(set(sm) - seen), "en plus", sorted(seen - set(sm)))
    # nodes extras / extensions (collisions, etiquettes)
    def extra(gs):
        out = {}
        for g in gs:
            for i, n in enumerate(g.nodes):
                out[g.name(i)] = json.dumps({kk: vv for kk, vv in n.get("extensions", {}).items() if kk != "ASOBO_unique_id"}, sort_keys=True)
        return out
    e1, e2 = extra([st]), extra(new)
    d = [x for x in e1 if x in e2 and e1[x] != e2[x]]
    print("  extensions de noeud differentes", [(x, e1[x][:120], e2[x][:120]) for x in d[:5]])
