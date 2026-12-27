# sort.py : sort du module porte_pilote / vitrage et de fus1.blend les pieces du tour de pare-brise (pouces H), et le masque des faces vues
import bpy, sys, json, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; D=A[0]; OUT=A[1]; R={}
def lit(o,k):
    me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); M=np.array(o.matrix_world); w=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; h=np.c_[w[:,0],w[:,2],-w[:,1]]/.0254
    t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t); q=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get("polygon_index",q); R[k+"|v"]=h; R[k+"|t"]=t.reshape(-1,3); R[k+"|p"]=q
N=lambda n: n.startswith(("PP6_PARE_BRISE","VITRE_PB_CADRE","VITRE_PB_MONTANT","VITRE_PB_DEGIV"))
Z=np.load(D+"/vues.npz")
for m in ("porte_pilote","vitrage"):
    with bpy.data.libraries.load(D+"/modules/mod_%s.blend"%m,link=False) as (s,d): d.objects=[n for n in s.objects if N(n)]
    for o in d.objects: bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); lit(o,"mod/"+o.name); R["mod/"+o.name+"|vu"]=Z[o.name]; print(o.name,len(Z[o.name]),np.bincount(Z[o.name]))
bpy.ops.wm.open_mainfile(filepath=D+"/fus1.blend")
for o in bpy.data.objects:
    if o.type=="MESH" and N(o.name): lit(o,"fus/"+o.name); print(o.name,len(o.data.polygons),dict(o.items()).get("atlas"))
np.savez(OUT,**R)
