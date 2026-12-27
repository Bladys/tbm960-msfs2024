import sys, bpy, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); I=.0254; me=bpy.data.objects[a[1]].data; me.calc_loop_triangles(); q=float(a[2]); y0,y1=float(a[3]),float(a[4])
V=np.array([v.co[:] for v in me.vertices])/I; X=np.stack([V[:,0],V[:,2],-V[:,1]],1); mats=[m.name for m in me.materials]
for t in me.loop_triangles:
    P=X[list(t.vertices)]
    if P[:,2].min()<q<P[:,2].max() and P[:,1].max()>y0 and P[:,1].min()<y1 and P[:,0].min()>23: print("TRI",t.vertices[:],mats[t.material_index],P.round(3).tolist())
