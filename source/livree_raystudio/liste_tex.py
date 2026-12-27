import json, os
import avion as A
s = {}
for m in A.MODULES:
    j = json.load(open(os.path.join(A.MODELES, m + "_LOD0.gltf"), encoding="utf-8")); im = lambda t: None if t is None else os.path.basename(j["images"][(lambda x: x.get("source") if x.get("source") is not None else next(iter(x["extensions"].values()))["source"])(j["textures"][t["index"]])]["uri"])
    for mm in j["meshes"]:
        for p in mm["primitives"]:
            q = j["materials"][p["material"]]; r = q.get("pbrMetallicRoughness", {}); k = (m[7:], q.get("name"), im(r.get("baseColorTexture")), im(r.get("metallicRoughnessTexture")), im(q.get("normalTexture")), q.get("alphaMode", "OPAQUE"), tuple(r.get("baseColorFactor", ())), r.get("roughnessFactor"), r.get("metallicFactor")); s[k] = s.get(k, 0) + 1
for k, v in sorted(s.items(), key=str): print(v, *k)
