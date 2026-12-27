import bpy, sys, numpy as np
f=sys.argv[sys.argv.index("--")+1]; bpy.ops.wm.open_mainfile(filepath=f)
for o in bpy.data.objects:
    if o.type!="MESH": continue
    c=np.zeros(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3)/.0254; x,y,a=c[:,0],c[:,2],-c[:,1]
    m=(abs(x)<3)&(y<-20)
    if m.any(): print("AXE %-28s a %.1f..%.1f  y %.2f..%.2f"%(o.name,a[m].min(),a[m].max(),y[m].min(),y[m].max()))
    if o.name.startswith("KARMAN_CAR"):
        for b in range(-128,-176,-4):
            q=(abs(x)<1.6)&(abs(a-b)<2.1)&(y<-20)
            if q.any(): print("   a %d y %.2f"%(b,y[q].min()))
