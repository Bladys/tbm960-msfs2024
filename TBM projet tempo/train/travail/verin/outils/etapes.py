import sys; sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy,bmesh,numpy as np, fonte as fd, pieces_train_verin as P, collections
f=P.noeud(); lo,hi=(3.05,25.70,-3.75),(8.45,31.0,5.05); V,F=fd.maille(f,lo,hi,.05); print("maille",len(V),len(F))
def stat(me,t):
    b=bmesh.new(); b.from_mesh(me); c=collections.Counter(len(e.link_faces) for e in b.edges); b.free(); print(t,len(me.polygons),dict(c))
def me_(V,F,n): me=bpy.data.meshes.new(n); me.from_pydata(V.tolist(),[],F.tolist()); return me
for nom,VV in (("sans vives",V),("vives",P._vives(f,V,F,.05))):
    me=me_(VV,F,nom); stat(me,nom); ob=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(ob); m=ob.modifiers.new("d","DECIMATE"); m.ratio=2100/len(F); m.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); m2=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); stat(m2,"  reduit")
    for d in (1e-4,1e-5,1e-6):
        bm=bmesh.new(); bm.from_mesh(m2); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=d); c=collections.Counter(len(e.link_faces) for e in bm.edges); print("  dissous",d,len(bm.faces),dict(c)); bmesh.ops.triangulate(bm,faces=bm.faces); c=collections.Counter(len(e.link_faces) for e in bm.edges); print("  triangule",len(bm.faces),dict(c)); bm.free()
