# compare les animations de deux projets assembles : issue.py <avant/> <apres/>
import json,sys,os,glob,numpy as np
C={5120:"i1",5121:"u1",5122:"<i2",5123:"<u2",5125:"<u4",5126:"<f4"}; N={"SCALAR":1,"VEC3":3,"VEC4":4}
def lit(d,m):
    g=json.load(open(d+"model/TBM960_%s_LOD0.gltf"%m,encoding="utf-8")); B=[open(d+"model/"+b["uri"],"rb").read() for b in g["buffers"]]
    def acc(i): a=g["accessors"][i]; v=g["bufferViews"][a["bufferView"]]; return np.frombuffer(B[v["buffer"]],C[a["componentType"]],a["count"]*N[a["type"]],v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],-1)
    return {(a["name"],g["nodes"][c["target"]["node"]]["name"],c["target"]["path"]):(acc(a["samplers"][c["sampler"]]["input"]),acc(a["samplers"][c["sampler"]]["output"])) for a in g.get("animations",[]) for c in a["channels"]}
for m in ("PORTES","CABINE","COCKPIT","FUSELAGE"):
    try: A,B=lit(sys.argv[1],m),lit(sys.argv[2],m)
    except FileNotFoundError: continue
    d=[k for k in sorted(set(A)|set(B)) if k not in A or k not in B or A[k][0].shape!=B[k][0].shape or abs(A[k][1].astype(float)-B[k][1].astype(float)).max()>1e-4]
    print(m,len(A),"canaux avant,",len(B),"apres,",len(d),"differents",[("/".join(k),"nouveau" if k not in A else "perdu" if k not in B else "change") for k in d[:14]])
