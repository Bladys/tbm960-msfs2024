import bpy,sys,json,numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; b=np.load(D+"retours_copie6/parois/v/vues_neuf.npz")
bpy.ops.wm.open_mainfile(filepath=D+"retours_copie6/parois/modules/mod_porte_pilote.blend",load_ui=False)
for n in ("PP6_PARE_BRISE_G","PP6_PARE_BRISE_D"):
    o=bpy.data.objects[n]; m=o.data; v=b[n]; print("OBJ",n,len(m.polygons),len(v),[s.name for s in m.materials])
    C=np.array([o.matrix_world@p.center for p in m.polygons]); A=np.array([p.area for p in m.polygons]); mi=np.array([p.material_index for p in m.polygons]); N=len(v)
    k=v==0; print("perdues",k.sum(),"aire cm2 %.2f sur %.1f"%(A[k].sum()*1e4,A.sum()*1e4),"par matiere",np.bincount(mi[k]),"bornes",C[k].min(0).round(3),C[k].max(0).round(3)); i=np.where(k)[0]; print("indices",i.min(),i.max(),"plages",[(int(a[0]),int(a[-1])) for a in np.split(i,np.where(np.diff(i)>1)[0]+1)][:30])
    print("aire mediane perdue mm2 %.1f"%(np.median(A[k])*1e6))
    np.savez(D+"retours_copie6/parois/v/perdues_"+n[-1]+".npz",tout=C,k=k,mi=mi)
