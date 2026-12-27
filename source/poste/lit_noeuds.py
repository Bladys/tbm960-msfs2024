import sys, json
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils")
from gltf_np import Modele
for q in range(5):
    m = Modele("H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/TBM960_FUSELAGE_LOD%d.gltf" % q); j = m.j
    print("=== LOD", q, "noeuds", len(j["nodes"]), "maillages", len(j["meshes"]), "accesseurs", len(j["accessors"]), "vues", len(j["bufferViews"]), "anims", len(j.get("animations", [])), "skins", len(j.get("skins", [])), "scenes", j["scenes"])
    for i, n in enumerate(j["nodes"]):
        if n["name"].startswith("CABINE"):
            print(i, {k: v for k, v in n.items()})
            print("   maille", json.dumps(j["meshes"][n["mesh"]])[:900])
            p = j["meshes"][n["mesh"]]["primitives"][0]
            for k, a in list(p["attributes"].items()) + [("IDX", p["indices"])]:
                A = j["accessors"][a]; print("     ", k, a, {x: A[x] for x in A if x not in ("min", "max")}, j["bufferViews"][A["bufferView"]])
    print({k: (v if len(json.dumps(v)) < 300 else "...") for k, v in j.items() if k in ("asset", "extensionsUsed", "extensionsRequired", "extensions", "extras", "scene", "buffers")})
