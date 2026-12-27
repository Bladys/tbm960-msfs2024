import json,glob,os
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/"
for f in sorted(glob.glob(P+"*_LOD0.gltf")):
    g=json.load(open(f,encoding="utf-8")); print(os.path.basename(f), len(g["meshes"]),"mailles", len(g["nodes"]),"noeuds")
    for m in g["materials"]: print("   ",m["name"],"DEUX FACES" if m.get("doubleSided") else "", m.get("alphaMode",""), (m.get("pbrMetallicRoughness",{}).get("baseColorTexture") or {}).get("index"), list((m.get("extensions") or {}).keys()))
