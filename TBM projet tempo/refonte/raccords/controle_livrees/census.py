import json,glob,os,collections,sys
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"
MODS={"TBM960_CAPOT","TBM960_FUSELAGE","TBM960_EMPENNAGE","TBM960_PORTES","TBM960_CABINE","TBM960_HELICE","TBM960_MOTEUR","TBM960_TRAIN","TBM960_AILE_GAUCHE","TBM960_AILE_DROITE","TBM960_TRAIN_GAUCHE","TBM960_TRAIN_DROIT"}
LIV=set(f[:-9] for f in os.listdir(T+"/livree/sortie/Raystudio_N530VX/texture") if f.endswith("_ALBD.png"))
use=collections.defaultdict(collections.Counter)
tot=collections.Counter(); files=sorted(glob.glob(T+"/avion/projet/model/**/*.gltf",recursive=True))
print(len(files),"gltf ; modules:",sorted(set(os.path.basename(f).rsplit("_LOD",1)[0] for f in files)))
for f in files:
    j=json.load(open(f,encoding="utf-8")); b=os.path.basename(f)[:-5]; mod,lod=b.rsplit("_LOD",1) if "_LOD" in b else (b,"-")
    for n in j.get("nodes",[]):
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            m=j["materials"][p["material"]] if "material" in p else {}
            t=m.get("pbrMetallicRoughness",{}).get("baseColorTexture")
            names=[]
            if t is not None:
                tx=j["textures"][t["index"]]; s=tx.get("source")
                if s is None: s=next(iter(tx["extensions"].values()))["source"]
                names=os.path.basename(j["images"][s]["uri"].replace("\\","/")).split(".")[0]
            else:
                names=m.get("name","")+"_ALBD"
            key=names[:-5] if names.endswith("_ALBD") else names
            if key in LIV:
                use[key][(mod,lod)]+=j["accessors"][p["indices"]]["count"]//3
for k in sorted(use):
    l0={m:v for (m,l),v in use[k].items() if l=="0"}
    out={m:v for (m,l),v in use[k].items() if m not in MODS}
    print("%-30s lod0 %s"%(k,l0),"| HORS OUTIL: %s"%sorted(set(m for (m,l) in use[k] if m not in MODS)) if out else "")
print("planches livree sans face:",sorted(LIV-set(use)))
