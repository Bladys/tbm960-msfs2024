# dump_uv.py <blend> <npz> : triangles, UV, matiere et atlas de chaque objet de la version UV
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); I=.0254; D={}; N=[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    me=o.data; me.calc_loop_triangles(); nt=len(me.loop_triangles); li=np.zeros(nt*3,np.int32); me.loop_triangles.foreach_get("loops",li); vi=np.zeros(nt*3,np.int32); me.loop_triangles.foreach_get("vertices",vi); pi=np.zeros(nt,np.int32); me.loop_triangles.foreach_get("polygon_index",pi)
    co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]/I; uv=np.zeros(len(me.loops)*2,np.float32); me.uv_layers["UVMap"].data.foreach_get("uv",uv); mi=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get("material_index",mi)
    D["p_"+o.name]=co[vi].reshape(-1,3,3).astype(np.float32); D["u_"+o.name]=uv.reshape(-1,2)[li].reshape(-1,3,2); D["m_"+o.name]=mi[pi]; D["f_"+o.name]=pi; D["n_"+o.name]=np.array([m.name for m in me.materials]); N.append((o.name,o["groupe"],o.get("atlas","?")))
D["noms"]=np.array(N); np.savez_compressed(A[1],**D); print("DUMPUV",len(N))
