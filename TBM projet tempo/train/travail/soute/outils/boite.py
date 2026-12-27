# objets d'un .blend qui traversent une boite (H) : nom, nombre de triangles dedans, etendue dans la boite
import sys; sys.dont_write_bytecode=True
import bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for b in A[1:]:
    x0,x1,y0,y1,a0,a1=[float(v) for v in b.split(",")]; lo,hi=np.array([x0,y0,a0]),np.array([x1,y1,a1]); print("BOITE",b)
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        me=o.data; n=len(me.vertices)
        if not n: continue
        c=np.zeros(n*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); T=c[t.reshape(-1,3)]
        Q=np.concatenate([(T[:,0]*i+T[:,1]*j+T[:,2]*(6-i-j))/6 for i in range(7) for j in range(7-i)]); m=((Q>=lo)&(Q<=hi)).all(1)
        if m.any(): q=Q[m]; print("  %-26s %6d pts  x %.2f..%.2f  y %.2f..%.2f  a %.2f..%.2f   %s"%(o.name,m.sum(),q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max(),o.get("libelle","")))
