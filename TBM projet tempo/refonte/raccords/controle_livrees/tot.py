import json
M="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/projet/model/"
mods=["CAPOT","FUSELAGE","EMPENNAGE","PORTES","CABINE","HELICE","MOTEUR","TRAIN","AILE_GAUCHE","AILE_DROITE","TRAIN_GAUCHE","TRAIN_DROIT"]
t=0
for m in mods:
    j=json.load(open(M+"TBM960_%s_LOD0.gltf"%m,encoding="utf-8"))
    for n in j["nodes"]:
        if "mesh" in n:
            for p in j["meshes"][n["mesh"]]["primitives"]: t+=j["accessors"][p["indices"]]["count"]//3
print(t)
