import json,numpy as np
MOD="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/final/projet/model/"
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
class Doc:
    def __init__(s,f):
        s.j=json.load(open(MOD+f,encoding="utf-8")); s.b=[np.fromfile(MOD+b["uri"],np.uint8) for b in s.j["buffers"]]
        s.par={}
        for i,n in enumerate(s.j["nodes"]):
            for c in n.get("children",[]): s.par[c]=i
        s.an={}
        for a in s.j.get("animations",[]):
            for c in a["channels"]:
                q=a["samplers"][c["sampler"]]; t=s.acc(q["input"]).astype(float).ravel(); s.an[(c["target"]["node"],c["target"]["path"])]=(a.get("name"),t/max(t[-1],1e-9),s.acc(q["output"]).astype(float).reshape(len(t),-1))
    def acc(s,i):
        a=s.j["accessors"][i]; v=s.j["bufferViews"][a["bufferView"]]; dt=CT[a["componentType"]]; n=NC[a["type"]]; off=v.get("byteOffset",0)+a.get("byteOffset",0); sz=np.dtype(dt).itemsize*n; st=v.get("byteStride",sz); B=s.b[v["buffer"]]
        idx=off+np.arange(a["count"])[:,None]*st+np.arange(sz)[None]; out=B[idx].tobytes(); r=np.frombuffer(out,dt).reshape(a["count"],n)
        if a.get("normalized") and dt in (np.int16,np.int8): r=np.clip(r/np.iinfo(dt).max,-1,1)
        return r
    def loc(s,i,p=None):
        n=s.j["nodes"][i]
        if "matrix" in n: return np.array(n["matrix"],float).reshape(4,4).T
        g={"translation":np.array(n.get("translation",[0,0,0]),float),"rotation":np.array(n.get("rotation",[0,0,0,1]),float),"scale":np.array(n.get("scale",[1,1,1]),float)}
        if isinstance(p,dict): p=p.get(s.j["nodes"][i].get("name"))
        if p is not None:
            for k in g:
                if (i,k) in s.an:
                    _,t,V=s.an[(i,k)]; j=min(max(np.searchsorted(t,p,side="right")-1,0),len(t)-2); f=np.clip((p-t[j])/(t[j+1]-t[j]+1e-12),0,1); a,b=V[j],V[j+1]
                    if k=="rotation" and a@b<0: b=-b
                    g[k]=a+f*(b-a)
                    if k=="rotation": g[k]=g[k]/np.linalg.norm(g[k])
        x,y,z,w=g["rotation"]; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        M=np.eye(4); M[:3,:3]=R*g["scale"]; M[:3,3]=g["translation"]; return M
    def monde(s,i,p=None):
        M=s.loc(i,p)
        while i in s.par: i=s.par[i]; M=s.loc(i,p)@M
        return M
    def mailles(s,p=None):
        for i,n in enumerate(s.j["nodes"]):
            if "mesh" not in n: continue
            M=s.monde(i,p)
            for pr in s.j["meshes"][n["mesh"]]["primitives"]:
                V=s.acc(pr["attributes"]["POSITION"]).astype(float); I=s.acc(pr["indices"]).ravel().astype(int)
                asobo=pr.get("extras",{}).get("ASOBO_primitive")
                if asobo: st=asobo.get("StartIndex",0); ni=asobo["PrimitiveCount"]*3; I=I[st:st+ni]+asobo.get("BaseVertexIndex",0)
                m=s.j["materials"][pr["material"]]["name"] if "material" in pr else "?"
                W=(V@M[:3,:3].T+M[:3,3])/.0254
                yield n.get("name",str(i)),m,W[I].reshape(-1,3,3)
