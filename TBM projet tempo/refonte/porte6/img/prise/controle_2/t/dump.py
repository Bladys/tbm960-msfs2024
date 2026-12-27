import bpy, numpy as np, pickle, sys
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; D=T+"img/prise/controle_2/t/"
for nom,f in (("sortie",T+"sortie/pieces6_porte.blend"),("v3",T+"src/travail_prise/v3/pieces6_porte_v3.blend"),("meca",T+"sortie/mecanisme_essai.blend")):
    bpy.ops.wm.open_mainfile(filepath=f)
    R={}
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        me=o.data; me.calc_loop_triangles(); W=np.array(o.matrix_world)
        v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); v=v@W[:3,:3].T+W[:3,3]
        t=np.array([x.vertices for x in me.loop_triangles]); tl=np.array([x.loops for x in me.loop_triangles])
        k=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get("vector",k); k=k.reshape(-1,3)@W[:3,:3].T
        mats=[m.name if m else "?" for m in me.materials]; tm=np.array([x.material_index for x in me.loop_triangles])
        uv=None
        if me.uv_layers:
            u=np.zeros(len(me.loops)*2); me.uv_layers[0].uv.foreach_get("vector",u); uv=u.reshape(-1,2)
        R[o.name]=dict(v=v,t=t,tl=tl,n=k,mats=mats,tm=tm,uv=uv,groupe=o.get("groupe"),polys=[tuple(p.vertices) for p in me.polygons])
    pickle.dump(R,open(D+nom+".pkl","wb"))
    print("==",nom,len(R)); print(" | ".join("%s:%d[%s]"%(n,len(r["t"]),r["groupe"]) for n,r in R.items()))
