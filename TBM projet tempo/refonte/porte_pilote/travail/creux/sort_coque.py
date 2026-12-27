import bpy,sys,numpy as np
D_="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"; out={}
for z in ("coque","plafond","planche_cotes"):
    av=set(bpy.data.objects)
    with bpy.data.libraries.load(D_+"zones/%s/sortie/%s_bas.blend"%(z,z),link=False) as (s,d): d.collections=["BAS"] if "BAS" in s.collections else []
    for o in [o for o in bpy.data.objects if o not in av]:
        if o.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in av and o.type=="MESH"]:
        M=np.array(o.matrix_world); o.data.calc_loop_triangles(); V=np.array([v.co[:] for v in o.data.vertices]); 
        if not len(V): continue
        V=(V@M[:3,:3].T+M[:3,3])/.0254; V=np.stack([V[:,0],V[:,2],-V[:,1]],1); T=np.array([t.vertices[:] for t in o.data.loop_triangles])
        k=(V[T]>[12,-13,-150]).all(2).any(1)&(V[T]<[29,33,-108]).all(2).any(1); print(z,o.name,len(T),k.sum(),V.min(0).round(1),V.max(0).round(1))
        if k.sum(): out[z+":"+o.name+"|V"]=V; out[z+":"+o.name+"|T"]=T[k]
np.savez(sys.argv[sys.argv.index("--")+1],**out); print("line ok")
