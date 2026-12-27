import json,numpy as np,struct
G="travail/jeu/model/TBM960_COCKPIT_LOD0"; j=json.load(open(G+".gltf",encoding="utf-8")); B=open(G+".bin","rb").read(); N=j["nodes"]; I={n["name"]:i for i,n in enumerate(N)}; par={c:i for i,n in enumerate(N) for c in n.get("children",[])}
T={5120:"b",5121:"B",5122:"h",5123:"H",5125:"I",5126:"f"}; C={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}
def acc(i):
    a=j["accessors"][i]; v=j["bufferViews"][a["bufferView"]]; d=np.dtype(T[a["componentType"]]); c=C[a["type"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); s=v.get("byteStride",d.itemsize*c)
    x=np.ndarray((a["count"],c),d,B,o,(s,d.itemsize)).astype(float); 
    if a["componentType"]==5126: return x
    if a.get("normalized"): x/=np.iinfo(d).max
    return x
def pos(n):
    i=I[n]; p=np.zeros(3)
    while i is not None: p+=N[i].get("translation",[0,0,0]); i=par.get(i)
    return p
if __name__=="__main__":
    for m in j["materials"]:
        if m["name"] in("CKP_COQUE__MOQUETTE","CKP_CONSOLE","CKP_COQUE"): print(json.dumps(m))
    for t in j["textures"]: pass
    print([ (k,i.get("uri")) for k,i in enumerate(j["images"])])
    for nom,mat in (("SOL_001","CKP_CONSOLE"),("COCKPIT_COQUE","CKP_COQUE__MOQUETTE")):
        for p in j["meshes"][N[I[nom]]["mesh"]]["primitives"]:
            if j["materials"][p["material"]]["name"]!=mat: continue
            print(nom,p["attributes"].keys(),[(k,j["accessors"][a]["componentType"],j["accessors"][a].get("normalized")) for k,a in p["attributes"].items()])
            P=acc(p["attributes"]["POSITION"])+pos(nom); U=acc(p["attributes"]["TEXCOORD_0"]); F=acc(p["indices"]).astype(int).reshape(-1,3); n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); A=np.linalg.norm(n,axis=1)/2; n/=2*A[:,None]+1e-20
            u=U[F]; uv=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1]))/2
            h=n[:,1]>.95; print(" faces",len(F),"boite",P.min(0).round(3),P.max(0).round(3),"dessus",h.sum(),"aire",A[h].sum().round(4)); 
            c=P[F].mean(1)
            if nom=="COCKPIT_COQUE":
                q=pos("SOL_001"); g=h&(np.abs(c[:,0]-q[0])<.45)&(np.abs(c[:,2]-q[2])<.45); print(" pres de la trappe",g.sum(),q)
                h=g
            for k in np.argsort(-A*h)[:14]: print("  ",c[k].round(3),"aire cm2",round(A[k]*1e4,1),"px/mm",round((uv[k]/A[k])**.5*4096/1000,2),"uv",u[k].min(0).round(4),u[k].max(0).round(4))
