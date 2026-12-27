# triangles par ilot de matiere / coque dans un objet : quelles pieces coutent cher
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
IN=.0254; A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=W+"/train/travail/verin/"+(A[1] if len(A)>1 else "verin.blend"))
for nom in A[0].split(","):
    o=bpy.data.objects[nom]; me=o.data; me.calc_loop_triangles(); n=len(me.vertices); V=np.empty(n*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)/IN; V=np.stack([V[:,0],V[:,2],-V[:,1]],1); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3); L=np.arange(n)
    while True:
        k=L[T].min(1); L2=L.copy()
        for i in range(3): np.minimum.at(L2,T[:,i],k)
        L2=L2[L2]
        if (L2==L).all(): break
        L=L2
    lab=L[T[:,0]]; print("==",nom,len(T)); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get("material_index",mi); pi=np.empty(len(T),np.int32); me.loop_triangles.foreach_get("polygon_index",pi)
    R={}
    for l in np.unique(lab):
        m=lab==l; v=V[np.unique(T[m])]; c=(v.min(0)+v.max(0))/2; d=v.max(0)-v.min(0); mat=me.materials[int(np.bincount(mi[pi[m]]).argmax())].name; R.setdefault((m.sum(),mat,tuple(np.round(np.sort(d),2))),[]).append(tuple(np.round(c,1)))
    for k,c in sorted(R.items(),key=lambda q:-q[0][0]*len(q[1]))[:int(A[2]) if len(A)>2 else 14]: print("  %5d x%d  %-16s taille %s  en %s"%(k[0],len(c),k[1],k[2],c[0]))
