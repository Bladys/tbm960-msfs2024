# bl lit.py <sortie.npz> <blend...> : triangles H (pouces), normales de coin, matiere, par objet
import bpy, sys, json, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; D={}; I=[]
for f in a[1:]:
    bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.data.objects:
        if o.type!="MESH" or not len(o.data.polygons): continue
        me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles); t=np.zeros(n*3,int); me.loop_triangles.foreach_get("vertices",t); tl=np.zeros(n*3,int); me.loop_triangles.foreach_get("loops",tl); mi=np.zeros(n,int); me.loop_triangles.foreach_get("material_index",mi)
        c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); M=np.array(o.matrix_world); c=c@M[:3,:3].T+M[:3,3]; k=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get("vector",k); k=k.reshape(-1,3)@np.linalg.inv(M[:3,:3]); s=lambda v: np.stack([v[...,0],v[...,2],-v[...,1]],-1)
        j=len(I); D["P%d"%j]=s(c[t.reshape(-1,3)])/.0254; D["N%d"%j]=s(k[tl.reshape(-1,3)]); D["m%d"%j]=mi; I.append(dict(nom=o.name,blend=f.split("/")[-1],mats=[m.name if m else "" for m in me.materials],parent=o.parent.name if o.parent else "",props={p:str(o[p]) for p in o.keys()},n=n))
np.savez(a[0],info=json.dumps(I),**D); print(len(I),"objets")
