# -*- coding: utf-8 -*-
"""Enveloppe d'une piece voisine, train rentre, dans le repere (u, v, a) de la porte droite fermee."""
import sys
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np
import cotes_train as K, pieces_train_trappes as T
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
M=K.etat(0,None,0,0)
for n in A[1].split(","):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN if abs(c).max()<20 else c
    me.calc_loop_triangles(); t=np.array([list(q.vertices) for q in me.loop_triangles]); m=M[o["os"]]; c=c@m[:3,:3].T+m[:3,3]
    P=[]                                                                        # echantillonnage des triangles
    for q in t:
        a,b,d=c[q]; k=max(1,int(max(np.linalg.norm(b-a),np.linalg.norm(d-a),np.linalg.norm(d-b))/.05))
        for i in range(k+1):
            for j in range(k+1-i): P.append(a+(b-a)*i/k+(d-a)*j/k)
    P=np.array(P); P=P[(P[:,2]>-72.5)&(P[:,2]<-67.5)&(P[:,0]<0)]
    U=np.array([(T.xch(p[2])+p[0],p[1]-T.y_peau(p[0],p[2]),p[2]) for p in P]); print("ENV",n,o["os"],len(U))
    for a in np.arange(-69.0,-71.6,-.1):
        k=(abs(U[:,2]-a)<.05)
        if k.sum()<3: continue
        q=U[k]; s="ENV  a %.1f"%a
        for v0,v1 in ((.9,1.15),(1.15,1.35),(1.35,1.6),(1.6,1.8),(1.8,2.0),(2.0,2.3),(2.3,2.8)):
            w=q[(q[:,1]>=v0)&(q[:,1]<v1)]; s+=" | v%.2f "%v0+("u %.2f a %.2f"%(w[:,0].min(),w[:,0].max()) if len(w) else "-")
        print(s)
