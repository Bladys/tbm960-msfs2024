import json,glob,os,sys
import numpy as np
M=sys.argv[1]
def q2m(q):
    x,y,z,w=q; n=np.sqrt(x*x+y*y+z*z+w*w); x,y,z,w=x/n,y/n,z/n,w/n
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def loc(n):
    if "matrix" in n: return np.array(n["matrix"]).reshape(4,4).T
    T=np.eye(4); T[:3,:3]=q2m(n.get("rotation",[0,0,0,1]))@np.diag(n.get("scale",[1,1,1])); T[:3,3]=n.get("translation",[0,0,0]); return T
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
def acc(g,b,i):
    a=g["accessors"][i]; bv=g["bufferViews"][a["bufferView"]]; o=bv.get("byteOffset",0)+a.get("byteOffset",0); n=NC[a["type"]]; dt=np.dtype(CT[a["componentType"]]); st=bv.get("byteStride",0) or dt.itemsize*n
    if st==dt.itemsize*n: return np.frombuffer(b,dt,a["count"]*n,o).reshape(a["count"],n)
    return np.stack([np.frombuffer(b,dt,n,o+k*st) for k in range(a["count"])])
np.set_printoptions(precision=4,suppress=True)
for f in sorted(glob.glob(M+"/TBM960_HELICE*.gltf")):
    g=json.load(open(f,encoding="utf-8")); b=open(os.path.join(M,g["buffers"][0]["uri"]),"rb").read()
    P={}
    for i,n in enumerate(g["nodes"]):
        for c in n.get("children",[]): P[c]=i
    def G(i):
        L=loc(g["nodes"][i]); return G(P[i])@L if i in P else L
    print("==",os.path.basename(f))
    for i,n in enumerate(g["nodes"]):
        if n["name"] in("PROP_DETAIL","PROP_ROTATION","PROP_INTERNE"):
            R=G(i)[:3,:3]; print("  ",n["name"],"axe X ->",R[:,0]," axe Y ->",R[:,1]," axe Z ->",R[:,2])
    for s in g["skins"]:
        ibm=acc(g,b,s["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
        ref=None; mx=0
        for j,m in zip(s["joints"],ibm):
            K=G(j)@m
            if ref is None: ref=K; print("   skin",s.get("name"),"G*IBM du premier joint:\n",K)
            e=abs(K-ref).max(); mx=max(mx,e)
            if e>1e-3: print("     joint",g["nodes"][j]["name"],"ecart",round(float(e),4))
        print("     ecart max entre joints :",float(mx)," skeleton:",s.get("skeleton"), " joints:",[g["nodes"][j]["name"] for j in s["joints"]])
