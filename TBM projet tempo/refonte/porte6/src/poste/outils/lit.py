# lit.py <blend> <sortie.npz> : mailles (reperes monde Blender, m ou pouces selon la zone) d'une zone, pour travailler sans Blender
import bpy, sys, json, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); R={}; I=[]
print("unites",bpy.context.scene.unit_settings.scale_length,"collections",[(c.name,len(c.objects)) for c in bpy.data.collections])
def monde(o):      # .blend ecrit sans scene (volants) : matrix_world n'est pas calculee
    M=np.array(o.matrix_basis)
    return monde(o.parent)@np.array(o.matrix_parent_inverse)@M if o.parent else M
for o in bpy.data.objects:
    if o.type!="MESH": 
        I.append(dict(nom=o.name,type=o.type,parent=o.parent.name if o.parent else None)); continue
    me=o.data; nl=len(me.loops); np_=len(me.polygons); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); W=monde(o); co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]
    vi=np.zeros(nl,np.int32); me.loops.foreach_get("vertex_index",vi); uv=np.zeros(nl*2); no=np.zeros(nl*3,np.float32)
    if me.uv_layers: me.uv_layers[0].data.foreach_get("uv",uv)
    me.corner_normals.foreach_get("vector",no); ls,lt,mi=(np.zeros(np_,np.int32) for _ in range(3)); me.polygons.foreach_get("loop_start",ls); me.polygons.foreach_get("loop_total",lt); me.polygons.foreach_get("material_index",mi)
    f=np.zeros(np_,np.int32)
    if "fin" in me.attributes: me.attributes["fin"].data.foreach_get("value",f)
    k=str(len(I)); I.append(dict(nom=o.name,maille=me.name,type="MESH",parent=o.parent.name if o.parent else None,mats=[m.name if m else "" for m in me.materials],fin=me.get("finitions"),coll=[c.name for c in o.users_collection],attrs=[x.name for x in me.attributes],W=W.tolist(),users=me.users,props={q:str(o[q])[:80] for q in o.keys()}))
    R.update({k+"_co":co,k+"_vi":vi,k+"_uv":uv.reshape(-1,2),k+"_no":no.reshape(-1,3)@W[:3,:3].T,k+"_ls":ls,k+"_lt":lt,k+"_mi":mi,k+"_f":f})
R["info"]=np.array(json.dumps(I)); np.savez(a[1],**R); print(len(I),"objets")
