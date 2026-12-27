"""tablette.py : la tablette de la vitre pilote contre la coque (place de logement.json : centre (19,94 ; 15,67 ; -134,06) po)"""
import json, numpy as np
from scipy.spatial import cKDTree
G="H:/TBM 980/TBM 960/TBM projet tempo/tablette/sortie/model/TBM960_TABLETTE_LOD0"; J=json.load(open(G+".gltf",encoding="utf-8")); B=open(G+".bin","rb").read()
def acc(i):
    a=J["accessors"][i]; b=J["bufferViews"][a["bufferView"]]; t={5126:"<f4",5122:"<i2",5123:"<u2",5125:"<u4",5120:"i1"}[a["componentType"]]; n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]; s=np.dtype(t).itemsize*n; st=b.get("byteStride",s); o=b.get("byteOffset",0)+a.get("byteOffset",0); return np.stack([np.frombuffer(B,t,n,o+k*st) for k in range(a["count"])]).astype(float)
def mat(n):
    if "matrix" in n: return np.array(n["matrix"]).reshape(4,4).T
    M=np.eye(4); x,y,z,w=n.get("rotation",[0,0,0,1]); M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(n.get("scale",[1,1,1])); M[:3,3]=n.get("translation",[0,0,0]); return M
P=[]
def va(i,M):
    n=J["nodes"][i]; M=M@mat(n)
    if "mesh" in n:
        for p in J["meshes"][n["mesh"]]["primitives"]: x=acc(p["attributes"]["POSITION"]); P.append((n.get("name"),(x@M[:3,:3].T+M[:3,3])/.0254))
    for c in n.get("children",[]): va(c,M)
for r in J["scenes"][J.get("scene",0)]["nodes"]: va(r,np.eye(4))
A=np.concatenate([p for _,p in P]); print("tablette",A.min(0).round(2),A.max(0).round(2))
F=np.load("nappes.npz"); I=json.loads(bytes(F["info"]).decode()); R=[]
for k,m in enumerate(I):
    if "%d_b_v"%k in F.files and not m["noeud"].startswith("COQ_ARR"):
        v=F["%d_b_v"%k]; q=F["%d_b_q"%k]; w=np.random.default_rng(0).dirichlet([1]*4,(len(q),12)); s=np.concatenate([v,(v[q][:,None]*w[...,None]).sum(2).reshape(-1,3)]); d,i=cKDTree(A).query(s); j=d.argmin(); R.append((d[j]*25.4,m["noeud"],m["ile"],s[j].round(2)))
R.sort(key=lambda t:t[0]); [print("%.1f mm %s %s %s"%t) for t in R[:5]]
