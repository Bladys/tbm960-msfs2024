# marchepied replie, porte pilote fermee : croisements avec les voisins quand on relache la bascule de d degres et les jambes de e degres
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouv_fus_escalier as K
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"; bpy.ops.wm.open_mainfile(filepath=T+sys.argv[-1]); IN=.0254; P=[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
    if c[:,2].max()<-127 or c[:,2].min()>-115 or c[:,1].min()>3 or c[:,1].max()<-13: continue
    me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); P.append((o.name,str(o.get("os")),o.get("module",""),c,t.reshape(-1,3)))
A=[p for p in P if p[1] in ("MP_HAUT","MP_BAS")]; V=[(p,BVHTree.FromPolygons(p[3].tolist(),p[4].tolist())) for p in P if p[2]!="escalier" or p[1]=="FUSELAGE"]
print("MPR voisins",[p[0][0] for p in V])
for p in A:
    y=p[3]; m=(y[:,1]>-3.1)&(y[:,1]<-1.2); print("MPR %-16s x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f ; entre y -3,1 et -1,2 : x max %s"%(p[0],y[:,0].min(),y[:,0].max(),y[:,1].min(),y[:,1].max(),y[:,2].min(),y[:,2].max(),"%.2f"%y[m,0].max() if m.any() else "-"))
for d in (0,-.25,-.5,-.75,.25):
    for e in (0,-.5,.5):
        X={}; xm=99; ym=99
        for p in A:
            M=K.place_mp(p[1],d/K.MP_BASCULE,e/K.MP_DEPLI,1)@np.linalg.inv(K.FERME[p[1]]); c=p[3]@M[:3,:3].T+M[:3,3]; b=BVHTree.FromPolygons(c.tolist(),p[4].tolist()); xm=min(xm,c[:,0].min()); ym=min(ym,c[:,1].min())
            for q,bq in V:
                r=b.overlap(bq)
                if r and not (q[2]=="escalier" and d==0 and e==0 and 0): X[p[0][3:]+"x"+q[0]]=len(r)
        print("MPR bascule -%.1f jambes %+.2f x mini %.2f y mini %.2f :"%(d,e,xm,ym),X)
