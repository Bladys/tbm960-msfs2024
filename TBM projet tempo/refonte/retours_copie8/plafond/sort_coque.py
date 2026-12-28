import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]
for f,s,nn in ((a[0],a[1],"COQ_PLAFOND"),(a[2],a[3],"SUP_PANNEAU")):
    bpy.ops.wm.open_mainfile(filepath=f,load_ui=False); me=bpy.data.objects[nn].data; me.calc_loop_triangles(); V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",V); T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",T); np.savez(s,V=np.stack([V[0::3],V[2::3],-V[1::3]],1)/.0254,T=T.reshape(-1,3)); print("ok",[x.name for x in me.attributes])
