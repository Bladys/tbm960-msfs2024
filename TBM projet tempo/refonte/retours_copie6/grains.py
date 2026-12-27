# echelle du grain (UVScale) et rugosite par matiere : copie 6 contre modele neuf
import json, glob, os, sys
def lit(d):
    r={}
    for f in sorted(glob.glob(d+"/*LOD0.gltf")+glob.glob(d+"/*LOD00.gltf")):
        j=json.load(open(f,encoding="utf-8"))
        for m in j.get("materials",[]):
            e=(m.get("extensions") or {}).get("ASOBO_material_detail_map") or {}; r[(os.path.basename(f)[:26],m["name"])]=(e.get("UVScale"),round(m.get("pbrMetallicRoughness",{}).get("roughnessFactor",1),3))
    return r
a,b=lit(sys.argv[1]),lit(sys.argv[2]); print(len(a),len(b),"matieres"); n=0
for k in sorted(set(a)|set(b)):
    if a.get(k)!=b.get(k): n+=1; print(k[1][:44].ljust(45),k[0][:22].ljust(23),a.get(k),"->",b.get(k))
print("differences",n)
