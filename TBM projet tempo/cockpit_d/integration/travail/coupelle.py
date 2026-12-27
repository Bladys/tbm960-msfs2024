import json,glob,numpy as np,os
O="projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/"
def quat(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def tris(g):
    j=json.load(open(g,encoding="utf-8")); B=open(g[:-5]+".bin","rb").read(); N=j["nodes"]; par={c:i for i,n in enumerate(N) for c in n.get("children",[])}
    for i,n in enumerate(N):
        if "mesh" not in n: continue
        R=np.eye(3); T=np.zeros(3); k=i
        while k is not None: r=quat(N[k].get("rotation",[0,0,0,1]))*np.array(N[k].get("scale",[1,1,1])); T=r@T+np.array(N[k].get("translation",[0,0,0])); R=r@R; k=par.get(k)
        for p in j["meshes"][n["mesh"]]["primitives"]:
            def acc(q,d):
                a=j["accessors"][q]; v=j["bufferViews"][a["bufferView"]]; c={"SCALAR":1,"VEC3":3}[a["type"]]; dt=np.dtype({5126:"f4",5125:"u4",5123:"u2",5121:"u1"}[a["componentType"]]); return np.ndarray((a["count"],c),dt,B,v.get("byteOffset",0)+a.get("byteOffset",0),(v.get("byteStride",dt.itemsize*c),dt.itemsize))
            V=acc(p["attributes"]["POSITION"],3).astype(float)@R.T+T; F=acc(p["indices"],1).astype(int).reshape(-1,3); yield n["name"],j["materials"][p["material"]]["name"] if "material" in p else "",V[F]
def tir(o,d,Q):
    e1=Q[:,1]-Q[:,0]; e2=Q[:,2]-Q[:,0]; h=np.cross(d,e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-12; a=np.where(ok,a,1); s=o-Q[:,0]; u=(s*h).sum(1)/a; q=np.cross(s,e1); v=(d*q).sum(1)/a; t=(e2*q).sum(1)/a; ok&=(u>=0)&(v>=0)&(u+v<=1)&(t>1e-4); return t[ok].min() if ok.any() else None
if __name__=="__main__":
    Z=np.array([0,0,1.10]); o=np.array([-.10,.55,-4.50])+Z; c=np.array([-.481,.69,-4.932])+Z; print("oeil",o,"vise",c); M=[]
    for g in sorted(glob.glob(O+"*/model/*LOD0.gltf")): M+=[(os.path.basename(g)[7:-10],)+x for x in tris(g)]
    w=c-o; w/=np.linalg.norm(w); r=np.cross(w,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,w)
    for y in (.15,.08,0,-.08,-.15):
        for x in (-.2,-.1,0,.1,.2):
            d=w+x*r+y*u; L=sorted([(t,m,n,k) for m,n,k,Q in M for t in [tir(o,d,Q)] if t]); print("%5.2f %5.2f"%(x,y),[(round(t,3),m,n,k) for t,m,n,k in L[:4]])
