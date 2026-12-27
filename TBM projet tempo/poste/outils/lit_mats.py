import sys, json
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils")
from gltf_np import Modele
f = sys.argv[1] if len(sys.argv) > 1 else "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/TBM960_FUSELAGE_LOD0.gltf"
m = Modele(f); j = m.j
print({k: (len(v) if isinstance(v, list) else v) for k, v in j.items() if k not in ("nodes", "meshes", "accessors", "bufferViews", "materials")})
for i, M in enumerate(j["materials"]): print(i, json.dumps(M))
print("images"); 
for i, x in enumerate(j.get("images", [])): print(i, x)
print("textures"); 
for i, x in enumerate(j.get("textures", [])): print(i, x)
print("samplers", j.get("samplers"))
