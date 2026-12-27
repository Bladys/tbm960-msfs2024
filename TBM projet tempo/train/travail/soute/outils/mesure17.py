import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254
def geo(n):
    o=bpy.data.objects[n]; me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); return c,np.array([tuple(x.vertices) for x in me.loop_triangles])
c,t=geo("TRAPPE_POUTRE_D"); m=c[:,2]<c[:,2].min()+.6; print("poutre D : x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f ; bout arriere"%(c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max()),np.round(np.unique(np.round(c[m],2),axis=0),2).tolist()[:16])
h,th=geo("PUITS_TUYAU_D"); m=h[:,1]<-24.2; print("tuyau bas : x %.2f..%.2f a %.2f..%.2f"%(h[m][:,0].min(),h[m][:,0].max(),h[m][:,2].min(),h[m][:,2].max()))
b=BVHTree.FromPolygons(c.tolist(),t.tolist()); d=[]
for p in h[m]:
    r=b.find_nearest(Vector(p)); d.append(((Vector(p)-r[0]).dot(r[1]),p.round(2).tolist()))
d.sort(key=lambda x:x[0]); print("penetration tuyau dans poutre",[(round(x,3),p) for x,p in d[:4]])
b=BVHTree.FromPolygons(h.tolist(),th.tolist()); d=[]
for p in c:
    r=b.find_nearest(Vector(p),.6)
    if r[0] is not None: d.append(((Vector(p)-r[0]).dot(r[1]),p.round(2).tolist()))
d.sort(key=lambda x:x[0]); print("penetration poutre dans tuyau",[(round(x,3),p) for x,p in d[:4]])
for n in ("VIROLE_AR","VIROLE_AR_INT"):
    c,t=geo(n); print(n,"a %.2f..%.2f"%(c[:,2].min(),c[:,2].max()))
    for x0 in (-7.54,7.54,0):
        m=(abs(c[:,0]-x0)<.9)&(c[:,1]<-20); q=c[m]; z=np.unique(np.round(q[:,2],2)); print("  x",x0,"a des sommets",z[:12],"y a l'arriere",np.round(q[q[:,2]<q[:,2].min()+.02][:,1],3)[:8])
from importlib import util
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
from peau_ventre import y_peau
k,tk=geo("PUITS_CAISSON"); print("peau a x 7.54 :",[(a_,round(y_peau(7.54,a_),3)) for a_ in (-76.5,-77.0,-77.35,-77.6,-78.0,-78.3)]); m=(abs(abs(k[:,0])-7.54)<.02)&(k[:,1]<-24.3)&(k[:,2]>-80.5); print("bas du caisson dehors",np.unique(np.round(k[m],3),axis=0).tolist())
for n in ("VIROLE_AR","VIROLE_AR_INT"):
    c,t=geo(n); b=BVHTree.FromPolygons(c.tolist(),t.tolist()); d=[]
    # points le long du bord bas du caisson
    for x0 in (-7.54,-7.49,-7.44,7.44,7.49,7.54):
        for a_ in np.arange(-79.5,-75.0,.05):
            from pieces_train_soute import sol,XI
            p=np.array([x0,np.interp(a_,[-79.9,-77.39,-77.33,-76.3,-75.06],[sol(XI,q) for q in (-79.9,-77.39,-77.33,-76.3,-75.06)]),a_]); r=b.find_nearest(Vector(p),.8)
            if r[0] is not None: d.append((round((Vector(p)-r[0]).dot(r[1]),3),p.round(2).tolist()))
    d.sort(key=lambda x:x[0]); print(n,"profondeur du bord bas",d[:6])
