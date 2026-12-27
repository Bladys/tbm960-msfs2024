# tube a ressort contre le passe-cloison, braquage par braquage : croisements en avant de la membrane (levres) et distance au plus pres des levres
import bpy, sys, numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import cotes_train as K
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254
def geo(n):
    o=bpy.data.objects[n]; me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; me.calc_loop_triangles(); return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN,np.array([tuple(x.vertices) for x in me.loop_triangles]),o["os"]
pc,pt,_=geo("PUITS_PASSE_CLOISON"); tc,tt,os_=geo("DIR_TUBE_RESSORT")
Q=dict(x.split("=",1) for x in a[1:] if "=" in x)
if "graisseur" in Q:                                   # essai : graisseur et bossage oppose places a cette cote a, le reste du tube inchange
    A_,Z_=np.array(K.RELAIS_A,float),np.array(K.PEDALES_LOIN,float); u=(Z_-A_)/np.linalg.norm(Z_-A_); w=tc-A_; h=w@u; rr=np.linalg.norm(w-np.outer(h,u),axis=1); m=(rr>.55)&(tc[:,2]>-91.4)&(tc[:,2]<-90.5)&(h>10); cen=(tc[m][:,2].min()+tc[m][:,2].max())/2; tc=tc.copy(); tc[m]+=u*((float(Q["graisseur"])-cen)/u[2]); print("LEVRE graisseur deplace de a %.2f a %.2f, %d sommets"%(cen,float(Q["graisseur"]),m.sum()))
z=pc[pt].mean(1)[:,2]; memb=z<-92.0; print("faces du passe-cloison",len(pt),"dont membrane",int(memb.sum()),"a",pc[:,2].min().round(3),pc[:,2].max().round(3))
B=BVHTree.FromPolygons(pc.tolist(),pt[~memb].tolist()); pire=9
for nom,e in [("braq %+d"%b,(1,0,b,0)) for b in range(-28,29,2)]+[("comp %+d"%b,(1,K.ECRASEMENT,b,0)) for b in range(-28,29,7)]+[("det %+d"%b,(1,-K.DETENTE,b,0)) for b in range(-28,29,7)]+[("sortie %.2f"%k,(k,None,0,0)) for k in (.9,.75,.6,.5,.4,.3,.2,.1,0)]:
    R=np.array(K.etat(*e)[os_]); d=tc@R[:3,:3].T+R[:3,3]; T=BVHTree.FromPolygons(d.tolist(),tt.tolist()); L=B.overlap(T); m=9; w=None
    F=pc[pt[~memb]]; 
    for q in np.concatenate([F.reshape(-1,3),F.mean(1)]):
        r=T.find_nearest(Vector(q),.6)
        if r[0] is not None and r[3]<m: m=r[3]; w=q
    for q in d[np.abs(d[:,2]+91.9)<.6]:
        r=B.find_nearest(Vector(q),.6)
        if r[0] is not None and r[3]<m: m=r[3]; w=q
    pire=min(pire,m); print("LEVRE %-12s croisements %3d  jeu %.3f en (%s)"%(nom,len(L),m,"%.2f, %.2f, %.2f"%tuple(w) if w is not None else "-"))
print("LEVRE PIRE %.3f"%pire)
