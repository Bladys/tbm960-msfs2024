import json,numpy as np,glob,sys
T="H:/TBM 980/TBM 960/TBM projet tempo/"; M=T+"cockpit_d/integration/final/projet/model/"
def load(path):
    g=json.load(open(path)); base=path.rsplit("/",1)[0] if "/" in path else "."; bins=[open(M+b["uri"],"rb").read() for b in g["buffers"]]
    CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
    def acc(i):
        a=g["accessors"][i]; bv=g["bufferViews"][a["bufferView"]]; dt=CT[a["componentType"]]; n=NC[a["type"]]; off=bv.get("byteOffset",0)+a.get("byteOffset",0); st=bv.get("byteStride",0) or n*dt().itemsize
        raw=np.frombuffer(bins[bv["buffer"]],np.uint8,count=st*(a["count"]-1)+n*dt().itemsize,offset=off)
        idx=(np.arange(a["count"])[:,None]*st+np.arange(n*dt().itemsize)[None]).ravel(); return np.frombuffer(raw[idx].tobytes(),dt).reshape(a["count"],n),a
    nodes=g["nodes"]; par={c:i for i,n in enumerate(nodes) for c in n.get("children",[])}
    def mat(i):
        n=nodes[i]
        if "matrix" in n: A=np.array(n["matrix"],float).reshape(4,4).T
        else:
            t=n.get("translation",[0,0,0]); x,y,z,w=n.get("rotation",[0,0,0,1]); s=n.get("scale",[1,1,1])
            R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); A=np.eye(4); A[:3,:3]=R*s; A[:3,3]=t
        return mat(par[i])@A if i in par else A
    out=[]
    for i,n in enumerate(nodes):
        if "mesh" not in n: continue
        A=mat(i)
        for p in g["meshes"][n["mesh"]]["primitives"]:
            V,a=acc(p["attributes"]["POSITION"]); V=V.astype(float)
            ix,_=acc(p["indices"]); ix=ix.astype(np.int64).ravel()
            ex=p.get("extensions",{}).get("ASOBO_primitive",{}); start=ex.get("StartIndex",0); cnt=ex.get("PrimitiveCount",len(ix)//3)*3; bvx=ex.get("BaseVertexIndex",0)
            tri=ix[start:start+cnt].reshape(-1,3)+bvx
            if a["componentType"]==5122: V=V/32767.0
            W=V@A[:3,:3].T+A[:3,3]
            out.append((n.get("name"),g["materials"][p["material"]]["name"],W,tri))
    return out
