from com import *
import re, collections, sys
PM = {m: PK + "/attachments/Rays/TBM960_" + m.capitalize() for m in MODS}
g = {(m, k): lod(m, k, PM[m] + "/model") for m in MODS for k in range(5)}
ref = {k: lod("FUSELAGE", k, REF) for k in range(5)}
for k in range(5):
    seen = collections.defaultdict(list)
    for m in MODS:
        c = collections.Counter(g[m, k].names())
        for n, v in c.items():
            if v > 1: print("LOD%d %s doublon interne %s x%d" % (k, m, n, v))
            seen[n].append(m)
    d = {n: v for n, v in seen.items() if len(v) > 1}
    rn = set(ref[k].names())
    print("LOD%d noeuds en double entre modules:" % k, d)
    print("LOD%d dans l'ancien, absents:" % k, sorted(rn - set(seen)))
    print("LOD%d nouveaux:" % k, sorted(set(seen) - rn))
# references des XML, systems.cfg
for m in MODS:
    x = open(PM[m] + "/model/TBM960_%s.xml" % m, encoding="utf-8").read()
    x = re.sub(r"<!--.*?-->", "", x, flags=re.S)
    meshes = re.findall(r"<(?:IN_BASE_NAME|NODE_ID|IE_NODE_ID|NODE_NAME)>([^<]+)<", x)
    anims = re.findall(r"<ANIM_NAME>([^<]+)<", x)
    for k in range(5):
        gg = g[m, k]; names = set(gg.names()); an = [a["name"] for a in gg.d.get("animations", [])]
        miss = [r for r in meshes if r not in names]; ma = [a for a in anims if a not in an]
        nomesh = [r for r in meshes if r in names and "mesh" not in gg.nodes[gg.names().index(r)]]
        orphan = [a for a in an if a not in anims]
        print(m, "LOD%d" % k, "clics/noeuds manquants", miss, "sans maillage", nomesh, "anim manquantes", ma, "anim sans comportement", orphan)
    s = PM[m] + "/config/systems.cfg"
    if os.path.exists(s):
        for line in open(s, encoding="utf-8"):
            if not line.startswith("lightdef"): continue
            f = dict((a.split(":", 1)[0].strip(), a.split(":", 1)[1].strip()) for a in line.split("=", 1)[1].split("#") if ":" in a)
            eff = f["EffectFile"]; ok = os.path.exists(PM[m] + "/effects/" + eff + ".fx") or eff.startswith("LIGHT_ASOBO")
            res = []
            for k in range(5):
                gg = g[m, k]; names = gg.names()
                bad = []
                if f["Node"] not in names: bad.append("Node")
                em = f.get("EmMesh"); mat = f.get("EmMeshMaterialName")
                if em not in names: bad.append("EmMesh")
                else:
                    pm = {gg.matname(p) for p in gg.prims(names.index(em))}
                    if mat not in pm: bad.append("mat " + str(mat) not in pm and "materiau")
                if bad: res.append((k, bad))
            print(" feu", m, f["Name"], "effet", eff, ok, "manques:", res)
# anciens materiaux/films
