import json, glob, os
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/"
for m in ("FUSELAGE", "AILE_GAUCHE", "CAPOT"):
    j = json.load(open(P + "model/TBM960_%s_LOD0.gltf" % m, encoding="utf-8")); print("==", m)
    ims = [os.path.basename(i["uri"].replace("\\", "/")) for i in j.get("images", [])]
    def tx(t):
        if not t: return None
        x = j["textures"][t["index"]]; s = x.get("source"); s = next(iter(x["extensions"].values()))["source"] if s is None else s; return ims[s]
    for a in j["materials"]:
        b = a.get("pbrMetallicRoughness", {}); print(a["name"], a.get("alphaMode"), "deux" if a.get("doubleSided") else "", "|", tx(b.get("baseColorTexture")), tx(b.get("metallicRoughnessTexture")), tx(a.get("normalTexture")), tx(a.get("occlusionTexture")), tx(a.get("emissiveTexture")), "| fac", b.get("baseColorFactor"), b.get("metallicFactor"), b.get("roughnessFactor"), "| ext", json.dumps(a.get("extensions", {}))[:400])
print(sorted(os.listdir(P + "texture"))[:200]); print(sorted(os.listdir(P + "texture.RAYSTUDIO_N530VX")))
print([d for d in os.listdir(P) if d.startswith("texture")])
