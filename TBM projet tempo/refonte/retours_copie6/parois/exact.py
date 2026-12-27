# exact.py : triangles du retour pris dans le module, avec leur face : tout (pb_mod) et sans les faces retirees par faces_vues (pb_vues)
import bpy,sys,numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; Q=D+"retours_copie6/parois/v/"; b=np.load(Q+"vues_neuf.npz")
bpy.ops.wm.open_mainfile(filepath=D+"retours_copie6/parois/modules/mod_porte_pilote.blend",load_ui=False); R=[]
for n in ("PP6_PARE_BRISE_G","PP6_PARE_BRISE_D"):
    o=bpy.data.objects[n]; m=o.data; m.calc_loop_triangles(); W=np.array(o.matrix_world); V=np.array([v.co for v in m.vertices])@W[:3,:3].T+W[:3,3]; N=np.array([c.vector for c in m.corner_normals])@W[:3,:3].T
    f=lambda a: np.stack([a[...,0],a[...,2],-a[...,1]],-1)
    for t in m.loop_triangles: R.append((f(V[list(t.vertices)])/.0254,f(N[list(t.loops)]),m.polygons[t.polygon_index].material_index,b[n][t.polygon_index]))
    C=np.array([f(V[list(p.vertices)].mean(0))/.0254 for p in m.polygons]); k=b[n]==0; A=np.array([p.area for p in m.polygons])*1e6
    for i in np.where(k)[0][:4]: p=m.polygons[i]; print(n,i,"centre",C[i].round(2),"normale",f(np.array(p.normal)).round(2),"mm2 %.1f"%A[i],"cotes mm",[round(float(np.linalg.norm(V[p.vertices[j]]-V[p.vertices[j-1]])*1e3),1) for j in range(len(p.vertices))])
P=np.array([r[0] for r in R]); N=np.array([r[1] for r in R]); mi=np.array([r[2] for r in R]); c=np.array([r[3] for r in R])
z=np.load(Q+"pb_neuf.npz"); print("E de pb_neuf",z["E"].dtype,np.unique(z["E"],return_counts=True),"matieres",np.bincount(mi),"tri",len(P),len(z["P"]))
u,ct=np.unique(z["E"],return_counts=True); noir=u[np.argmin(np.abs(ct-(mi==0).sum()))]; sable=[x for x in u if x!=noir][0]; E=np.where(mi==0,noir,sable).astype(z["E"].dtype)
np.savez(Q+"pb_mod.npz",P=P,N=N,E=E); np.savez(Q+"pb_vues.npz",P=P[c>0],N=N[c>0],E=E[c>0]); print("retires",(c==0).sum())
