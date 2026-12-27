"""python compte_niveau.py <dossier model> [niveau] : par noeud, triangles, points, positions seules, positions+normales, positions+UV"""
import sys, json, os, numpy as np
D=sys.argv[1]; q=int(sys.argv[2]) if len(sys.argv)>2 else 1; g=json.load(open(D+"/TBM960_TRAIN_LOD%d.gltf"%q,encoding="utf8")); B=[open(D+"/"+b["uri"],"rb").read() for b in g["buffers"]]
T={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; C=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
def lit(i):
    a=g["accessors"][i]; v=g["bufferViews"][a["bufferView"]]; t=np.dtype(T[a["componentType"]]); c=C[a["type"]]; s=v.get("byteStride") or t.itemsize*c; o=v.get("byteOffset",0)+a.get("byteOffset",0); n=a["count"]
    return np.lib.stride_tricks.as_strided(np.frombuffer(B[v["buffer"]],np.uint8,offset=o,count=(n-1)*s+t.itemsize*c),(n,t.itemsize*c),(s,1)).copy().view(t).reshape(n,c)
tot=np.zeros(5,int); L=[]
for nd in g["nodes"]:
    if "mesh" not in nd: continue
    r=np.zeros(5,int)
    for p in g["meshes"][nd["mesh"]]["primitives"]:
        a=p["attributes"]; x=np.round(lit(a["POSITION"]).astype(float)*2e4).astype(np.int64); n=lit(a["NORMAL"]).astype(float); n=np.round(n/max(np.abs(n).max(),1)*50).astype(np.int64); u=lit(a["TEXCOORD_0"]); u=np.round(u.astype(float)*(8192 if u.dtype==np.float32 else 1)).astype(np.int64); f=lambda *z: len(np.unique(np.concatenate(z,1),axis=0)); ex=p.get("extras",{}).get("ASOBO_primitive",{}); t=ex.get("PrimitiveCount") or g["accessors"][p["indices"]]["count"]//3
        r+=np.array([t,len(x),f(x),f(x,n),f(x,u)])
    L.append((r[1],nd["name"],r)); tot+=r
for _,n,r in sorted(L,key=lambda z:-z[0]): print("%-30s %7d tri %7d pts  pos %6d  +nor %6d  +uv %6d"%(n,*r))
print("total",tot)
