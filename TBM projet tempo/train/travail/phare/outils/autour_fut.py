# ce que les voisins posent sur le fut : ilots de chaque objet en coordonnees polaires autour de l'axe de la jambe (angle 0 = gauche, + vers l'arriere)
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
import bpy, numpy as np, cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; inv=np.linalg.inv(K.T2H)
for o in bpy.data.objects:
    if o.type!="MESH" or not (o.name.startswith("CORPS_") and o.name!="CORPS_FUT"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; t=c@inv[:3,:3].T+inv[:3,3]
    p=np.arange(len(t))                                                        # ilots par union des aretes
    e=np.zeros(len(me.edges)*2,int); me.edges.foreach_get("vertices",e); e=e.reshape(-1,2)
    while True:
        m=np.minimum(p[e[:,0]],p[e[:,1]]); q=p.copy(); np.minimum.at(q,e[:,0],m); np.minimum.at(q,e[:,1],m); q=q[q]
        if (q==p).all(): break
        p=q
    for k in np.unique(p):
        v=t[p==k]; r=np.hypot(v[:,0],v[:,2]); an=np.degrees(np.arctan2(-v[:,2],v[:,0]))
        if len(v)<6 or r.min()>2.6 or v[:,1].min()>27.5 or v[:,1].max()<19.6: continue
        if (an.max()-an.min())<200 and (an.max()<-20 or an.min()>100): continue
        print("ILOT %-18s %5d sommets  angle %.0f a %.0f  Y %.2f a %.2f  r %.2f a %.2f"%(o.name,len(v),an.min(),an.max(),v[:,1].min(),v[:,1].max(),r.min(),r.max()))
