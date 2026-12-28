import bpy, sys, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; R=[]
for f in A[:2]:
    with bpy.data.libraries.load(f) as (s,d): d.objects=[n for n in s.objects if n=="COQ_PLAFOND"]
    o=d.objects[0]; m=o.data; v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); R.append(v@M[:3,:3].T+M[:3,3])
c={}; r=np.round(R[0]*1e5).astype(np.int64); _,w=np.unique(r,axis=0,return_inverse=True); w=w.ravel()
for p in m.polygons:
    for a,b in p.edge_keys: k=tuple(sorted((int(w[a]),int(w[b])))); c[k]=c.get(k,0)+1
bd=set(); [bd.update(k) for k,n in c.items() if n==1]; g=np.isin(w,list(bd)); d=np.linalg.norm(R[0]-R[1],axis=1)*1000
print("bord",int(g.sum()),"bouge",int((g&(d>.01)).sum()),"max",round(float(d[g].max()),3)); e=g&(np.abs(R[0][:,0])>.30)&(d>.01); print("bord exterieur |x|>.30 bouge",int(e.sum()),"max",float(d[e].max()) if e.any() else 0)
q=g&(R[0][:,1]>3.2)&(R[0][:,1]<3.7)&(np.abs(R[0][:,0])>.29); 
for x in sorted({tuple(p) for p in R[0][q].round(3).tolist()},key=lambda p:(p[0]>0,p[1]))[:24]: print(x,end=" ")
print("fin")
