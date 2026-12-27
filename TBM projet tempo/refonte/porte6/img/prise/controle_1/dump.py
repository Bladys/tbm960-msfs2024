import bpy, numpy as np, pickle
W="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/"
out={}
for f in ("gele_pieces6_porte","gele_meca"):
    bpy.ops.wm.open_mainfile(filepath=W+f+".blend")
    dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles()
        nv=len(me.vertices)
        if nv==0: continue
        v=np.zeros(nv*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); m=np.array(o.matrix_world); v=v@m[:3,:3].T+m[:3,3]
        h=np.c_[v[:,0],v[:,2],-v[:,1]]/.0254
        T=np.array([t.vertices[:] for t in me.loop_triangles]); L=np.array([t.loops[:] for t in me.loop_triangles]); P=np.array([t.material_index for t in me.loop_triangles]); PI=np.array([t.polygon_index for t in me.loop_triangles])
        cn=np.array([c.vector[:] for c in me.corner_normals]); cn=cn@np.linalg.inv(m[:3,:3]); cn=np.c_[cn[:,0],cn[:,2],-cn[:,1]]
        uv=None
        if me.uv_layers.active:
            uv=np.zeros(len(me.loops)*2); me.uv_layers.active.data.foreach_get("uv",uv); uv=uv.reshape(-1,2)
        polys=[list(p.vertices) for p in me.polygons]; ploops=[list(p.loop_indices) for p in me.polygons]
        out[f+"/"+o.name]=dict(V=h,T=T,L=L,mat=P,pi=PI,CN=cn,uv=uv,polys=polys,ploops=ploops,mats=[x.name if x else None for x in o.data.materials],groupe=o.get("groupe"))
        print(f,o.name,o.get("groupe"),nv,len(T))
pickle.dump(out,open(W+"geo.pkl","wb"))
