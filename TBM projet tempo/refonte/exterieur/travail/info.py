import json
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/"
for m in ("FUSELAGE", "AILE_GAUCHE", "CAPOT"):
    j = json.load(open(P + "model/TBM960_%s_LOD0.gltf" % m, encoding="utf-8")); print(m, json.dumps(j["asset"])[:600], j.get("extensionsUsed"))
    p = j["meshes"][0]["primitives"][0]; print({k: (j["accessors"][v]["componentType"], j["accessors"][v]["type"], j["accessors"][v].get("normalized")) for k, v in p["attributes"].items()}, p.get("extras"))
