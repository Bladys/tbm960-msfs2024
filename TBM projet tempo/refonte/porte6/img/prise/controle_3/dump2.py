import bpy, pickle, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/"
bpy.ops.wm.open_mainfile(filepath=T+"gele.blend")
o=bpy.data.objects["PP_ETIQUETTE_PRISE"]; me=o.data; me.calc_loop_triangles()
tl=np.array([t.loops for t in me.loop_triangles]); R={}
for l in me.uv_layers:
    u=np.zeros(len(me.loops)*2); l.data.foreach_get("uv",u); u=u.reshape(-1,2); R[l.name]=u[tl]; print(l.name,l.active,l.active_render,u.min(0),u.max(0))
for m in me.materials:
    print("mat",m.name,m.use_nodes)
    for n in m.node_tree.nodes:
        print("   ",n.type, getattr(n,"image",None) and (n.image.name,list(n.image.size),n.image.packed_file is not None,n.image.filepath), getattr(n,"uv_map",""))
    for k in m.node_tree.links: print("    lien",k.from_node.type,k.from_socket.name,"->",k.to_node.type,k.to_socket.name)
    print("   blend", getattr(m,"blend_method",None), getattr(m,"surface_render_method",None))
print(dict(o))
pickle.dump(R,open(T+"uv_etiq.pkl","wb"))
