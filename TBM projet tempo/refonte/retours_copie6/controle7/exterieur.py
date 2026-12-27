# compare, matiere par matiere, la forme de deux projets assembles (LOD0) : exterieur.py <avant/> <apres/>
import json,sys,glob,os,hashlib,numpy as np
def lit(d):
    R={}
    for f in sorted(glob.glob(d+"model/*LOD0.gltf")):
        n=os.path.basename(f)[7:-10]; g=json.load(open(f,encoding="utf-8")); bufs=[open(d+"model/"+b["uri"],"rb").read() for b in g["buffers"]]
        for m in g.get("meshes",[]):
            for p in m["primitives"]:
                a=g["accessors"][p["attributes"]["POSITION"]]; v=g["bufferViews"][a["bufferView"]]; ix=g["accessors"][p["indices"]]["count"]//3; o=v.get("byteOffset",0)+a.get("byteOffset",0); s=v.get("byteStride",12)
                q=np.ndarray((a["count"],3),"<f4",bufs[v["buffer"]],o,(s,4)); u=np.unique(np.round(q*1e4).astype("i4"),axis=0); k=(n,g["materials"][p["material"]]["name"]); r=R.setdefault(k,[0,[]]); r[0]+=ix; r[1].append(hashlib.md5(u.tobytes()).hexdigest())
    return {k:(v[0],tuple(sorted(v[1]))) for k,v in R.items()}
A,B=lit(sys.argv[1]),lit(sys.argv[2]); ch=[k for k in sorted(set(A)|set(B)) if A.get(k)!=B.get(k)]
print(len(A),"matieres avant,",len(B),"apres,",len(ch),"changees")
for k in ch: print("  %-12s %-44s %s -> %s triangles"%(k[0],k[1],A.get(k,(0,))[0],B.get(k,(0,))[0]))
