# Compte exact des triangles, sommets, matériaux et objets dans les glTF attachés à l'avion (lecture seule des en-têtes JSON).
import json, os, re, glob, time
P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"
def compte(f):
    g = json.load(open(f, encoding="utf-8"))
    acc = g.get("accessors", [])
    tri_maille, som_maille = [], []
    for m in g.get("meshes", []):
        t = s = 0
        for p in m["primitives"]:
            ex = (p.get("extras") or {}).get("ASOBO_primitive") or (p.get("extensions") or {}).get("ASOBO_primitive")
            if ex and "PrimitiveCount" in ex:
                t += ex["PrimitiveCount"]
            elif "indices" in p:
                t += acc[p["indices"]]["count"] // 3
            s += acc[p["attributes"]["POSITION"]]["count"]
        tri_maille.append(t); som_maille.append(s)
    T = S = 0
    for n in g.get("nodes", []):
        if "mesh" in n:
            T += tri_maille[n["mesh"]]; S += som_maille[n["mesh"]]
    return T, S, len(g.get("materials", [])), len(g.get("nodes", [])), sum(len(m["primitives"]) for m in g.get("meshes", []))
tot = 0
for x in sorted(glob.glob(P + "attachments/Rays/*/model/*.xml")):
    t = open(x, encoding="utf-8").read()
    lods = re.findall(r'minSize="([\d.]+)"\s+ModelFile="([^"]+)"', t)
    lig = []
    for ms, f in lods:
        q = os.path.join(os.path.dirname(x), f)
        if os.path.exists(q):
            c = compte(q); lig.append((f.split("_")[-1][:4], float(ms)) + c)
    if lig:
        print(os.path.basename(x), time.strftime("%H:%M", time.localtime(os.path.getmtime(os.path.join(os.path.dirname(x), lods[0][1])))), lig[0], "suite :", [(l[2], l[1]) for l in lig[1:]])
        tot += lig[0][2]
print("total niveau 0", tot)
