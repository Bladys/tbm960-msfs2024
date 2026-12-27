import json,glob,os,sys,re
import xml.etree.ElementTree as ET
M=sys.argv[1]
for base in ("TBM960_HELICE","TBM960_CAPOT","TBM960_MOTEUR"):
    x=ET.parse(os.path.join(M,base+".xml")).getroot()
    lods=[l.get("ModelFile") for l in x.find("LODS")]
    refs=set()
    for t in x.iter("UseTemplate"):
        for k in ("NODE_VISIBLE_AT_HIGH_RPM","NODE_VISIBLE_AT_LOW_RPM","NODE_ID","IN_BASE_NAME"):
            e=t.find(k)
            if e is not None: refs.add(("noeud",e.text))
        e=t.find("ANIM_NAME")
        if e is not None: refs.add(("animation",e.text))
    print("==",base,"references:",sorted(refs))
    for f in lods:
        g=json.load(open(os.path.join(M,f),encoding="utf-8"))
        noms={n["name"] for n in g["nodes"]}; an={a.get("name") for a in g.get("animations",[])}
        dup=[n for n in noms if sum(1 for m in g["nodes"] if m["name"]==n)>1]
        man=[r for r in refs if (r[0]=="noeud" and r[1] not in noms) or (r[0]=="animation" and r[1] not in an)]
        nv=sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for m in g["meshes"] for p in m["primitives"])
        mats=[(m["name"],m.get("extras",{}).get("ASOBO_material_code")) for m in g["materials"]]
        prim=sum(len(m["primitives"]) for m in g["meshes"])
        att=set(k for m in g["meshes"] for p in m["primitives"] for k in p["attributes"])
        print("  ",f,"noeuds",len(noms),"doublons",dup,"meshes",len(g["meshes"]),"prims",prim,"sommets",nv,"manquants",man)
        print("      anims",sorted(a for a in an if a),"mats",mats,"attributs",sorted(att),"skins",len(g.get("skins",[])))
