# blender --background --python dump.py -- fichier.blend sortie.npz : tous les maillages dans le repere H (pouces), triangles, finition par triangle
import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); D={}; N=[]
V_=np.linalg.inv(np.diag([.0254]*3)@np.array([[1,0,0],[0,0,-1],[0,1,0.]]))
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH" or not len(o.data.polygons): continue
    me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=(v@M[:3,:3].T+M[:3,3])@V_.T
    t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); m=np.empty(len(me.loop_triangles),int); me.loop_triangles.foreach_get("material_index",m)
    D["v_"+o.name]=v.astype(np.float32); D["t_"+o.name]=t.reshape(-1,3).astype(np.int32); D["m_"+o.name]=m.astype(np.int16); D["n_"+o.name]=np.array([x.name if x else "" for x in me.materials]); N.append((o.name,str(o.get("groupe","")),str(o.get("os",""))))
D["noms"]=np.array(N); np.savez_compressed(A[1],**D); print("DUMP",len(N))
