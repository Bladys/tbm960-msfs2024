import bpy,sys,numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); D={}
for o in bpy.data.objects:
    if o.type!="MESH": continue
    m=o.data; m.calc_loop_triangles(); n=len(m.vertices)
    if not n: continue
    v=np.empty(n*3); m.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]; X=np.stack([v[:,0],v[:,2],-v[:,1]],1)/.0254
    t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); T=X[t.reshape(-1,3)]
    g=(np.abs(T[:,:,0]).max(1)>12)&(T[:,:,1].max(1)>8)&(T[:,:,1].min(1)<26)&(T[:,:,2].max(1)>-126)&(T[:,:,2].min(1)<-94)
    if g.any(): D[o.name]=T[g].astype(np.float32); print(o.name,int(g.sum()),o.hide_render)
np.savez_compressed(A[1],**D); print("ecrit fus")
