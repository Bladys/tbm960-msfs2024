# sort les triangles des pieces de la reunion neuve portees par la porte du pilote (reperes du modele, metres) ; lecture seule
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); T=[]; N=[]; K={}
for o in bpy.data.objects:
    if o.type!="MESH": continue
    d={k:o[k] for k in o.keys() if isinstance(o[k],(str,int,float))}; p=o.parent.name if o.parent else ""; g=[v.name for v in o.vertex_groups]; q=str(d.get("os_") or d.get("os") or o.parent_bone or p or g[:1])
    K.setdefault(q,[]).append(o.name)
    if "PILOTE" not in q.upper(): continue
    m=o.data; m.calc_loop_triangles(); v=np.empty(len(m.vertices)*3,"f8"); m.vertices.foreach_get("co",v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; t=np.empty(len(m.loop_triangles)*3,"i4"); m.loop_triangles.foreach_get("vertices",t)
    X=v[t.reshape(-1,3)]; T.append(np.stack([X[...,0],X[...,2],-X[...,1]],-1)); N+=[o.name]*len(X)
for q,l in K.items(): print("OS",q,len(l),l[:3])
if T: np.savez_compressed(a[1],T=np.concatenate(T).astype("f4"),N=np.array(N)); print("PIECES",len(set(N)),"triangles",len(N),"boite",np.concatenate(T).min((0,1)).round(3),np.concatenate(T).max((0,1)).round(3))
