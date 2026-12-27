import bpy, sys, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
bpy.ops.wm.open_mainfile(filepath=a[0])
from pieces_train_soute import *
def pts(o): V=np.array([o.matrix_world@v.co for v in o.data.vertices])/.0254; return np.c_[V[:,0],V[:,2],-V[:,1]]
for o in bpy.data.objects:
    if o.type!="MESH" or not ("CAPOT_INF" in o.name or "SEUIL" in o.name or "TRAPPE" in o.name): continue
    V=pts(o); k=(V[:,2]<-44.2)&(V[:,2]>-45.6)&(np.abs(V[:,0])<8.5)&(V[:,1]<-20); q=V[k]
    if not len(q): continue
    h=q[:,1]-np.array([y_peau(x,z) for x,y,z in q]); print("%-24s n %4d  x %6.2f %6.2f a %7.2f %7.2f  h %.3f %.3f"%(o.name,len(q),q[:,0].min(),q[:,0].max(),q[:,2].min(),q[:,2].max(),h.min(),h.max()))
    if o.name.startswith("CAPOT_INF"):
        for z in sorted(set(np.round(q[:,2],2)))[:14]:
            m=np.abs(q[:,2]-z)<.006; print("    a %.2f"%z, "x", np.round([q[m][:,0].min(),q[m][:,0].max()],2), "h", np.round([h[m].min(),h[m].max()],3), m.sum())
    if o.name=="VIS_CAPOT_INF":
        for x in sorted(set(np.round(q[:,0],0))): m=np.abs(q[:,0]-x)<.5; print("    vis x~%.0f"%x,"a",np.round([q[m][:,2].min(),q[m][:,2].max()],2),"h",np.round([h[m].min(),h[m].max()],3))
