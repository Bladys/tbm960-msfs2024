# vide un .blend dans un .npz : sommets (pouces, x y a) et triangles de chaque objet
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); d={}; dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type!="MESH": continue
    e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); n=len(m.vertices); v=np.empty(n*3); m.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=(v@M[:3,:3].T+M[:3,3])/.0254; t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); mi=np.empty(len(m.loop_triangles),int); m.loop_triangles.foreach_get("material_index",mi); d["v:"+o.name]=np.c_[v[:,0],v[:,2],-v[:,1]].astype("f4"); d["t:"+o.name]=t.reshape(-1,3).astype("i4"); d["i:"+o.name]=mi.astype("i2"); d["n:"+o.name]=np.array([s.material.name if s.material else "" for s in o.material_slots]); e.to_mesh_clear()
np.savez(a[1],**d); print("VIDE",len(d)//4,"objets")
