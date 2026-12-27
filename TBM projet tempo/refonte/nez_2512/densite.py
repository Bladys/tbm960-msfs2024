import json, numpy as np
G=json.load(open("socle/jeu/model/TBM960_COCKPIT_LOD0.gltf",encoding="utf8")); B=open("socle/jeu/model/TBM960_COCKPIT_LOD0.bin","rb").read()
T={5120:"i1",5121:"u1",5122:"<i2",5123:"<u2",5125:"<u4",5126:"<f4",5131:"<f2"}; K={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}
def acc(i):
    a=G["accessors"][i]; v=G["bufferViews"][a["bufferView"]]; t=np.dtype(T[a["componentType"]]); k=K[a["type"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); s=v.get("byteStride",0) or t.itemsize*k
    x=np.ndarray((a["count"],k),t,B,o,(s,t.itemsize)).copy()
    if a.get("normalized"): x=x/np.iinfo(t).max
    return x.astype(float)
R={}
for n in G["nodes"]:
    if "mesh" not in n: continue
    for p in G["meshes"][n["mesh"]]["primitives"]:
        m=G["materials"][p["material"]]["name"]
        if "__PANNEAU" not in m: continue
        x=p.get("extras",{}).get("ASOBO_primitive",{}); I=acc(p["indices"]).astype(int).ravel(); I=I[x.get("StartIndex",0):][:3*x.get("PrimitiveCount",len(I))]+x.get("BaseVertexIndex",0)
        P=acc(p["attributes"]["POSITION"])[:,:3]; U=acc(p["attributes"]["TEXCOORD_0"])[:,:2]; t=I.reshape(-1,3); a=np.linalg.norm(np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]),axis=1)/2; q=(U[t[:,1]]-U[t[:,0]]),(U[t[:,2]]-U[t[:,0]]); b=abs(q[0][:,0]*q[1][:,1]-q[0][:,1]*q[1][:,0])/2
        R.setdefault(m,[]).append((a.sum()*1e4,np.sqrt(b.sum()/a.sum()),n["name"]))
for m,L in R.items():
    L.sort(reverse=True); A=sum(l[0] for l in L); d=np.array([l[1] for l in L]); w=np.array([l[0] for l in L]); c=np.argsort(d); med=d[c][np.searchsorted(np.cumsum(w[c]),w.sum()/2)]
    print("%s aire %.0f cm2, %d pieces, densite mediane %.2f, part a +-20 %% : %.0f %%"%(m,A,len(L),med,100*w[abs(d/med-1)<.2].sum()/A))
    for l in L[:14]: print("   %7.1f cm2  x%.2f  %s"%(l[0],l[1]/med,l[2]))
print("--- par triangle, pondere par l'aire")
for n in G["nodes"]:
    if "mesh" not in n: continue
    for p in G["meshes"][n["mesh"]]["primitives"]:
        m=G["materials"][p["material"]]["name"]
        if "__PANNEAU" not in m: continue
        x=p.get("extras",{}).get("ASOBO_primitive",{}); I=acc(p["indices"]).astype(int).ravel(); I=I[x.get("StartIndex",0):][:3*x.get("PrimitiveCount",len(I))]+x.get("BaseVertexIndex",0)
        P=acc(p["attributes"]["POSITION"])[:,:3]; U=acc(p["attributes"]["TEXCOORD_0"])[:,:2]; t=I.reshape(-1,3); a=np.linalg.norm(np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]),axis=1)/2*1e4; q=(U[t[:,1]]-U[t[:,0]]),(U[t[:,2]]-U[t[:,0]]); b=abs(q[0][:,0]*q[1][:,1]-q[0][:,1]*q[1][:,0])/2*1e4
        d=np.sqrt(b/np.maximum(a,1e-9)); g=np.sqrt(b.sum()/a.sum()); r=d/g; c=np.argsort(r); s=np.cumsum(a[c])/a.sum(); print(m,"moyenne",round(g,3)," quantiles 1 5 25 50 75 95 99 % :",[round(float(r[c][np.searchsorted(s,k)]),2) for k in (.01,.05,.25,.5,.75,.95,.99)],"| part a +-20 %%: %.0f %%"%(100*a[abs(r-1)<.2].sum()/a.sum()),"| r<.7: %.1f cm2, r>1.4: %.1f cm2"%(a[r<.7].sum(),a[r>1.4].sum()))
        e=r>1.4
        if a[e].sum()>5: C=(P[t[e]].mean(1)*a[e][:,None]).sum(0)/a[e].sum(); print("    dense centre",C.round(3),"etendue",np.ptp(P[t[e]].reshape(-1,3),0).round(3))
