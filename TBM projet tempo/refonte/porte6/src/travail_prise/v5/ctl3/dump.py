import bpy, pickle, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v5/ctl3/"
def H(a): a=np.asarray(a,float); return np.c_[a[:,0],a[:,2],-a[:,1]]
for src,out in (("gele.blend","porte.pkl"),("gele_meca.blend","meca.pkl")):
    bpy.ops.wm.open_mainfile(filepath=T+src)
    R={}
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        me=o.data; me.calc_loop_triangles(); M=np.array(o.matrix_world)
        v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        cn=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get("vector",cn); cn=cn.reshape(-1,3)@np.linalg.inv(M[:3,:3])
        cn/=np.linalg.norm(cn,axis=1)[:,None]+1e-15
        tl=np.array([t.loops for t in me.loop_triangles]); tv=np.array([t.vertices for t in me.loop_triangles])
        mt=np.array([me.materials[t.material_index].name.split(".")[0] if len(me.materials) else "?" for t in me.loop_triangles])
        uv=None
        if me.uv_layers:
            u=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get("uv",u); uv=u.reshape(-1,2)[tl]
        R[o.name]=dict(v=H(v)/.0254, tv=tv, tn=H(cn[tl.ravel()]).reshape(-1,3,3), m=mt, uv=uv, g=o.get("groupe"), par=o.parent.name if o.parent else None,
                       polys=[tuple(p.vertices) for p in me.polygons])
    pickle.dump(R,open(T+out,"wb"))
    print(out,len(R),sorted(R))
    for im in bpy.data.images:
        if "etiquette" in im.name.lower() and "prise" in im.name.lower():
            im.filepath_raw=T+"etiquette_du_blend.png"; im.file_format="PNG"; im.save(); print("image",im.name,list(im.size))
