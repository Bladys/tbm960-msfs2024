# sommets de l'attache a l'interieur de l'alesage de la douille, et la coque a laquelle ils appartiennent
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
import cotes_train as K
IN=.0254; bpy.ops.wm.open_mainfile(filepath=W+"/train/travail/verin/verin.blend")
for nom,c in (("ATTACHE_G",1),("ATTACHE_D",-1)):
    me=bpy.data.objects[nom].data; me.calc_loop_triangles(); n=len(me.vertices); V=np.empty(n*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)/IN; V=np.stack([c*V[:,0],V[:,2],-V[:,1]],1); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3); L=np.arange(n)
    while True:
        k=L[T].min(1); L2=L.copy()
        for i in range(3): np.minimum.at(L2,T[:,i],k)
        L2=L2[L2]
        if (L2==L).all(): break
        L=L2
    P=np.array([K.t(*v) if False else (np.linalg.inv(K.T2H)@np.r_[v,1.0])[:3] for v in V]); r=np.hypot(P[:,0]-K.DIR_ARBRE["x"],P[:,2]-K.DIR_ARBRE["z"]); m=(r<.57)&(P[:,1]>25.5)&(P[:,1]<31); print(nom,"sommets dans l'alesage",m.sum())
    for l in np.unique(L[m]):
        s=L==l; print("  coque",l,"de",(L[T[:,0]]==l).sum(),"triangles, boite T",np.round(P[s].min(0),2),np.round(P[s].max(0),2),"| dedans",[tuple(np.round(p,2)) for p in P[m&s][:6]],np.round(r[m&s][:6],2))
