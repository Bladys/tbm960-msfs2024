import json, os, glob, sys, numpy as np
RF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte"
base = RF + "/raccords/essai/projet_pose"
T = {5120: ("i1", 1), 5121: ("u1", 1), 5122: ("<i2", 2), 5123: ("<u2", 2), 5125: ("<u4", 4), 5126: ("<f4", 4)}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
for d in (base + "/model", base + "/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays"):
    n = bad = 0; sc = {}
    for f in glob.glob(d + "/**/TBM960_PORTES_LOD*.gltf", recursive=True) + glob.glob(d + "/**/TBM960_CABINE_LOD*.gltf", recursive=True):
        j = json.load(open(f, encoding="utf-8")); b = open(os.path.join(os.path.dirname(f), j["buffers"][0]["uri"]), "rb").read(); n += 1
        if len(b) != j["buffers"][0]["byteLength"]: bad += 1; print("taille du .bin", f)
        for h in j.get("meshes", []):
            for p in h["primitives"]:
                a = j["accessors"][p["indices"]]; v = j["bufferViews"][a["bufferView"]]; dt, s = T[a["componentType"]]; off = v.get("byteOffset", 0) + a.get("byteOffset", 0); nv = j["accessors"][p["attributes"]["POSITION"]]["count"]
                extra = p.get("extras", {}).get("ASOBO_primitive")
                if off + a["count"] * s > len(b): bad += 1; print("indices hors tampon", os.path.basename(f))
                elif extra is None and np.frombuffer(b, dt, a["count"], off).max() >= nv: bad += 1; print("indice >= sommets", os.path.basename(f), h.get("name"))
        for m in j.get("materials", []):
            q = (m.get("extensions", {}).get("ASOBO_material_detail_map") or {}).get("detailNormalTexture")
            if q: sc[os.path.basename(f), m["name"]] = q.get("scale")
    print(d.split("projet_pose/")[1][:40], ":", n, "modeles,", bad, "defauts ; matieres a grain", len(sc), "; forces", sorted(set(sc.values()), key=str))
